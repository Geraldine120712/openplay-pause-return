"""Live-service silence: how long can a player stay away and still come back? By subtype and title.

The project's middle stage (before the re-engagement main line, see ../reengagement/). Exploratory and
descriptive; associations only. Builds on the break tables and game types of ../game_types/analyze.py.
Writes aggregate tables to live_service/outputs/ and figures to docs/figures/live_*.png.

Sections
  A. Time to next play after each 7-day break, censored at the end of observation
  B. Subtypes and hand label fixes (run before everything that uses labels)
  C. Switch long-horizon return (up to one year) by game type and prior activity
  D. Return after silence by subtype: P(back within the next 30 days | silent 14 / 30 days), and the
     day this falls below 50% (secondary; a single threshold is not a robust ranking)
  E. Same, reweighted to a common prior-activity mix
  F. Title-level curves under three estimands: each break (standardized to the platform's
     prior-activity mix), each player equal (1 / breaks per player, no other weighting), and
     each player's first break (standardized)
  G. Titles that differ from their peers (same platform and subtype)
  H. Figures

Revised December 2026 after an independent audit of an earlier private version:
  - the earlier "player-equal" curve mixed a prior-activity weight with 1 / breaks per player;
    it is replaced by a pure player-equal estimand, reported beside the other two
  - labels are fixed before the long-horizon table (Pokemon Scarlet/Violet and Sword/Shield are
    'mixed', not story)
  - tables give players at risk, not only breaks at risk; ">= 30 breaks at risk" is not 30 players
  - recovery after return by length of silence moved to ../reengagement/ (fixed horizons,
    the same activity measure before and after)
"""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import importlib.util

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("game_types_analyze", ROOT / "game_types" / "analyze.py")
p1 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(p1)

OUT = ROOT / "live_service" / "outputs"
FIG = ROOT / "docs" / "figures"
OUT.mkdir(parents=True, exist_ok=True)
DAY = pd.Timedelta(days=1)
W, MINRISK = 30, 30   # window for "return within the next W days"; minimum breaks still observed at the end of the window


# ------------------------------------------------------------------ helpers
def km(time, event, grid):
    """Kaplan-Meier survival (share not yet returned) at the grid points."""
    o = np.argsort(time, kind='stable'); t = time[o]; e = event[o]; n = len(t)
    ut, idx = np.unique(t, return_index=True)
    ev = np.add.reduceat(e.astype(float), idx)
    S = np.cumprod(1 - ev / (n - idx))
    pos = np.searchsorted(ut, grid, side='right') - 1
    return np.where(pos >= 0, S[np.maximum(pos, 0)], 1.0)


def km_curve(time, event):
    o = np.argsort(time, kind='stable'); t = time[o]; e = event[o]; n = len(t)
    ut, idx = np.unique(t, return_index=True)
    ev = np.add.reduceat(e.astype(float), idx)
    return ut, np.cumprod(1 - ev / (n - idx))


def wkm(t, e, w):
    """Weighted Kaplan-Meier."""
    o = np.argsort(t, kind='stable'); t = t[o]; e = e[o]; w = w[o]
    ut, idx = np.unique(t, return_index=True)
    ev = np.add.reduceat(e * w, idx); tot = np.add.reduceat(w, idx)
    atrisk = tot[::-1].cumsum()[::-1]
    return ut, np.cumprod(1 - ev / atrisk)


def S_at(ut, S, g):
    pos = np.searchsorted(ut, g, side='right') - 1
    return np.where(pos >= 0, S[np.maximum(pos, 0)], 1.0)


def player_resample(z, rng):
    pids = z.pid.unique(); idx = z.groupby('pid').indices
    return z.iloc[np.concatenate([idx[p] for p in rng.choice(pids, len(pids))])]


# ------------------------------------------------- A. time to next play
def build_events(F4, F5):
    st = pd.read_csv(p1.D4 / 'data' / 'steam.csv.gz', usecols=['pid', 'steam_id', 'timestamp', 'minutes'])
    st = st[st.minutes > 0]
    st['t'] = pd.to_datetime(st.timestamp, utc=True)
    E4 = F4[F4.cls.isin(['open_ended', 'story_finite'])][
        ['event_id', 'pid', 'appid', 'cls', 'last_observation', 'coverage_end', 'focal_days28', 'returned']].rename(columns={'last_observation': 't0'})
    h = st.merge(E4[['event_id', 'pid', 'appid', 't0']], left_on=['pid', 'steam_id'], right_on=['pid', 'appid'])
    E4['next'] = E4.event_id.map(h[h.t > h.t0].groupby('event_id').t.min())
    E4['platform'] = 'Steam'
    E5 = F5[F5.cls.isin(['open_ended', 'story_finite'])][
        ['event_id', 'pid', 'appid', 'cls', 't0', 'next_start', 'coverage_end', 'focal_days28', 'returned']].rename(columns={'next_start': 'next'})
    E5['platform'] = 'Switch'
    E = pd.concat([E4, E5], ignore_index=True)
    # switch_v05 writes next_start = -1 when no later session exists; it parses to 1969
    E.loc[E.next < E.t0, 'next'] = pd.NaT
    E['event'] = E.next.notna() & (E.next <= E.coverage_end)
    E['time'] = np.where(E.event, (E.next - E.t0) / DAY, (E.coverage_end - E.t0) / DAY)
    assert (E.time >= 7).all()
    # the 7-day label of the main studies must agree with "next play in [7, 14) days"
    assert ((E.event & (E.time < 14)) == E.returned.astype(bool)).all()
    E['pre'] = pd.cut(E.focal_days28, [0, 1, 3, 7, 28], labels=['1', '2-3', '4-7', '8+'])
    return E


