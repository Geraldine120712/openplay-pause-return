"""Coming back vs coming back to play: Switch re-engagement after a 7-day break.

Main line of the project since the December 2026 revision. Exploratory and
descriptive; nothing here is a causal or intervention estimate.

Inputs (not committed; produced by scripts/run_all.sh):
  switch_v05/outputs/features.csv.gz   one row per 7-day break (switch_v05/analyze.py)
  switch_v05/data/nintendo.csv.gz      Open Play Switch sessions
Outputs: aggregate tables in reengagement/outputs/, figure in docs/figures/.

Definitions
- Break: no play of a title for 7 days after its last session t0 (switch_v05).
- Cohort: breaks in open-ended titles with at least 4 active days in the 28
  days before t0 and at least 194 days of account coverage after t0, so a first
  return before day 180 always has 14 fully observed days after it.
- Active day: an occupied rolling 24-hour bin, counted from session intervals
  (start to end), exactly as switch_v05 counts focal_days28 before the break.
  After a return the bins start at the first returning session.
- Returned by day h: first session of the title in [t0+7d, t0+h).
- Re-engaged: returned by day h and, in the 14 days from the first return,
  active days per 14 >= active days per 28 before the break / 2
  (i.e. 2 * D_post / D_pre >= 1). The bar rises with prior frequency: a player
  active on all 28 prior days must be active on all 14 days after.
  Because of that, mean active days after the return is reported alongside.
- Short visit: exactly one active day in the 14 days after the first return.

Estimands, reported side by side
- event:  every break counts once (players with many breaks weigh more)
- player: each player's breaks in the group share weight 1 (1 / n per break)
- first:  only each player's first qualifying break in the group, in this
          observation window (not the first break of their life)
For the funnel, selection and weights are fixed on the full qualifying cohort,
including when the denominator is restricted to returns. Ties for first break
are resolved by event_id, independently of the outcome.
Intervals: percentile intervals over player-cluster resamples.
"""
from pathlib import Path
import importlib.util
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("game_types_analyze", ROOT / "game_types" / "analyze.py")
_gt = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_gt)
switch_type = _gt.switch_type  # same hand labels as game_types

D5 = ROOT / "switch_v05"
OUT = ROOT / "reengagement" / "outputs"
FIG = ROOT / "docs" / "figures"
NS_DAY = 86_400_000_000_000
COVER, HMAX, POST = 194, 180, 14
MIXED = {"Pokemon Scarlet / Violet", "Pokemon Sword / Shield"}  # story + online competitive
TITLES = ["Mario Kart 8 Deluxe", "Animal Crossing New Horizons", "Super Smash Bros Ultimate", "Splatoon 3",
          "Super Mario Party Jamboree", "Pokemon Scarlet / Violet", "The Legend of Zelda Tears of the Kingdom"]


def ns(x):
    """Nanoseconds since epoch as float (NaN for missing). Open Play timestamps are whole seconds,
    which float64 holds exactly at this range; asserted below. Works on pandas 2.2 and 3.x."""
    d = pd.to_datetime(x, utc=True, format="mixed").dt.as_unit("ns")
    v = d.fillna(pd.Timestamp(0, tz="UTC")).astype("int64")
    assert (v % 1_000_000_000 == 0).all()
    return v.astype(float).where(d.notna())


# ----------------------------------------------------------------- data
def load_events():
    F = pd.read_csv(D5 / "outputs" / "features.csv.gz")
    F["cls"] = F.appid.map(switch_type)
    F.loc[F.appid.isin(MIXED), "cls"] = "mixed"
    F.loc[F.appid.str.contains(r"\(Demo\)"), "cls"] = "demo_test"
    F["t0n"], F["covn"] = ns(F.t0), ns(F.coverage_end)
    nxt = ns(F.next_start.where(F.next_start.astype(str) != "-1"))
    nxt = nxt.where(F.next_start.astype(str) != "-1")
    F["event"] = nxt.notna() & (nxt <= F.covn)
    F["nextn"] = nxt.where(F.event)
    F["time"] = np.where(F.event, (F.nextn - F.t0n) / NS_DAY, (F.covn - F.t0n) / NS_DAY)
    assert (F.time >= 7).all()
    assert ((F.event & (F.time < 14)) == F.returned.astype(bool)).all()
    F["tier"] = pd.cut(F.focal_days28, [0, 3, 7, 13, 28], labels=["1-3", "4-7", "8-13", "14-28"]).astype(str)
    return F