# ------------------------------------------- C. Switch long-horizon return
def long_return(E):
    s = E[E.platform == 'Switch'].reset_index(drop=True)
    grid = np.array([14, 90, 180, 365])

    def stats(z):
        S = km(z.time.values, z.event.values, grid)
        return np.r_[1 - S, 1 - S[3] / S[0]]
    cells = [(c, p) for c in ['open_ended', 'story_finite', 'mixed'] for p in ['1', '2-3', '4-7', '8+']]
    est = {k: stats(s[(s.cls == k[0]) & (s.pre == k[1])]) for k in cells}
    pids = s.pid.unique(); idx = s.groupby('pid').indices; rng = np.random.default_rng(11)
    bs = {k: [] for k in cells}
    for _ in range(300):
        z = s.iloc[np.concatenate([idx[p] for p in rng.choice(pids, len(pids))])]
        for k in cells:
            bs[k].append(stats(z[(z.cls == k[0]) & (z.pre == k[1])]))
    names = ['ret_14d', 'ret_90d', 'ret_180d', 'ret_365d', 'late_return_given_none_by_14d']
    rows = []
    for k in cells:
        lo, hi = np.quantile(np.array(bs[k]), [.025, .975], axis=0)
        for j, n in enumerate(names):
            rows.append({'type': k[0], 'prior_days': k[1], 'measure': n, 'estimate': est[k][j], 'lo': lo[j], 'hi': hi[j],
                         'breaks': int(((s.cls == k[0]) & (s.pre == k[1])).sum())})
    pd.DataFrame(rows).to_csv(OUT / 'C_switch_long_return.csv', index=False)
    # Pokemon Scarlet/Violet: weekly count of returns after more than 30 days of silence
    pk = s[(s.appid == 'Pokemon Scarlet / Violet') & s.event & (s.time > 30)]
    wk = pk.next.dt.tz_localize(None).dt.to_period('W')
    counts = wk.value_counts().reindex(pd.period_range(wk.min(), wk.max(), freq='W'), fill_value=0)
    out = counts.rename('long_gap_returns').rename_axis('week').reset_index()
    out['week'] = out.week.astype(str)
    out['dlc_release_week'] = out.week.isin([str(pd.Period('2023-09-13', 'W')), str(pd.Period('2023-12-14', 'W'))])
    out.to_csv(OUT / 'C_pokemon_sv_long_gap_returns_by_week.csv', index=False)
    return s


# ------------------------------------------ B. subtypes and label fixes
PRIO = [('competitive PvP', {'PvP', 'Competitive', 'e-sports', 'Battle Royale', 'Hero Shooter', 'Team-Based', 'MOBA', 'Extraction Shooter'}),
        ('MMO / looter', {'MMORPG', 'Massively Multiplayer', 'Looter Shooter'}),
        ('roguelike', {'Rogue-like', 'Rogue-lite', 'Roguelike Deckbuilder', 'Action Roguelike', 'Roguelite'}),
        ('sandbox / survival', {'Sandbox', 'Survival', 'Open World Survival Craft', 'Base-Building'}),
        ('sim / management', {'Farming Sim', 'Life Sim', 'Colony Sim', 'City Builder', 'Automation', 'Management', 'Simulation', 'Idler', 'Clicker'}),
        ('strategy / card', {'Strategy', 'RTS', 'Grand Strategy', '4X', 'Turn-Based Strategy', 'Card Game', 'Deckbuilding', 'Auto Battler', 'Trading Card Game', 'Tower Defense'}),
        ('sports / racing / fighting', {'Sports', 'Racing', 'Fighting'}),
        ('co-op / party', {'Online Co-Op', 'Co-op', 'Party Game', 'Social Deduction', 'Horror Co-op'})]
SW_SUB = {'Mario Kart 8 Deluxe': 'racing', 'Animal Crossing New Horizons': 'life sim', 'Super Smash Bros Ultimate': 'competitive fighting',
          'Splatoon 3': 'competitive shooter', 'Splatoon 2': 'competitive shooter', 'Mario Party Superstars': 'party', 'Super Mario Party Jamboree': 'party',
          'Super Mario Party': 'party', 'Nintendo Switch Sports': 'sports / motion', 'Pokemon UNITE': 'competitive MOBA (free-to-play)',
          'Tetris 99': 'battle royale (online-only)', 'F ZERO 99': 'battle royale (online-only)', 'Super Mario Maker 2': 'creation',
          'Clubhouse Games 51 Worldwide Classics': 'party', 'RingFit Adventure': 'fitness', 'Pokemon Cafe ReMix': 'puzzle (free-to-play)',
          'Super Kirby Clash': 'co-op (free-to-play)', 'Kirbys Dream Buffet': 'party', 'Big Brain Academy Brain vs Brain': 'party',
          'Mario Tennis Aces': 'sports / motion', 'Mario Golf Super Rush': 'sports / motion', 'Mario Strikers Battle League': 'sports / motion',
          'WarioWare Get It Together': 'party', 'Pokemon Quest': 'puzzle (free-to-play)'}
# Steam titles without store tags, labelled by hand
HAND = {'PEAK': 'co-op / party', 'Overwatch® 2': 'competitive PvP', 'Deadlock': 'competitive PvP', 'THE FINALS': 'competitive PvP', 'Delta Force': 'competitive PvP',
        'Mage Arena': 'competitive PvP', 'REMATCH': 'competitive PvP', 'Mecha BREAK': 'competitive PvP', 'FragPunk': 'competitive PvP', 'STRAFTAT': 'competitive PvP',
        'SUPERVIVE': 'competitive PvP', 'Palia': 'MMO / looter', 'Dune: Awakening': 'MMO / looter', 'Once Human': 'MMO / looter',
        'Magic: The Gathering Arena': 'strategy / card', 'Yu-Gi-Oh!  Master Duel': 'strategy / card', 'MARVEL SNAP': 'strategy / card',
        'Umamusume: Pretty Derby': 'gacha / live-service RPG', 'Persona5: The Phantom X': 'gacha / live-service RPG', 'Limbus Company': 'gacha / live-service RPG',
        'Wuthering Waves': 'gacha / live-service RPG', 'Infinity Nikki': 'gacha / live-service RPG'}
# manual review of high-volume titles (after the first subtype run)
FIX = {'Dead by Daylight': 'competitive PvP', 'STAR WARS™ Battlefront™ II': 'competitive PvP', 'ELDEN RING NIGHTREIGN': 'co-op / party',
       'RimWorld': 'sim / management', 'VRChat': 'social platform', 'Tabletop Simulator': 'social platform',
       'Red Dead Redemption 2': 'mixed story + online', 'Grand Theft Auto V Enhanced': 'mixed story + online',
       'Pokemon Scarlet / Violet': 'story + competitive (mixed)', 'Pokemon Sword / Shield': 'story + competitive (mixed)'}


def add_subtypes(E, F4, m4):
    tags = m4.steam_steamspy_tags

    def steam_sub(a):
        t = tags.get(a)
        if not isinstance(t, str):
            return 'unlabelled'
        top = {x.strip() for x in t.split(';')[:6]}
        for name, s in PRIO:
            if top & s:
                return name
        return 'other open-ended'
    names4 = F4.drop_duplicates('appid').set_index('appid').game_name
    steam = E.platform == 'Steam'
    E['title'] = np.where(steam, E.appid.map(lambda a: names4.get(a) if not isinstance(a, str) else a), E.appid)
    E['subtype'] = None
    E.loc[E.cls == 'story_finite', 'subtype'] = 'story / campaign (reference)'
    so = steam & (E.cls == 'open_ended')
    E.loc[so, 'subtype'] = E.loc[so, 'appid'].map(steam_sub)
    E.loc[so & E.title.isin(HAND), 'subtype'] = E.loc[so & E.title.isin(HAND), 'title'].map(HAND)
    sw = (~steam) & (E.cls == 'open_ended')
    E.loc[sw, 'subtype'] = E.loc[sw, 'appid'].map(SW_SUB)
    E = E[~(steam & (E.title == 'Spacewar'))].copy()   # Valve's test app id, not a game
    fx = E.title.isin(FIX)
    E.loc[fx, 'subtype'] = E.loc[fx, 'title'].map(FIX)
    E.loc[fx & E.title.str.startswith('Pokemon'), 'cls'] = 'mixed'
    E['activity'] = np.where(E.focal_days28 <= 3, 'light (1-3 days)', 'heavy (4+ days)')
    E['tier'] = pd.cut(E.focal_days28, [0, 3, 7, 13, 28], labels=['1-3', '4-7', '8-13', '14+']).astype(str)
    labels = E.groupby(['platform', 'title', 'cls', 'subtype'], dropna=False).size().rename('breaks').reset_index().sort_values(['platform', 'breaks'], ascending=[True, False])
    labels.to_csv(OUT / 'B_title_subtype_labels.csv', index=False)
    return E