def load_sessions():
    s = pd.read_csv(D5 / "data" / "nintendo.csv.gz", usecols=["pid", "title_id", "session_start", "session_end", "duration"])
    s = s[s.duration >= 1]
    s["s"], s["e"] = ns(s.session_start), ns(s.session_end)
    s = s.sort_values(["pid", "title_id", "s"])
    return {k: g[["s", "e", "duration"]].to_numpy() for k, g in s.groupby(["pid", "title_id"])}


def occupied(ints, lo, days=POST):
    hi = lo + days * NS_DAY
    a = ints[(ints[:, 0] < hi) & (ints[:, 1] > lo)]
    bins = set()
    for x, y in a[:, :2].astype("int64"):
        x, y = max(x, lo), min(y, hi)
        bins.update(range((x - lo) // NS_DAY, (y - 1 - lo) // NS_DAY + 1))
    return len(bins)


def post_return(F, S):
    """Activity after the first return, and the first returning session."""
    rows = []
    for z in F[F.event].itertuples():
        a = S[(z.pid, z.appid)]
        r = int(z.nextn)
        first = a[a[:, 0] == r]
        starts = a[(a[:, 0] >= r) & (a[:, 0] < r + POST * NS_DAY), 0]
        rows.append((z.event_id, occupied(a, r), len(np.unique((starts - r) // NS_DAY)),
                     first[:, 1].max() if len(first) else np.nan, first[:, 2].sum() if len(first) else np.nan))
    P = pd.DataFrame(rows, columns=["event_id", "D_post", "D_post_starts", "first_end", "first_min"])
    return F.merge(P, on="event_id", how="left")


# ------------------------------------------------------------ resampling
def player_index(z):
    codes, pids = pd.factorize(z.pid)
    return codes, len(pids)


def boot_counts(n_players, reps, seed):
    rng = np.random.default_rng(seed)
    return rng.multinomial(n_players, np.full(n_players, 1 / n_players), size=reps).astype(float)


def per_player(codes, n, x):
    return np.bincount(codes, weights=x, minlength=n)


def estimand_weights(z):
    """Select one first break and assign weights before conditioning on outcomes."""
    nb = z.groupby("pid").pid.transform("size").to_numpy()
    first_ids = z.sort_values(["t0n", "event_id"]).drop_duplicates("pid").event_id
    return {"event": np.ones(len(z)), "player": 1 / nb,
            "first": z.event_id.isin(first_ids).to_numpy(float)}


def ratio_stats(z, num_cols, den_col, reps=1000, seed=1):
    """Point estimates and intervals for sum(w*num)/sum(w*den) under the three estimands."""
    out = {}
    codes, n = player_index(z)
    C = boot_counts(n, reps, seed)
    for est, w in estimand_weights(z).items():
        den = per_player(codes, n, w * z[den_col].to_numpy(float))
        for c in num_cols:
            num = per_player(codes, n, w * z[c].to_numpy(float))
            bd = C @ den
            # A conditional rate is undefined in resamples with no eligible return.
            ok = bd > 0
            if den.sum() == 0:
                out[(est, c)] = (np.nan, np.nan, np.nan)
            else:
                b = (C @ num)[ok] / bd[ok]
                out[(est, c)] = (num.sum() / den.sum(), *np.quantile(b, [.025, .975]))
    return out


# ------------------------------------------------------------ 1. funnel
def funnel(B):
    rows = []
    groups = [("open-ended (all titles)", B[B.cls == "open_ended"]), ("story / campaign", B[B.cls == "story_finite"])] + \
             [(t, B[B.appid == t]) for t in TITLES]
    for name, z in groups:
        z = z.reset_index(drop=True).copy()
        z["one"] = 1.0
        cols = []
        for h in (14, 30, 90, 180):
            ret = z.event & (z.time < h)
            z[f"returned_{h}"] = ret.astype(float)
            z[f"reengaged_{h}"] = (ret & z.rec).astype(float)
            cols += [f"returned_{h}", f"reengaged_{h}"]
        st = ratio_stats(z, cols, "one", seed=11)
        # Condition on return without reselecting first breaks or reweighting players.
        # Non-returners stay in the cohort with zero numerator and denominator;
        # use where (not multiplication) because their D_post may be NaN.
        ret = z.returned_180 == 1
        z["post_days_returned"] = z.D_post.where(ret, 0.0)
        z["visit1_returned"] = (ret & (z.D_post == 1)).astype(float)
        sr = ratio_stats(z, ["post_days_returned", "visit1_returned", "reengaged_180"], "returned_180", seed=12)
        for est in ("event", "player", "first"):
            row = {"group": name, "estimand": est, "breaks": len(z) if est != "first" else z.pid.nunique(),
                   "players": z.pid.nunique()}
            for c in cols:
                row[c], row[c + "_lo"], row[c + "_hi"] = st[(est, c)]
            for c, lab in [("post_days_returned", "mean_active_days_after_return"), ("visit1_returned", "short_visit_share"), ("reengaged_180", "reengaged_share_of_returners")]:
                row[lab], row[lab + "_lo"], row[lab + "_hi"] = sr[(est, c)]
            rows.append(row)
    T = pd.DataFrame(rows)
    T.to_csv(OUT / "funnel_by_horizon.csv", index=False)
    return T


# ------------------------------------- 2. early vs late return, standardized
def when(t):
    return np.select([t < 14, t < 30, t < HMAX], ["7-13", "14-29", "30-179"], "180+")


def early_late(B, reps=1000, seed=21, min_cell=10):
    r = B[(B.cls == "open_ended") & B.event & (B.time < HMAX) & (B.tier != "1-3")].copy()
    r["when"] = when(r.time.to_numpy())
    r = r[r.when.isin(["7-13", "30-179"])].reset_index(drop=True)
    r["cell"] = r.appid + " | " + r.tier
    cnt = r.groupby(["cell", "when"]).size().unstack(fill_value=0)
    keep = cnt[(cnt["7-13"] >= min_cell) & (cnt["30-179"] >= min_cell)].index
    r = r[r.cell.isin(keep)].reset_index(drop=True)
    target = r.cell.value_counts(normalize=True).sort_index()
    cells = list(target.index)
    r["visit1"] = (r.D_post == 1).astype(float)
    r["middle"] = ((r.D_post > 1) & ~r.rec).astype(float)
    r["recf"] = r.rec.astype(float)
    codes, n = player_index(r)
    ci = pd.Categorical(r.cell, categories=cells).codes
    C = boot_counts(n, reps, seed)
    outs = {"visit1": "short visit (1 active day)", "middle": "in between", "recf": "re-engaged (prior frequency)",
            "D_post": "mean active days in 14 days"}
    rows = []
    for k, lab in outs.items():
        res = {}
        for g in ["7-13", "30-179"]:
            m = (r.when == g).to_numpy()
            # player x cell sums for numerator and count
            num = np.zeros((n, len(cells))); den = np.zeros((n, len(cells)))
            np.add.at(num, (codes[m], ci[m]), r.loc[m, k].to_numpy(float))
            np.add.at(den, (codes[m], ci[m]), 1.0)
            point = (num.sum(0) / den.sum(0)) @ target.to_numpy()
            bn, bd = C @ num, C @ den
            ok = (bd > 0).all(1)
            bmeans = np.where(bd > 0, bn / np.where(bd > 0, bd, 1), np.nan) @ target.to_numpy()
            res[g] = (point, bmeans, ok)
        ok = res["7-13"][2] & res["30-179"][2]
        d = res["30-179"][1] - res["7-13"][1]
        rows.append({"outcome": lab, "return_7_13": res["7-13"][0], "return_30_179": res["30-179"][0],
                     "late_minus_early": res["30-179"][0] - res["7-13"][0],
                     "lo": np.quantile(d[ok], .025), "hi": np.quantile(d[ok], .975),
                     "returns": len(r), "players": n, "cells": len(cells), "resamples_evaluable": int(ok.sum()), "resamples": reps})
    T = pd.DataFrame(rows)
    T.to_csv(OUT / "early_vs_late_standardized.csv", index=False)
    return T


# ------------------------------- 3. activity after return by prior frequency
def intensity(B, reps=1000, seed=31):
    r = B[(B.cls == "open_ended") & B.event & (B.time < HMAX) & (B.tier != "1-3")].copy()
    r["when"] = when(r.time.to_numpy())
    rows = []
    for (tier, w), z in r.groupby(["tier", "when"]):
        z = z.reset_index(drop=True).copy(); z["one"] = 1.0
        st = ratio_stats(z, ["D_post"], "one", reps=reps, seed=seed)
        p, lo, hi = st[("event", "D_post")]
        pp, plo, phi = st[("player", "D_post")]
        rows.append({"prior_active_days": tier, "first_return": w, "returns": len(z), "players": z.pid.nunique(),
                     "mean_active_days_after": p, "lo": lo, "hi": hi,
                     "player_equal_mean": pp, "player_equal_lo": plo, "player_equal_hi": phi})
    T = pd.DataFrame(rows)
    order = {"4-7": 0, "8-13": 1, "14-28": 2}; worder = {"7-13": 0, "14-29": 1, "30-179": 2}
    T = T.sort_values(["prior_active_days", "first_return"], key=lambda s: s.map(order if s.name == "prior_active_days" else worder))
    T.to_csv(OUT / "activity_after_return_by_prior.csv", index=False)
    return T


def within_pair(B, reps=1000, seed=33):
    """Does prior frequency still separate players after a long gap, within the same player and title?

    Returns before day 180 at 7-13 or 30-179 days, in player x title pairs that have both kinds.
    Linear model of active days in the 14 days after the return on prior active days (per 5 days),
    a late indicator, their interaction and calendar quarter of the break, with one fixed effect per
    player x title pair (estimated by demeaning). Intervals: player resamples.
    Compare with the across-player version (no pair effects) on all such returns.
    """
    r = B[(B.cls == "open_ended") & B.event & (B.time < HMAX)].copy()
    r["late"] = (r.time >= 30).astype(float)
    r = r[(r.time < 14) | (r.time >= 30)].reset_index(drop=True)
    r["pair"] = r.pid + " | " + r.appid
    r["q"] = pd.to_datetime(r.t0n, unit="ns").dt.to_period("Q").astype(str)
    both = r.groupby("pair").late.agg(["min", "max"])
    def design(z, fe):
        X = pd.DataFrame({"prior5": z.focal_days28 / 5, "late": z.late, "prior5_x_late": z.focal_days28 / 5 * z.late})
        X = pd.concat([X, pd.get_dummies(z.q, prefix="q", drop_first=True, dtype=float)], axis=1)
        y = z.D_post.astype(float)
        if fe:
            X = X - X.groupby(z.pair.values).transform("mean"); y = y - y.groupby(z.pair.values).transform("mean")
        else:
            X.insert(0, "const", 1.0)
        return X, y
    def fit(z, fe):
        X, y = design(z, fe)
        b = np.linalg.lstsq(X.to_numpy(float), y.to_numpy(float), rcond=None)[0]
        return dict(zip(X.columns, b))
    rows = []
    for lab, z, fe in [("across players (all such returns)", r, False),
                       ("within player x title (pairs with both)", r[r.pair.isin(both[(both["min"] == 0) & (both["max"] == 1)].index)].reset_index(drop=True), True)]:
        est = fit(z, fe)
        pids = z.pid.unique(); idx = z.groupby("pid").indices; rng = np.random.default_rng(seed)
        bs = []
        for _ in range(reps):
            zz = z.iloc[np.concatenate([idx[p] for p in rng.choice(pids, len(pids))])].reset_index(drop=True)
            bs.append(fit(zz, fe))
        for k in ["prior5", "late", "prior5_x_late"]:
            v = np.array([b.get(k, np.nan) for b in bs])
            rows.append({"model": lab, "term": k, "estimate": est[k], "lo": np.nanquantile(v, .025), "hi": np.nanquantile(v, .975),
                         "returns": len(z), "players": z.pid.nunique(), "pairs": z.pair.nunique()})
    T = pd.DataFrame(rows)
    T.to_csv(OUT / "prior_frequency_after_gap_models.csv", index=False)
    return T


# --------------------------------------- 4. title cases at the 180-day horizon
def titles(B, min_breaks=100):
    rows = []
    ref = B[B.event & (B.time < HMAX)].tier.value_counts(normalize=True)
    for t, z in B[B.cls.isin(["open_ended", "mixed", "story_finite"])].groupby("appid"):
        if len(z) < min_breaks:
            continue
        z = z.reset_index(drop=True).copy(); z["one"] = 1.0
        z["ret"] = (z.event & (z.time < HMAX)).astype(float)
        z["re"] = (z.ret.astype(bool) & z.rec).astype(float)
        st = ratio_stats(z, ["ret", "re"], "one", seed=41)
        r = z[z.ret == 1].reset_index(drop=True).copy(); r["one"] = 1.0
        r["visit1"] = (r.D_post == 1).astype(float)
        sr = ratio_stats(r, ["rec", "visit1", "D_post"], "one", seed=42)
        # standardized to the prior-activity mix of all returners in the cohort: the re-engagement
        # bar rises with prior frequency, so titles with heavier players would otherwise look worse
        r["w"] = r.tier.map(ref / r.tier.value_counts(normalize=True)).astype(float)
        r["wrec"] = r.w * r.rec
        ss = ratio_stats(r, ["wrec"], "w", seed=43)
        row = {"title": t, "type": z.cls.iloc[0], "breaks": len(z), "players": z.pid.nunique(),
               "mean_prior_active_days": z.focal_days28.mean()}
        for k, lab in [("ret", "returned_by_180"), ("re", "reengaged_by_180")]:
            row[lab], row[lab + "_lo"], row[lab + "_hi"] = st[("event", k)]
        for k, lab in [("rec", "reengaged_share_of_returners"), ("visit1", "short_visit_share_of_returners"), ("D_post", "mean_active_days_after_return")]:
            row[lab], row[lab + "_lo"], row[lab + "_hi"] = sr[("event", k)]
        row["reengaged_by_180_player_equal"] = st[("player", "re")][0]
        row["reengaged_share_std"], row["reengaged_share_std_lo"], row["reengaged_share_std_hi"] = ss[("event", "wrec")]
        rows.append(row)
    T = pd.DataFrame(rows).sort_values("reengaged_share_std", ascending=False)
    T.to_csv(OUT / "title_cases_180d.csv", index=False)
    return T


# ------------------------- 5. first session after return: endpoint sensitivity
def first_session(F, S, reps=1000, seed=51):
    """Short (<= 0.5x usual) vs usual (0.5-1.5x) first session after a return within days 7-13.

    Usual = median length of this player's sessions of the title in [t0-28d, t0).
    Outcome A: no session starts within 14 days after the first session ends.
    Outcome B: no session starts in [24 h, 14 days) after it ends, i.e. a
    same-day restart no longer counts as continued play (window is 13 days long).
    All prior-activity levels (1-28 days). Standardized over title x prior-activity
    (1-3, 4-7, 8-13, 14-28 days) cells with both groups present (>=5 each).
    """
    r = F[(F.cls == "open_ended") & (F.returned == 1)].copy()
    r = r[r.covn >= r.first_end + POST * NS_DAY].reset_index(drop=True)
    usual, a0, a1 = [], [], []
    for z in r.itertuples():
        a = S[(z.pid, z.appid)]
        pre = a[(a[:, 0] >= z.t0n - 28 * NS_DAY) & (a[:, 0] < z.t0n), 2]
        usual.append(np.median(pre) if len(pre) else np.nan)
        later = a[a[:, 0] >= z.first_end, 0]
        a0.append(not ((later < z.first_end + POST * NS_DAY)).any())
        a1.append(not ((later >= z.first_end + NS_DAY) & (later < z.first_end + POST * NS_DAY)).any())
    r["usual"], r["none_0_14"], r["none_1_14"] = usual, a0, a1
    r["rel"] = r.first_min / r.usual
    r["grp"] = np.select([r.rel <= .5, r.rel <= 1.5], ["short", "usual"], "long")
    r = r[r.grp != "long"].reset_index(drop=True)
    r["only_first_day"] = (r.none_1_14 & ~r.none_0_14)
    r["cell"] = r.appid + " | " + r.tier
    cnt = r.groupby(["cell", "grp"]).size().unstack(fill_value=0)
    r = r[r.cell.isin(cnt[(cnt.short >= 5) & (cnt.usual >= 5)].index)].reset_index(drop=True)
    cells = sorted(r.cell.unique()); target = r.cell.value_counts(normalize=True).reindex(cells).to_numpy()
    codes, n = player_index(r); ci = pd.Categorical(r.cell, categories=cells).codes
    C = boot_counts(n, reps, seed)
    rows = []
    for k, lab in [("none_0_14", "no further session in [0, 14 days) after the first session"),
                   ("none_1_14", "no further session in [24 hours, 14 days) after the first session"),
                   ("only_first_day", "played again only within the first 24 hours")]:
        res = {}
        for g in ["short", "usual"]:
            m = (r.grp == g).to_numpy()
            num = np.zeros((n, len(cells))); den = np.zeros((n, len(cells)))
            np.add.at(num, (codes[m], ci[m]), r.loc[m, k].to_numpy(float)); np.add.at(den, (codes[m], ci[m]), 1.0)
            bn, bd = C @ num, C @ den
            res[g] = ((num.sum(0) / den.sum(0)) @ target, np.where(bd > 0, bn / np.where(bd > 0, bd, 1), np.nan) @ target, (bd > 0).all(1))
        ok = res["short"][2] & res["usual"][2]; d = res["short"][1] - res["usual"][1]
        rows.append({"outcome": lab, "short_first_session": res["short"][0], "usual_first_session": res["usual"][0],
                     "short_minus_usual": res["short"][0] - res["usual"][0], "lo": np.quantile(d[ok], .025), "hi": np.quantile(d[ok], .975),
                     "returns": len(r), "players": n, "short_n": int((r.grp == "short").sum()), "cells": len(cells), "resamples_evaluable": int(ok.sum())})
    T = pd.DataFrame(rows)
    T.to_csv(OUT / "first_session_endpoint_sensitivity.csv", index=False)
    return T


# ---------------------------------------------------------------- figure
SHORT = {"Super Smash Bros Ultimate": "Smash Bros. Ultimate", "Animal Crossing New Horizons": "Animal Crossing NH",
         "The Legend of Zelda Tears of the Kingdom": "Zelda: Tears of the Kingdom", "The Legend of Zelda Breath of the Wild": "Zelda: Breath of the Wild",
         "Super Mario Party Jamboree": "Mario Party Jamboree", "Pokemon Scarlet / Violet": "Pokémon Scarlet/Violet",
         "Pokemon Sword / Shield": "Pokémon Sword/Shield", "Pokemon Legends Arceus": "Pokémon Legends Arceus",
         "Super Mario Bros Wonder": "Super Mario Bros. Wonder", "Super Mario 3D World Bowsers Fury": "Mario 3D World + Bowser's Fury",
         "Nintendo Switch Sports": "Switch Sports"}


def figure(Fn, EL, TC):
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch
    plt.rcParams.update({"font.size": 9, "axes.titlesize": 10, "axes.labelsize": 9, "xtick.labelsize": 8, "ytick.labelsize": 8,
                         "legend.fontsize": 7.5, "legend.frameon": False, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.titlelocation": "left", "savefig.dpi": 200, "savefig.bbox": "tight"})
    BLUE, ORANGE, GREY = "#1f6f99", "#c2622d", "#9a9a9a"
    fig, ax = plt.subplots(1, 3, figsize=(14, 4.6), gridspec_kw={"width_ratios": [1, 1, 1.05], "wspace": 0.95})

    a = ax[0]; f = Fn[(Fn.group == "open-ended (all titles)")]
    hs = [14, 30, 90, 180]
    for est, ls, mk in [("event", "-", "o"), ("player", "--", "s")]:
        r = f[f.estimand == est].iloc[0]
        for k, col in [("returned", BLUE), ("reengaged", ORANGE)]:
            y = np.array([r[f"{k}_{h}"] for h in hs]) * 100
            lo = np.array([r[f"{k}_{h}_lo"] for h in hs]) * 100; hi = np.array([r[f"{k}_{h}_hi"] for h in hs]) * 100
            a.errorbar(range(4), y, yerr=[y - lo, hi - y], color=col, ls=ls, marker=mk, ms=4, capsize=2, lw=1.5)
    a.set_xticks(range(4), [f"day {h}" for h in hs]); a.set_ylabel("% of breaks")
    a.set_xlabel("First return before")
    a.set_title("a  Most come back; few come back to play")
    a.legend(handles=[Line2D([], [], color=BLUE, lw=2, label="Came back"), Line2D([], [], color=ORANGE, lw=2, label="Back to prior frequency"),
                      Line2D([], [], color="#444", ls="-", marker="o", ms=4, label="per break"),
                      Line2D([], [], color="#444", ls="--", marker="s", ms=4, label="per player (equal weight)")],
             loc="upper left", handlelength=2.2, borderaxespad=0.2)
    a.set_ylim(0, 118); a.set_yticks(range(0, 101, 20))

    b = ax[1]
    lab = {"short visit (1 active day)": "Short visit\n(1 day)", "in between": "In between", "re-engaged (prior frequency)": "Back to prior\nfrequency"}
    e = EL[EL.outcome.isin(lab)].set_index("outcome").loc[list(lab)]
    x = np.arange(3); wdt = .36
    b.bar(x - wdt / 2, e.return_7_13 * 100, wdt, color=BLUE, label="Back after 7-13 days")
    b.bar(x + wdt / 2, e.return_30_179 * 100, wdt, color=ORANGE, label="Back after 30-179 days")
    for i, (_, r) in enumerate(e.iterrows()):
        b.text(i, max(r.return_7_13, r.return_30_179) * 100 + 2.5, f"{r.late_minus_early * 100:+.0f} pts\n[{r.lo * 100:+.0f}, {r.hi * 100:+.0f}]",
               ha="center", va="bottom", fontsize=7, color="#333")
    b.set_xticks(x, list(lab.values())); b.set_ylim(0, 80); b.set_ylabel("% of returns (open-ended titles)")
    b.set_title("b  Late returns are more often one visit")
    b.legend(loc="upper right")

    c = ax[2]
    t = TC[TC.breaks >= 150].sort_values("reengaged_share_std")
    y = np.arange(len(t))
    c.barh(y, t.reengaged_share_std * 100, color=[BLUE if v == "open_ended" else GREY for v in t.type], height=.65)
    c.errorbar(t.reengaged_share_std * 100, y, xerr=[(t.reengaged_share_std - t.reengaged_share_std_lo) * 100,
               (t.reengaged_share_std_hi - t.reengaged_share_std) * 100], fmt="none", ecolor="#333", lw=.8, capsize=1.5)
    c.set_yticks(y, [f"{SHORT.get(n, n)} ({b})" for n, b in zip(t.title, t.breaks)], fontsize=7.5)
    c.set_xlabel("% of returners back to prior frequency"); c.set_xlim(0, 65)
    c.set_title("c  Returns that turn into play, by title")
    c.legend(handles=[Patch(color=BLUE, label="open-ended"), Patch(color=GREY, label="story or mixed")], loc="lower right", handlelength=1, borderaxespad=0.1)
    fig.text(0.0, -0.08, "Nintendo Switch, Open Play. Breaks of 7+ days after 4+ active days in the prior 28, with 194+ days observed after the break; a and b: "
             "open-ended titles. Back to prior frequency: active days in the 14 days after the first return at least half the prior 28-day count. "
             "b: standardized to a common title x prior-activity mix.\nc: returns before day 180, standardized to a common prior-activity mix; "
             "breaks in brackets; titles with 150+ breaks. Intervals: 95%, 1,000 player resamples. Associations only.", fontsize=7, color="#555")
    fig.savefig(FIG / "reengagement.png")
    plt.close(fig)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    F = load_events(); S = load_sessions(); print("loaded", flush=True)
    F = post_return(F, S)
    F["rec"] = (2 * F.D_post / F.focal_days28 >= 1) & F.event
    B = F[((F.covn - F.t0n) / NS_DAY >= COVER) & (F.focal_days28 >= 4)].copy()
    B.loc[B.time >= HMAX, "rec"] = False
    Fn = funnel(B); print("funnel", flush=True)
    EL = early_late(B); print("early vs late", flush=True)
    intensity(B); print("intensity", flush=True)
    within_pair(B); print("within pair", flush=True)
    TC = titles(B); print("titles", flush=True)
    first_session(F, S); print("first session", flush=True)
    figure(Fn, EL, TC)
    print("Done: reengagement/outputs/ and docs/figures/reengagement.png")