# --------------------------------------- D. silence boundary by subtype
SKIP = (None, 'unlabelled', 'other open-ended', 'social platform', 'mixed story + online')


def boundary_metrics(z, plat):
    """Return P(back within next W days | silent d days) at d = 14 and 30, and the first reliable d below 50%."""
    t = z.time.values; e = z.event.values
    ut, S = km_curve(t, e)
    d = np.arange(7, (45 if plat == 'Steam' else 180) + 1)
    ok = np.array([(t >= x + W).sum() for x in d]) >= MINRISK
    c = 1 - S_at(ut, S, d + W) / S_at(ut, S, d)
    below = ok & (c < .5)
    get = lambda x: c[d == x][0] if ok[d == x][0] else np.nan
    return {'ret_7d_after_confirm': 1 - S_at(ut, S, np.array([14.]))[0], 'p_next30_if_silent_14d': get(14), 'p_next30_if_silent_30d': get(30),
            'boundary': float(d[np.argmax(below)]) if below.any() else np.nan, 'crossed': bool(below.any()),
            'max_reliable_day': float(d[ok].max()) if ok.any() else np.nan}


def summarize_boot(est, B, keys):
    """Corrected interval rule: an interval is reported only if at least 95% of resamples give a value
    (for the boundary: cross 50% within their reliable range) and the point estimate itself exists."""
    r = {}
    for k in keys:
        r[k] = est[k]
        vals = B[k]
        okshare = vals.notna().mean() if k != 'boundary' else B.crossed.mean()
        good = okshare >= .95 and pd.notna(est[k])
        src = vals if k != 'boundary' else B.boundary[B.crossed]
        r[k + '_lo'], r[k + '_hi'] = (np.quantile(src.dropna(), [.025, .975]) if good else (np.nan, np.nan))
        r[k + '_share_resamples_evaluable'] = okshare
    r['boundary_note'] = '' if est['crossed'] else f"not below 50% within the reliable range (to day {est['max_reliable_day']:.0f})" if pd.notna(est['max_reliable_day']) else 'not estimable'
    return r


def subtype_boundaries(E):
    rows = []; rng = np.random.default_rng(21)
    keys = ['ret_7d_after_confirm', 'p_next30_if_silent_14d', 'p_next30_if_silent_30d', 'boundary']
    for plat in ['Steam', 'Switch']:
        P = E[E.platform == plat]
        for g, z in P.groupby('subtype'):
            if g in SKIP:
                continue
            for act in ['all', 'heavy (4+ days)', 'light (1-3 days)']:
                zz = (z if act == 'all' else z[z.activity == act]).reset_index(drop=True)
                if len(zz) < 120:
                    continue
                est = boundary_metrics(zz, plat)
                B = pd.DataFrame([boundary_metrics(player_resample(zz, rng), plat) for _ in range(200)])
                rows.append({'platform': plat, 'subtype': g, 'activity': act, 'breaks': len(zz), 'players': zz.pid.nunique(),
                             'at_risk_breaks_d44': int((zz.time >= 44).sum()), 'at_risk_players_d44': int(zz[zz.time >= 44].pid.nunique()),
                             'titles': ', '.join(zz.title.value_counts().head(3).index), **summarize_boot(est, B, keys),
                             'max_reliable_day': est['max_reliable_day']})
    T = pd.DataFrame(rows)
    T.to_csv(OUT / 'D_subtype_silence_boundary.csv', index=False)
    return T


# ------------------------------- E. reweighted to a common activity mix
def subtype_reweighted(E):
    H = E[E.activity == 'heavy (4+ days)']
    rows = []
    for plat, P in H.groupby('platform'):
        P = P.copy(); P['b'] = pd.cut(P.focal_days28, [3, 7, 11, 17, 28]); ref = P.b.value_counts(normalize=True)
        for g, z in P.groupby('subtype'):
            if len(z) < 120 or g in SKIP:
                continue
            w = z.b.map(ref / z.b.value_counts(normalize=True)).astype(float).values
            ut, S = wkm(z.time.values, z.event.values.astype(float), w)
            d = np.arange(7, 46 if plat == 'Steam' else 181)
            c = 1 - S_at(ut, S, d + W) / S_at(ut, S, d)
            ok = np.array([(z.time.values >= x + W).sum() for x in d]) >= MINRISK
            below = ok & (c < .5)
            rows.append({'platform': plat, 'subtype': g, 'mean_prior_days': z.focal_days28.mean(),
                         'boundary_reweighted': d[np.argmax(below)] if below.any() else np.nan,
                         'p_next30_if_silent_14d_reweighted': c[d == 14][0]})
    pd.DataFrame(rows).to_csv(OUT / 'E_subtype_boundary_reweighted.csv', index=False)


# ------------------------------------------------- F. title-level curves
def _curve(z, ref, plat, player_equal=False):
    t = z.time.values; e = z.event.values.astype(float)
    if player_equal:   # pure: each player's breaks share weight 1, no prior-activity weighting
        w = 1 / z.groupby('pid').pid.transform('size').values.astype(float)
    else:              # each break, standardized to the platform's prior-activity mix
        w = z.tier.map(ref / z.tier.value_counts(normalize=True)).astype(float).values
    ut, S = wkm(t, e, w)
    d = np.arange(7, (45 if plat == 'Steam' else 120) + 1)
    c = 1 - S_at(ut, S, d + W) / S_at(ut, S, d)
    ok = np.array([(t >= x + W).sum() for x in d]) >= MINRISK
    return d, c, ok


def _title_metrics(z, ref, plat, player_equal=False):
    d, c, ok = _curve(z, ref, plat, player_equal)
    get = lambda x: c[d == x][0] if (d == x).any() and ok[d == x][0] else np.nan
    below = ok & (c < .5)
    return {'c14': get(14), 'c30': get(30), 'c60': get(60), 'c90': get(90), 'thr': float(d[np.argmax(below)]) if below.any() else np.nan,
            'crossed': below.any(), 'maxrel': float(d[ok].max()) if ok.any() else np.nan}


def title_curves(E):
    H = E[E.tier != '1-3'].copy()
    rows, curves = [], {}
    rng = np.random.default_rng(31)
    for plat, P in H.groupby('platform'):
        ref = P.tier.value_counts(normalize=True)
        keep = P.groupby('title').size(); keep = keep[keep >= 150].index
        for title in keep:
            z = P[P.title == title].reset_index(drop=True)
            est = _title_metrics(z, ref, plat); pe = _title_metrics(z, ref, plat, True)
            curves[(plat, title)] = _curve(z, ref, plat)
            B = pd.DataFrame([_title_metrics(player_resample(z, rng), ref, plat) for _ in range(300)])
            r = {'platform': plat, 'title': title, 'subtype': z.subtype.iloc[0], 'cls': z.cls.iloc[0], 'breaks': len(z), 'players': z.pid.nunique(),
                 'mean_prior_days': z.focal_days28.mean()}
            for k in ['c14', 'c30', 'c60', 'c90']:
                r[k] = est[k]
                r[k + '_lo'], r[k + '_hi'] = (np.nanquantile(B[k], [.025, .975]) if B[k].notna().mean() >= .95 and pd.notna(est[k]) else (np.nan, np.nan))
            r['threshold'] = est['thr'] if est['crossed'] else np.nan
            r['threshold_note'] = '' if est['crossed'] else f"not below 50% within reliable range (to day {int(est['maxrel']) if pd.notna(est['maxrel']) else 'n/a'})"
            r['share_resamples_crossing'] = B.crossed.mean()
            r['threshold_lo'], r['threshold_hi'] = (np.quantile(B.thr[B.crossed], [.025, .975]) if B.crossed.mean() >= .95 and est['crossed'] else (np.nan, np.nan))
            r['player_equal_c14'], r['player_equal_c30'] = pe['c14'], pe['c30']
            for dd in [7, 14, 44, 60]:
                r[f'at_risk_breaks_d{dd}'] = int((z.time >= dd).sum()); r[f'at_risk_players_d{dd}'] = int(z[z.time >= dd].pid.nunique())
            rows.append(r)
    R = pd.DataFrame(rows)
    # first heavy break per player per title (does not depend on later returns)
    rng = np.random.default_rng(41); fb = []
    for plat, P in H.groupby('platform'):
        ref = P.tier.value_counts(normalize=True)
        for title in R[R.platform == plat].title:
            z = P[P.title == title].sort_values('t0').groupby('pid').head(1).reset_index(drop=True)

            def m(zz):
                w = zz.tier.map(ref / zz.tier.value_counts(normalize=True)).astype(float).values
                ut, S = wkm(zz.time.values, zz.event.values.astype(float), w)
                d = np.arange(7, (46 if plat == 'Steam' else 121)); c = 1 - S_at(ut, S, d + W) / S_at(ut, S, d)
                ok = np.array([(zz.time.values >= x + W).sum() for x in d]) >= MINRISK
                below = ok & (c < .5); g = lambda x: c[d == x][0] if ok[d == x][0] else np.nan
                return g(14), g(30), (float(d[np.argmax(below)]) if below.any() else np.nan)
            c14, c30, thr = m(z)
            Bf = np.array([m(z.sample(len(z), replace=True, random_state=int(rng.integers(1e9)))) for _ in range(300)])
            ok14 = ~np.isnan(Bf[:, 0])
            fb.append({'platform': plat, 'title': title, 'players_first_break': len(z), 'fb_c14': c14,
                       'fb_c14_lo': np.nanquantile(Bf[:, 0], .025) if ok14.mean() >= .95 else np.nan,
                       'fb_c14_hi': np.nanquantile(Bf[:, 0], .975) if ok14.mean() >= .95 else np.nan, 'fb_c30': c30, 'fb_threshold': thr})
    M = R.merge(pd.DataFrame(fb), on=['platform', 'title'])
    M.to_csv(OUT / 'F_title_return_curves_summary.csv', index=False)
    rc = []
    for plat, g in M.groupby('platform'):
        for other in ['fb_c14', 'player_equal_c14']:
            q = g[['c14', other]].dropna()
            rc.append({'platform': plat, 'compared_with': other, 'spearman_c14': spearmanr(q.c14, q[other]).statistic,
                       'titles_with_both_estimates': len(q), 'titles_listed': len(g)})
    pd.DataFrame(rc).to_csv(OUT / 'F_rank_agreement_first_break.csv', index=False)
    cur = [{'platform': k[0], 'title': k[1], 'days_silent': int(dd), 'p_return_next30': cc, 'reliable': bool(o)}
           for k, (d, c, ok) in curves.items() for dd, cc, o in zip(d, c, ok)]
    pd.DataFrame(cur).to_csv(OUT / 'F_title_curves_points.csv', index=False)
    return M, curves


# --------------------------------------- G. titles that differ from their peers
PEER_SKIP = ['unlabelled', 'other open-ended', 'social platform', 'mixed story + online']


def _cond(z, ref, d0, player_equal=False):
    """P(back within the next W days | silent d0 days), standardized to the tier mix ref (or pure player-equal)."""
    if len(z) < 30:
        return np.nan
    if player_equal:
        w = 1 / z.groupby('pid').pid.transform('size').values.astype(float)
    else:
        w = z.tier.map(ref / z.tier.value_counts(normalize=True)).astype(float).values
    ut, S = wkm(z.time.values, z.event.values.astype(float), w)
    if (z.time.values >= d0 + W).sum() < MINRISK:
        return np.nan
    return (1 - S_at(ut, S, np.array([d0 + W])) / S_at(ut, S, np.array([d0])))[0]


def titles_vs_peers(E, reps=200, seed=61):
    """Each title (>= 100 heavy breaks) against the other titles of the same platform and subtype.

    Falls back to the same broad class when the subtype has fewer than 2 other titles or 150 breaks
    (Switch competitive titles are alone in their subtype, so they are compared with all open-ended
    titles). Differences under a joint player resample; 'clear' when the 95% interval excludes 0.
    Many titles are compared, so a few 'clear' results are expected by chance.
    """
    H = E[(E.tier != '1-3') & E.subtype.notna() & ~E.subtype.isin(PEER_SKIP)].copy()
    rows = []; rng = np.random.default_rng(seed)
    for plat, P in H.groupby('platform'):
        ref = P.tier.value_counts(normalize=True)
        n = P.groupby('title').size()
        for t in n[n >= 100].index:
            me = P[P.title == t]; sub = me.subtype.iloc[0]; cls = me.cls.iloc[0]
            peers = P[(P.subtype == sub) & (P.title != t)]; peer_def = f'same subtype ({sub})'
            if peers.title.nunique() < 2 or len(peers) < 150:
                peers = P[(P.cls == cls) & (P.title != t)]; peer_def = f'same broad class ({cls})'
            both = pd.concat([me.assign(g='me'), peers.assign(g='peer')]).reset_index(drop=True)
            est = {d0: _cond(me, ref, d0) - _cond(peers, ref, d0) for d0 in (14, 30)}
            pids = both.pid.unique(); idx = both.groupby('pid').indices; B = {14: [], 30: []}
            for _ in range(reps):
                z = both.iloc[np.concatenate([idx[p] for p in rng.choice(pids, len(pids))])]
                for d0 in (14, 30):
                    B[d0].append(_cond(z[z.g == 'me'], ref, d0) - _cond(z[z.g == 'peer'], ref, d0))
            r = {'platform': plat, 'title': t, 'subtype': sub, 'cls': cls, 'peer_group': peer_def, 'peer_titles': peers.title.nunique(),
                 'breaks': len(me), 'players': me.pid.nunique(), 'at_risk_players_d44': int(me[me.time >= 44].pid.nunique()),
                 'c14_title': _cond(me, ref, 14), 'c14_peers': _cond(peers, ref, 14), 'c30_title': _cond(me, ref, 30), 'c30_peers': _cond(peers, ref, 30)}
            for d0 in (14, 30):
                b = np.array(B[d0]); ok = ~np.isnan(b)
                r[f'diff{d0}'] = est[d0]
                r[f'diff{d0}_lo'], r[f'diff{d0}_hi'] = (np.quantile(b[ok], [.025, .975]) if ok.mean() >= .95 and pd.notna(est[d0]) else (np.nan, np.nan))
            r['diff14_player_equal'] = _cond(me, ref, 14, True) - _cond(peers, ref, 14, True)
            rows.append(r)
    O = pd.DataFrame(rows)
    O['clear_14'] = (O.diff14_lo > 0) | (O.diff14_hi < 0)
    O['clear_30'] = (O.diff30_lo > 0) | (O.diff30_hi < 0)
    O.to_csv(OUT / 'G_titles_vs_peers.csv', index=False)
    return O


# ---------------------------------------------------------------- figures
SHORT = {'Super Smash Bros Ultimate': 'Smash Bros Ultimate', 'Animal Crossing New Horizons': 'Animal Crossing NH', 'Super Mario Party Jamboree': 'Mario Party Jamboree',
         'The Legend of Zelda Tears of the Kingdom': 'Zelda: Tears of the Kingdom', 'The Legend of Zelda Breath of the Wild': 'Zelda: Breath of the Wild',
         'The Legend of Zelda Echoes of Wisdom': 'Zelda: Echoes of Wisdom', 'Pokemon Brilliant Diamond / Shining Pearl': 'Pokémon BD/SP',
         'Pokemon Scarlet / Violet': 'Pokémon Scarlet/Violet', 'Pokemon Sword / Shield': 'Pokémon Sword/Shield', 'Pokemon Legends Arceus': 'Pokémon Legends Arceus',
         'Super Mario 3D World Bowsers Fury': "3D World + Bowser's Fury", 'Pokemon UNITE': 'Pokémon UNITE'}


def figures(s, D, M, curves, O):
    plt.rcParams.update({'font.size': 9, 'axes.titlesize': 9, 'axes.labelsize': 9, 'legend.fontsize': 8, 'xtick.labelsize': 7, 'ytick.labelsize': 7,
                         'axes.spines.top': False, 'axes.spines.right': False, 'legend.frameon': False, 'axes.titlelocation': 'left',
                         'savefig.dpi': 300, 'savefig.bbox': 'tight'})
    blue, grey = '#1f6f8b', '#9a9a9a'
    # H1: Switch one-year return curves by type and prior activity
    grid = np.arange(7, 366, 1.0); cols = {'open_ended': blue, 'story_finite': '#c46b2a'}
    names = {'open_ended': 'open-ended / replayable', 'story_finite': 'story / campaign'}
    rng = np.random.default_rng(12); boots = [player_resample(s, rng) for _ in range(200)]
    fig, axs = plt.subplots(1, 4, figsize=(7.2, 2.6), sharey=True, gridspec_kw={'wspace': 0.14})
    for ax, (pre, lab) in zip(axs, [('1', '1 day'), ('2-3', '2–3 days'), ('4-7', '4–7 days'), ('8+', '8 or more days')]):
        for c in ['open_ended', 'story_finite']:
            z = s[(s.cls == c) & (s.pre == pre)]; est = 1 - km(z.time.values, z.event.values, grid)
            bb = np.array([1 - km(q.time.values, q.event.values, grid) for q in (x[(x.cls == c) & (x.pre == pre)] for x in boots)])
            lo, hi = np.quantile(bb, [.025, .975], axis=0)
            ax.fill_between(grid, lo * 100, hi * 100, color=cols[c], alpha=.18, lw=0); ax.plot(grid, est * 100, color=cols[c], lw=1.6, label=names[c])
        ax.set_title(f'Played {lab}', fontsize=8); ax.set_xticks([0, 180, 360]); ax.set_xlim(0, 372); ax.set_ylim(0, 100)
    axs[0].set_ylabel('Returned to the game (%)')
    fig.supxlabel('Days since last play (prior play: days in the 28 days before the break)', fontsize=8, y=-0.05)
    h, l = axs[0].get_legend_handles_labels(); fig.legend(h, l, loc='lower center', bbox_to_anchor=(0.5, 1.0), ncol=2)
    fig.savefig(FIG / 'live_long_return.png'); plt.close(fig)
    # H2: return after 14 days of silence by subtype (heavy players)
    h2 = D[D.activity == 'heavy (4+ days)']
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.8), gridspec_kw={'wspace': 1.0})
    for ax, plat in zip(axs, ['Steam', 'Switch']):
        z = h2[h2.platform == plat].dropna(subset=['p_next30_if_silent_14d']).sort_values('p_next30_if_silent_14d'); y = np.arange(len(z))
        cc = np.where(z.subtype.str.contains('story / campaign'), grey, blue)
        ax.hlines(y, z.p_next30_if_silent_14d_lo * 100, z.p_next30_if_silent_14d_hi * 100, color=cc, lw=1.4)
        ax.scatter(z.p_next30_if_silent_14d * 100, y, color=cc, s=22, zorder=3)
        ax.axvline(50, color='#cccccc', lw=.8, ls='--', zorder=0)
        ax.set_yticks(y, [f"{g.replace(' (reference)', '')} ({n})" for g, n in zip(z.subtype, z.breaks)]); ax.set_xlim(0, 80); ax.set_title(plat)
    fig.supxlabel('Silent for 14 days: returned within the next 30 days (%); heavy players (4+ active days in the prior 28); breaks in brackets', fontsize=8, y=-0.02)
    fig.savefig(FIG / 'live_subtypes.png'); plt.close(fig)
    # H3: titles, silent 14 days -> back within next 30 days; all breaks vs first break
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 4.6), gridspec_kw={'wspace': 1.05})
    for ax, plat in zip(axs, ['Steam', 'Switch']):
        z = M[M.platform == plat].sort_values('c14'); y = np.arange(len(z)); cc = np.where(z.cls == 'story_finite', grey, blue)
        ax.hlines(y + .15, z.c14_lo * 100, z.c14_hi * 100, color=cc, lw=1.2); ax.scatter(z.c14 * 100, y + .15, color=cc, s=18, zorder=3, label='all breaks')
        ax.hlines(y - .15, z.fb_c14_lo * 100, z.fb_c14_hi * 100, color=cc, lw=1.0, alpha=.6)
        ax.scatter(z.fb_c14 * 100, y - .15, facecolor='white', edgecolor=cc, s=18, zorder=3, label="each player's first break")
        ax.axvline(50, color='#cccccc', lw=.8, ls='--', zorder=0)
        ax.set_yticks(y, [SHORT.get(t, t) for t in z.title]); ax.set_xlim(0, 80); ax.set_title(plat)
    h, l = axs[1].get_legend_handles_labels(); fig.legend(h, l, loc='lower center', bbox_to_anchor=(0.5, 0.98), ncol=2)
    fig.supxlabel('Silent for 14 days: returned within the next 30 days (%)', fontsize=8, y=0.0)
    fig.savefig(FIG / 'live_titles.png'); plt.close(fig)
    # H4: full curves for six Switch titles
    sel = ['Splatoon 3', 'Super Smash Bros Ultimate', 'Mario Kart 8 Deluxe', 'Animal Crossing New Horizons', 'Pokemon Scarlet / Violet', 'The Legend of Zelda Tears of the Kingdom']
    fig, ax = plt.subplots(figsize=(3.5, 2.9))
    for t, cc in zip(sel, ['#1f6f8b', '#3b8fb0', '#6aa9c4', '#c9a227', '#b35c8a', grey]):
        d, c, ok = curves[('Switch', t)]; ax.plot(d[ok], c[ok] * 100, color=cc, lw=1.5, label=SHORT.get(t, t))
    ax.axhline(50, color='#cccccc', lw=.8, ls='--', zorder=0)
    ax.set_xlabel('Days of silence'); ax.set_ylabel('Return within next 30 days (%)'); ax.set_xlim(5, 122); ax.set_ylim(0, 85); ax.set_xticks([7, 30, 60, 90, 120])
    ax.legend(fontsize=6.5, loc='upper right')
    fig.savefig(FIG / 'live_switch_curves.png'); plt.close(fig)
    # H5: titles vs peers, silent 14 days
    o = O.dropna(subset=['diff14_lo']).sort_values('diff14'); y = np.arange(len(o))
    cc = np.where(o.clear_14, np.where(o.diff14 > 0, blue, '#c2622d'), grey)
    fig, ax = plt.subplots(figsize=(4.6, 7.0))
    ax.hlines(y, o.diff14_lo * 100, o.diff14_hi * 100, color=cc, lw=1.2); ax.scatter(o.diff14 * 100, y, color=cc, s=16, zorder=3)
    ax.axvline(0, color='#999999', lw=.8)
    ax.set_yticks(y, [f"{SHORT.get(t, t)} ({p[:2]})" for t, p in zip(o.title, o.platform)], fontsize=6.5)
    ax.set_xlabel('Title minus peers, points (silent 14 days: back within 30)')
    fig.savefig(FIG / 'live_titles_vs_peers.png'); plt.close(fig)


if __name__ == '__main__':
    F4, F5, m4 = p1.load()
    E = build_events(F4, F5); print('A events', len(E), flush=True)
    E = add_subtypes(E, F4, m4); print('B subtypes', flush=True)
    s = long_return(E); print('C long return', flush=True)
    D = subtype_boundaries(E); print('D subtype boundaries', flush=True)
    subtype_reweighted(E); print('E reweighted', flush=True)
    M, curves = title_curves(E); print('F title curves', flush=True)
    O = titles_vs_peers(E); print('G titles vs peers', flush=True)
    figures(s, D, M, curves, O); print('H figures', flush=True)
    print('Done: live_service/outputs/ and docs/figures/live_*.png')
