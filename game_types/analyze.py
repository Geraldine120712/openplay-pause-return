"""Follow-up: where "recent play predicts return" breaks, by game type.

Exploratory and descriptive. Uses the break tables written by steam_v04 and
switch_v05 (features.csv.gz, not committed: run those first) plus the raw
Steam and Switch play records. Writes aggregate tables to game_types/outputs/
and the headline figure to docs/figures/return_by_type.png.

Game types
- Steam: a title is open-ended if any of its six most-voted store tags marks
  multiplayer, roguelike, sandbox, simulation, sport and similar replayable
  designs; otherwise story/campaign if a top tag marks story, RPG, adventure,
  platformer and similar; otherwise other. Titles without store tags fall back
  to a coarser IGDB rule. Demos and test builds are left out.
- Switch: hand labels for the titles with the most breaks (lists below).
"""
from pathlib import Path
import re, warnings
import numpy as np
import pandas as pd
from scipy import sparse
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[1]
D4, D5 = ROOT / "steam_v04", ROOT / "switch_v05"
OUT = ROOT / "game_types" / "outputs"
OUT.mkdir(parents=True, exist_ok=True)
DAY = pd.Timedelta(days=1)

# ---------------------------------------------------------------- game types
SW_OPEN = ['Mario Kart 8 Deluxe', 'Animal Crossing New Horizons', 'Super Smash Bros Ultimate', 'Splatoon 3', 'Splatoon 2',
           'Mario Party Superstars', 'Super Mario Party Jamboree', 'Super Mario Party', 'Nintendo Switch Sports', 'Pokemon UNITE',
           'Tetris 99', 'F ZERO 99', 'Super Mario Maker 2', 'Clubhouse Games 51 Worldwide Classics', 'RingFit Adventure',
           'Pokemon Cafe ReMix', 'Super Kirby Clash', 'Kirbys Dream Buffet', 'Big Brain Academy Brain vs Brain', 'Mario Tennis Aces',
           'Mario Golf Super Rush', 'Mario Strikers Battle League', 'WarioWare Get It Together', 'Pokemon Quest']
SW_STORY = ['Pokemon Scarlet / Violet', 'The Legend of Zelda Tears of the Kingdom', 'The Legend of Zelda Breath of the Wild',
            'Pokemon Sword / Shield', 'Super Mario Bros Wonder', 'Pokemon Legends Arceus', 'Super Mario Odyssey',
            'Super Mario 3D World Bowsers Fury', 'Pokemon Brilliant Diamond / Shining Pearl', 'Super Mario 3D All Stars',
            'New Super Mario Bros U Deluxe', 'Pokemon Lets Go Pikachu / Eevee', 'Kirby and the Forgotten Land',
            'The Legend of Zelda Echoes of Wisdom', 'Luigis Mansion 3', 'Paper Mario The Thousand Year Door', 'Fire Emblem Three Houses',
            'Fire Emblem Engage', 'Super Mario RPG', 'The Legend of Zelda Links Awakening', 'Pikmin 4', 'Princess Peach Showtime',
            'The Legend of Zelda Skyward Sword HD', 'Hyrule Warriors Age of Calamity', 'Metroid Prime Remastered', 'Mario Luigi Brothership',
            'Miitopia', 'Xenoblade Chronicles 3', 'Yoshis Crafted World', 'Pokemon Mystery Dungeon Rescue Team DX',
            'Donkey Kong Country Tropical Freeze', 'Kirbys Return to Dream Land Deluxe', 'New Pokemon Snap',
            'Xenoblade Chronicles Definitive Edition', 'Mario vs Donkey Kong', 'Metroid Dread', 'Hyrule Warriors Definitive Edition',
            'Bayonetta 3', 'Pikmin 3 Deluxe', 'Captain Toad Treasure Tracker', 'Advance Wars 1 2 Re Boot Camp', 'Kirby Star Allies',
            'Fire Emblem Warriors Three Hopes', 'Luigis Mansion 2 HD', 'Xenoblade Chronicles X Definitive Edition']
OPEN_TOP = {'Multiplayer', 'Massively Multiplayer', 'MMORPG', 'PvP', 'Online Co-Op', 'Co-op', 'Competitive', 'e-sports', 'Battle Royale',
            'Hero Shooter', 'Team-Based', 'Rogue-like', 'Rogue-lite', 'Roguelike Deckbuilder', 'Action Roguelike', 'Roguelite', 'Sandbox',
            'Survival', 'Open World Survival Craft', 'Life Sim', 'Farming Sim', 'Colony Sim', 'City Builder', 'Automation', 'Idler',
            'Clicker', 'Sports', 'Racing', 'Fighting', 'Card Game', 'Deckbuilding', 'Party Game', 'Simulation', 'Strategy', 'Free to Play',
            'MOBA', 'Auto Battler', 'Base-Building', 'Management', 'Extraction Shooter', 'Looter Shooter', 'Tower Defense',
            'Grand Strategy', '4X', 'RTS', 'Turn-Based Strategy', 'Puzzle Game', 'Trading Card Game', 'Gacha', 'Social Deduction', 'Horror Co-op'}
STORY_TOP = {'Story Rich', 'RPG', 'JRPG', 'Adventure', 'Action-Adventure', 'Metroidvania', 'Platformer', '2D Platformer', '3D Platformer',
             'Precision Platformer', 'Puzzle', 'Puzzle-Platformer', 'Visual Novel', 'Point & Click', 'Souls-like', 'Walking Simulator',
             'Action RPG', 'Interactive Fiction', 'Choices Matter', 'Narrative', 'Psychological Horror', 'Survival Horror', 'Hack and Slash',
             'Singleplayer', 'Mystery', 'Detective'}
# fallback for titles without store tags (IGDB fields)
STORY_G = {'Adventure', 'Role-playing (RPG)', 'Point-and-click', 'Visual Novel', 'Platform', 'Puzzle'}
OPEN_G = {'Simulator', 'Strategy', 'Turn-based strategy (TBS)', 'Real Time Strategy (RTS)', 'Sport', 'Racing', 'Fighting', 'Card & Board Game',
          'MOBA', 'Music', 'Quiz/Trivia', 'Pinball', 'Arcade', 'Tactical'}
MULTI_M = {'Multiplayer', 'Co-operative', 'Massively Multiplayer Online (MMO)', 'Battle Royale', 'Split screen'}
OPEN_TAGS = {'Rogue-like', 'Rogue-lite', 'Roguelike Deckbuilder', 'Action Roguelike', 'Roguelite', 'Sandbox', 'Survival',
             'Open World Survival Craft', 'Replay Value', 'Procedural Generation', 'Idler', 'Clicker', 'Farming Sim', 'Life Sim', 'Colony Sim',
             'City Builder', 'Automation', 'Base-Building', 'MMORPG', 'Massively Multiplayer', 'PvP', 'Online Co-Op', 'Multiplayer', 'Co-op',
             'Competitive', 'e-sports', 'Deckbuilding', 'Card Battler', 'Party Game'}
OPEN_THEMES = {'Sandbox', 'Survival', '4X (explore', 'Party'}


def _set(x, sep=r',\s*'):
    return set() if pd.isna(x) or x == '' else {t.strip() for t in re.split(sep, str(x)) if t.strip()}


def _igdb_rule(r):
    g, m, th = _set(r.genres), _set(r.game_modes), _set(r.themes)
    tags, cats = _set(r.steam_steamspy_tags, r';\s*'), _set(r.steam_categories, r';\s*')
    if not g and not m:
        return 'unclassified'
    if (m & MULTI_M or cats & {'Multi-player', 'Online PvP', 'MMO', 'Online Co-op'} or g & OPEN_G
            or tags & OPEN_TAGS or th & OPEN_THEMES):
        return 'open_ended'
    if g & STORY_G and m <= {'Single player'}:
        return 'story_finite'
    return 'other'


def steam_type(r):
    if isinstance(r.steam_steamspy_tags, str):
        top = {t.strip() for t in r.steam_steamspy_tags.split(';')[:6]}
        return 'open_ended' if top & OPEN_TOP else 'story_finite' if top & STORY_TOP else 'other'
    return _igdb_rule(r)


def switch_type(t):
    return 'open_ended' if t in SW_OPEN else 'story_finite' if t in SW_STORY else 'other'


def load():
    meta = pd.read_csv(D4 / 'data' / 'game_metadata.csv.gz')
    m4 = meta.dropna(subset=['steam_id']).drop_duplicates('steam_id').set_index('steam_id')
    m4['cls'] = m4.apply(steam_type, axis=1)
    F4 = pd.read_csv(D4 / 'outputs' / 'features.csv.gz')
    F5 = pd.read_csv(D5 / 'outputs' / 'features.csv.gz')
    F4['cls'] = F4.appid.map(m4.cls).fillna('unclassified')
    F4.loc[F4.demo_or_test == 1, 'cls'] = 'demo_test'
    F5['cls'] = F5.appid.map(switch_type)
    F5.loc[F5.appid.str.contains(r'\(Demo\)'), 'cls'] = 'demo_test'
    for F in (F4, F5):
        for c in ['last_observation', 't0', 'confirmation', 'window_end', 'coverage_start', 'coverage_end', 'next_start']:
            if c in F:
                F[c] = pd.to_datetime(F[c], utc=True, format='mixed')
    return F4, F5, m4


def title_labels(F4, F5, m4):
    out = []
    for plat, F, name in [('Steam', F4, 'game_name'), ('Switch', F5, 'appid')]:
        g = F.groupby(['appid', 'cls']).agg(title=(name, 'first'), breaks=('returned', 'size'),
                                            test_breaks=('split', lambda s: (s == 'test').sum())).reset_index()
        g['platform'] = plat
        if plat == 'Steam':
            g['rule'] = np.where(g.appid.map(m4.steam_steamspy_tags).notna(), 'steam_top6_tags', 'igdb_fallback')
            g['steam_top6_tags'] = g.appid.map(lambda a: '; '.join(str(m4.steam_steamspy_tags.get(a)).split('; ')[:6])
                                               if isinstance(m4.steam_steamspy_tags.get(a), str) else '')
        else:
            g['rule'] = np.where(g.cls.isin(['open_ended', 'story_finite']), 'hand_label', '')
            g['steam_top6_tags'] = ''
        out.append(g)
    lab = pd.concat(out)[['platform', 'title', 'cls', 'rule', 'steam_top6_tags', 'breaks', 'test_breaks']]
    lab.rename(columns={'cls': 'type'}).sort_values(['platform', 'breaks'], ascending=[True, False]).to_csv(OUT / 'title_type_labels.csv', index=False)


# ------------------------------------------------- 0. prediction robustness
A = ['focal_minutes28', 'focal_days28', 'focal_hours28', 'focal_minutes90', 'focal_days90', 'focal_recent7_days', 'focal_active_trend',
     'last_update_minutes', 'focal_seen_days', 'monitoring_days', 'covered_history90_days']
B = ['gap_median', 'gap_q90', 'gap_cv', 'gap_share_ge7', 'seven_day_percentile', 'rhythm_missing']
Cb = ['other_minutes_pause', 'other_days_pause', 'other_any_pause', 'other_minutes28', 'other_days28']
Db = ['other_titles_pause', 'other_top_share', 'other_hhi', 'other_first_observed_share']
T = ['all_minutes28', 'all_days28', 'all_hours28', 'all_active_weeks28']
R = ['weekly_profile_similarity', 'weekly_profile_overlap', 'focal_other_time_alignment', 'weekly_profile_missing', 'alignment_missing']
LOG = {'focal_minutes28', 'focal_days28', 'focal_hours28', 'focal_minutes90', 'focal_days90', 'last_update_minutes', 'focal_seen_days',
       'monitoring_days', 'covered_history90_days', 'gap_median', 'gap_q90', 'gap_cv', 'other_minutes_pause', 'other_minutes28', 'other_titles_pause'}


def _estimator(cols, c):  # same as steam_v04/analyze_steam.py
    num = Pipeline([('impute', SimpleImputer(strategy='median', keep_empty_features=True)), ('scale', StandardScaler())])
    pre = ColumnTransformer([('num', num, cols), ('game', OneHotEncoder(handle_unknown='infrequent_if_exist', min_frequency=20), ['appid'])])
    return Pipeline([('pre', pre), ('model', LogisticRegression(C=c, max_iter=3000, random_state=20261124))])


def _fit_all(F, blocks, logcols, refit_end, keep=None):
    if keep is not None:
        F = F[keep(F)]
    x = F.copy()
    for c in logcols:
        x[c] = np.log1p(x[c])
    y = F.returned.values
    tr, va, te = (F.split == 'train').values, (F.split == 'validation').values, (F.split == 'test').values
    refit = (F.window_end <= pd.Timestamp(refit_end, tz='UTC')).values
    pred = F[te][['pid', 'appid', 'returned', 'cls']].copy()
    pred['p_constant'] = y[refit].mean()
    for name, cols in blocks.items():
        scores = []
        for c in [.1, 1., 10.]:
            m = _estimator(cols, c).fit(x[tr], y[tr])
            scores.append((np.mean((y[va] - m.predict_proba(x[va])[:, 1]) ** 2), c))
        m = _estimator(cols, min(scores)[1]).fit(x[refit], y[refit])
        pred['p_' + name] = m.predict_proba(x[te])[:, 1]
    return pred


def _rel_gain(z, new, old, n=1000, seed=20261205):
    codes, ids = pd.factorize(z.pid)
    draw = np.random.default_rng(seed).integers(0, len(ids), (n, len(ids)))
    lo = np.bincount(codes, weights=(z.returned - z['p_' + old]) ** 2)
    ln = np.bincount(codes, weights=(z.returned - z['p_' + new]) ** 2)
    dist = (lo[draw].sum(1) - ln[draw].sum(1)) / lo[draw].sum(1)
    return (lo.sum() - ln.sum()) / lo.sum(), *np.quantile(dist, [.025, .975])


def prediction_robustness(F4, F5):
    rows = []
    specs = [('Steam', F4, {'A': A, 'D': A + B + Cb + Db}, LOG, '2025-08-01', 'D', None),
             ('Switch', F5, {'A': A, 'ABCD': A + B + Cb + Db, 'ACDT': A + Cb + Db + T, 'ACDTR': A + Cb + Db + T + R}, LOG | set(T),
              '2025-01-01', 'ABCD', ('ACDTR', 'ACDT'))]
    for plat, F, blocks, logcols, end, full, extra in specs:
        def summ(z, trained, sample):
            r = {'platform': plat, 'model_trained_on': trained, 'sample': sample, 'breaks': len(z), 'players': z.pid.nunique(),
                 'titles': z.appid.nunique(), 'return_rate': z.returned.mean()}
            r['A_skill'], r['A_skill_lo'], r['A_skill_hi'] = _rel_gain(z, 'A', 'constant')
            r['gain_other_info'], r['gain_lo'], r['gain_hi'] = _rel_gain(z, full, 'A')
            if extra:
                r['gain_weekly_timing'], r['timing_lo'], r['timing_hi'] = _rel_gain(z, *extra)
            return r
        p = _fit_all(F, blocks, logcols, end)
        rows.append(summ(p, 'all titles (as in main analysis)', 'all'))
        for c in ['story_finite', 'open_ended']:
            rows.append(summ(p[p.cls == c], 'all titles (as in main analysis)', c + ' only'))
        for lab, keep in [('excluding story_finite', lambda d: d.cls != 'story_finite'), ('open_ended only', lambda d: d.cls == 'open_ended'),
                          ('story_finite only', lambda d: d.cls == 'story_finite')]:
            rows.append(summ(_fit_all(F, blocks, logcols, end, keep), 'refit: ' + lab, lab))
    pd.DataFrame(rows).to_csv(OUT / 'prediction_by_type.csv', index=False)


# ------------------------------------------- 1. slope by type, within title
def _design(d, cols, extra_groups):
    mats = [sparse.csr_matrix(np.column_stack(cols))]
    for g in extra_groups:
        k = pd.factorize(g)[0]
        mats.append(sparse.csr_matrix((np.ones(len(d)), (np.arange(len(d)), k))))
    return sparse.hstack(mats).tocsr()


def _logit(X, y):
    return LogisticRegression(C=1e4, fit_intercept=False, max_iter=5000).fit(X, y).coef_[0]


def _player_boot(d, fn, reps, seed):
    pids = d.pid.unique()
    idx = d.groupby('pid').indices
    rng = np.random.default_rng(seed)
    return np.array([fn(d.iloc[np.concatenate([idx[p] for p in rng.choice(pids, len(pids))])]) for _ in range(reps)])


def _titles_with(d, n=30):
    c = d.appid.value_counts()
    return d[d.appid.isin(c[c >= n].index)].reset_index(drop=True)


def slope_by_type(F4, F5):
    def fit(d):
        ld = np.log(d.focal_days28)
        return _logit(_design(d, [ld, ld * (d.cls == 'open_ended')], [d.appid]), d.returned)[:2]
    rows = []
    for plat, F in [('Steam', F4), ('Switch', F5)]:
        d = _titles_with(F[F.cls.isin(['open_ended', 'story_finite'])])
        est, bs = fit(d), _player_boot(d, fit, 200, 1)
        rows.append({'platform': plat, 'breaks': len(d), 'titles': d.appid.nunique(), 'players': d.pid.nunique(),
                     'slope_story': est[0], 'slope_story_lo': np.quantile(bs[:, 0], .025), 'slope_story_hi': np.quantile(bs[:, 0], .975),
                     'slope_open_minus_story': est[1], 'diff_lo': np.quantile(bs[:, 1], .025), 'diff_hi': np.quantile(bs[:, 1], .975),
                     'odds_per_doubling_story': np.exp(est[0] * np.log(2)),
                     'odds_per_doubling_open': np.exp((est[0] + est[1]) * np.log(2))})
    pd.DataFrame(rows).to_csv(OUT / 'slope_by_type_within_title.csv', index=False)


# ------------------------------------------------------------ 2. share of prior active days in the last week
# Groups by the share of the 28-day active days that fell in the last 7 days. Earlier versions called
# these "cooling / even / late burst"; that naming was wrong. Steady play of 2 days every week gives
# 2/8 = 25% and lands in the low group, and the high group (> 2/3) is impossible once a player has
# 11+ prior active days (7/11 < 2/3). The model also caps prior days at 15. These groups describe
# where activity sat in time; they do not identify burnout or a trajectory.
def _shape(F):
    F = F[F.focal_days28 >= 3].copy()
    s = F.focal_recent7_days / F.focal_days28
    F['shape'] = np.select([s <= 1 / 3, s > 2 / 3], ['low last-week share', 'high last-week share'], 'middle last-week share')
    F['stratum'] = pd.cut(F.focal_days28, [2, 7, 28], labels=['3-7', '8+'])
    F['new'] = F.focal_seen_days < 28
    return F


def saturation(F4, F5):
    def fit(d, adj):
        cols = [(d['shape'] == 'low last-week share').astype(float), (d['shape'] == 'high last-week share').astype(float), np.log1p(d.focal_minutes28)]
        if adj:
            cols += [np.log1p(d.focal_seen_days), d.new.astype(float)]
        return _logit(_design(d, cols, [d.appid, d.focal_days28.clip(upper=15)]), d.returned)[:2]
    rates, odds = [], []
    for plat, F in [('Steam', F4), ('Switch', F5)]:
        F = _shape(F)
        for typ in ['open_ended', 'story_finite']:
            r = F[F.cls == typ].groupby(['stratum', 'shape'], observed=True).agg(
                breaks=('returned', 'size'), share_new_players=('new', 'mean'), return_rate=('returned', 'mean')).reset_index()
            r['platform'], r['type'] = plat, typ
            rates.append(r)
        d = _titles_with(F[F.cls == 'open_ended'])
        for lab, sub, adj, seed in [('unadjusted', d, False, 3), ('adjusted for tenure', d, True, 5),
                                    ('players first seen >=90 days before', d[d.focal_seen_days >= 90].reset_index(drop=True), False, 5)]:
            est, bs = fit(sub, adj), np.exp(_player_boot(sub, lambda z: fit(z, adj), 150, seed))
            for j, nm in enumerate(['low last-week share', 'high last-week share']):
                odds.append({'platform': plat, 'type': 'open_ended', 'model': lab, 'group_vs_middle': nm, 'breaks': len(sub),
                             'n_shape': int((sub['shape'] == nm).sum()), 'odds_ratio': np.exp(est[j]),
                             'lo': np.quantile(bs[:, j], .025), 'hi': np.quantile(bs[:, j], .975)})
    pd.concat(rates).to_csv(OUT / 'saturation_rates.csv', index=False)
    pd.DataFrame(odds).to_csv(OUT / 'saturation_odds.csv', index=False)


# ------------------------------------------------- 3. recovery after return
def _switch_sessions():
    s = pd.read_csv(D5 / 'data' / 'nintendo.csv.gz', usecols=['pid', 'title_id', 'session_start', 'session_end', 'duration'])
    s['s'], s['e'] = pd.to_datetime(s.session_start, utc=True), pd.to_datetime(s.session_end, utc=True)
    return s[s.duration >= 1]


def _active_bins(frame, start_col, t_col, horizon=14):
    lag = (frame[t_col] - frame[start_col]) / DAY
    z = frame[(lag >= 0) & (lag < horizon)].assign(bin=lambda q: np.floor((q[t_col] - q[start_col]) / DAY).astype(int))
    return z.groupby('event_id').bin.nunique()


def recovery(F4, F5):
    sess = _switch_sessions()
    R5 = F5[(F5.returned == 1) & F5.cls.isin(['open_ended', 'story_finite'])][
        ['event_id', 'pid', 'appid', 'cls', 'next_start', 'coverage_end', 'focal_days28']].copy()
    g = sess.merge(R5, left_on=['pid', 'title_id'], right_on=['pid', 'appid'])
    first = g[g.s == g.next_start].groupby('event_id').agg(first_end=('e', 'max'), first_min=('duration', 'sum'))
    R5 = R5.merge(first, left_on='event_id', right_index=True, how='left')
    g = g.merge(first, left_on='event_id', right_index=True)
    R5['D_post'] = R5.event_id.map(_active_bins(g, 'next_start', 's'))
    R5['after_first_days14'] = R5.event_id.map(_active_bins(g[g.s >= g.first_end], 'first_end', 's')).fillna(0)
    lagp = (g.next_start - g.s) / DAY
    R5['pre_median_sess'] = R5.event_id.map(g[(lagp > 7) & (lagp <= 35)].groupby('event_id').duration.median())
    R5['censored'] = R5.coverage_end < R5.next_start + 14 * DAY
    R5['censored_after_first'] = R5.coverage_end < R5.first_end + 14 * DAY
    R5['platform'] = 'Switch'

    st = pd.read_csv(D4 / 'data' / 'steam.csv.gz', usecols=['pid', 'steam_id', 'timestamp', 'minutes'])
    st = st[st.minutes > 0]
    st['t'] = pd.to_datetime(st.timestamp, utc=True)
    R4 = F4[(F4.returned == 1) & F4.cls.isin(['open_ended', 'story_finite'])][
        ['event_id', 'pid', 'appid', 'cls', 'confirmation', 'window_end', 'coverage_end', 'focal_days28']].copy()
    h = st.merge(R4, left_on=['pid', 'steam_id'], right_on=['pid', 'appid'])
    fr = h[(h.t >= h.confirmation) & (h.t < h.window_end)].groupby('event_id').t.min().rename('next_start')
    R4 = R4.merge(fr, left_on='event_id', right_index=True, how='left')
    h = h.merge(fr, left_on='event_id', right_index=True)
    R4['D_post'] = R4.event_id.map(_active_bins(h, 'next_start', 't'))
    R4['censored'] = R4.coverage_end < R4.next_start + 14 * DAY
    R4['platform'] = 'Steam'

    Rall = pd.concat([R4, R5], ignore_index=True)
    Rall['ratio'] = 2 * Rall.D_post / Rall.focal_days28  # (D_post/14) / (D_pre/28)
    v = Rall[~Rall.censored.astype(bool) & Rall.D_post.notna()].copy()
    v['pre'] = pd.cut(v.focal_days28, [0, 1, 3, 7, 28], labels=['1', '2-3', '4-7', '8+'])
    v.groupby(['platform', 'cls', 'pre'], observed=True).agg(
        returns=('ratio', 'size'), one_day_visit=('D_post', lambda x: (x == 1).mean()), median_ratio=('ratio', 'median'),
        back_to_full=('ratio', lambda x: (x >= 1).mean()), at_least_half=('ratio', lambda x: (x >= .5).mean())
    ).reset_index().to_csv(OUT / 'recovery_by_type.csv', index=False)

    # first session after return (Switch only: Steam has no session boundaries)
    s = R5[~R5.censored_after_first.astype(bool) & R5.pre_median_sess.notna()].copy()
    s['first_cat'] = pd.cut(s.first_min / s.pre_median_sess, [0, .5, 1.5, np.inf],
                            labels=['short (<0.5x usual)', 'usual (0.5-1.5x)', 'long (>1.5x)'])
    s['pre'] = pd.cut(s.focal_days28, [0, 3, 7, 28], labels=['1-3', '4-7', '8+'])
    s['no_play_after'] = (s.after_first_days14 == 0).astype(int)
    tab = s.groupby(['cls', 'pre', 'first_cat'], observed=True).agg(
        returns=('no_play_after', 'size'), no_more_play_14d=('no_play_after', 'mean'), mean_days_after=('after_first_days14', 'mean')).reset_index()

    def short_minus_usual(z):
        out = []
        for _, q in z.groupby('pre', observed=True):
            a = q[q.first_cat == 'short (<0.5x usual)'].no_play_after.mean()
            b = q[q.first_cat == 'usual (0.5-1.5x)'].no_play_after.mean()
            out.append((a - b, len(q)))
        out = np.array(out)
        return np.average(out[:, 0], weights=out[:, 1])
    summ = []
    for typ in ['open_ended', 'story_finite']:
        z = s[s.cls == typ].reset_index(drop=True)
        bs = _player_boot(z, short_minus_usual, 500, 4)
        summ.append({'cls': typ, 'short_minus_usual_no_more_play': short_minus_usual(z),
                     'lo': np.quantile(bs, .025), 'hi': np.quantile(bs, .975), 'returns': len(z)})
    tab.to_csv(OUT / 'first_session_after_return.csv', index=False)
    pd.DataFrame(summ).to_csv(OUT / 'first_session_summary.csv', index=False)


# --------------------------------------- 4. Steam: what was played instead
def destinations(F4, m4):
    soft = set(pd.read_csv(D4 / 'outputs' / 'excluded_software.csv').appid)
    st = pd.read_csv(D4 / 'data' / 'steam.csv.gz', usecols=['pid', 'steam_id', 'timestamp', 'minutes'])
    st = st[(st.minutes > 0) & ~st.steam_id.isin(soft)]
    st['t'] = pd.to_datetime(st.timestamp, utc=True)
    st['ocls'] = st.steam_id.map(m4.cls).fillna('unclassified')
    E = F4[F4.cls == 'open_ended'][['event_id', 'pid', 'appid', 'last_observation', 'confirmation', 'returned', 'focal_days28']].copy()
    h = st.merge(E, on='pid')
    h = h[h.steam_id != h.appid]
    pause = h[(h.t > h.last_observation) & (h.t < h.confirmation)]
    prev = h[(h.t > h.last_observation - 28 * DAY) & (h.t <= h.last_observation)][['event_id', 'steam_id']].drop_duplicates()
    prev['seen'] = 1
    pause = pause.merge(prev, on=['event_id', 'steam_id'], how='left')
    pause['seen'] = pause.seen.fillna(0)
    pm = pause.groupby(['event_id', 'ocls', 'seen']).minutes.sum().unstack(['ocls', 'seen'], fill_value=0)
    col = lambda c, s: pm[(c, s)] if (c, s) in pm.columns else 0
    agg = pd.DataFrame({'open_seen': col('open_ended', 1), 'open_new': col('open_ended', 0),
                        'story': col('story_finite', 0) + col('story_finite', 1)})
    agg['other'] = pm.sum(axis=1) - agg.sum(axis=1)
    agg['total'] = pm.sum(axis=1)
    E = E.merge(agg, left_on='event_id', right_index=True, how='left').fillna({k: 0 for k in agg.columns})
    main = E[['open_seen', 'open_new', 'story', 'other']].idxmax(axis=1)
    E['dest'] = np.where(E.total == 0, 'no other play observed', main.map({
        'open_seen': 'mostly an open-ended game already played', 'open_new': 'mostly an open-ended game new in 28 days',
        'story': 'mostly a story game', 'other': 'mostly unclassified'}))
    E['other_time'] = pd.qcut(E.total.where(E.total > 0), 3, labels=['low', 'mid', 'high']).astype(str).replace('nan', 'none')
    E['pre'] = pd.cut(E.focal_days28, [0, 3, 7, 28], labels=['1-3', '4-7', '8+'])
    t = E.groupby('dest').agg(breaks=('returned', 'size'), return_rate=('returned', 'mean')).reset_index()
    w = E.groupby(['pre', 'other_time'], observed=True).size() / len(E)

    def std_rate(g):  # direct standardization to the all-break mix of prior activity x other-game time
        r = g.groupby(['pre', 'other_time'], observed=True).returned.mean()
        ww = w[r.index]
        return (r * ww).sum() / ww.sum() if g.total.gt(0).any() else np.nan
    t['standardized_return_rate'] = t.dest.map({d: std_rate(g) for d, g in E.groupby('dest')})
    t.to_csv(OUT / 'steam_break_destinations.csv', index=False)


# ----------------------------------------------------------------- figure
def figure(F4, F5):
    plt.rcParams.update({'font.size': 9, 'axes.titlesize': 9, 'axes.labelsize': 9, 'legend.fontsize': 8, 'xtick.labelsize': 7,
                         'ytick.labelsize': 7, 'axes.spines.top': False, 'axes.spines.right': False, 'legend.frameon': False,
                         'axes.titlelocation': 'left', 'savefig.dpi': 300, 'savefig.bbox': 'tight'})
    bins, labs = [0, 1, 3, 7, 11, 17, 28], ['1', '2–3', '4–7', '8–11', '12–17', '18–28']
    cols = {'open_ended': '#1f6f8b', 'story_finite': '#c46b2a'}
    names = {'open_ended': 'open-ended / replayable', 'story_finite': 'story / campaign'}
    rows = []
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 2.7), sharey=True, gridspec_kw={'wspace': 0.06})
    for ax, (plat, F), letter in zip(axs, [('Steam', F4), ('Switch', F5)], 'ab'):
        for typ in ['open_ended', 'story_finite']:
            d = F[F.cls == typ].copy()
            d['b'] = pd.cut(d.focal_days28, bins, labels=labs)
            est = d.groupby('b', observed=True).returned.mean().reindex(labs)
            bs = _player_boot(d, lambda z: z.groupby('b', observed=True).returned.mean().reindex(labs).values, 300, 7)
            lo, hi = np.nanquantile(bs, [.025, .975], axis=0)
            x = np.arange(len(labs))
            ax.fill_between(x, lo * 100, hi * 100, color=cols[typ], alpha=.18, lw=0)
            ax.plot(x, est * 100, 'o-', color=cols[typ], ms=4, lw=1.6, label=names[typ])
            n = d.groupby('b', observed=True).size().reindex(labs)
            rows += [{'platform': plat, 'type': typ, 'days_played_prev28': l, 'breaks': int(n[l]), 'return_rate': est[l],
                      'ci_lo': lo[i], 'ci_hi': hi[i]} for i, l in enumerate(labs)]
        ax.set_xticks(x, labs)
        ax.set_xlabel('Days played in the 28 days before the break')
        ax.set_title(plat)
        ax.margins(x=0.04)
        ax.text(-0.12 if letter == 'a' else -0.08, 1.04, letter, transform=ax.transAxes, fontweight='bold', fontsize=10)
    axs[0].set_ylabel('Returned within 7 days (%)')
    axs[0].set_ylim(0, 50)
    axs[0].legend(loc='upper left')
    pd.DataFrame(rows).to_csv(OUT / 'return_by_activity_and_type.csv', index=False)
    fig.savefig(ROOT / 'docs' / 'figures' / 'return_by_type.png')
    plt.close(fig)


if __name__ == '__main__':
    F4, F5, m4 = load()
    title_labels(F4, F5, m4); print('labels', flush=True)
    figure(F4, F5); print('figure', flush=True)
    slope_by_type(F4, F5); print('slopes', flush=True)
    saturation(F4, F5); print('saturation', flush=True)
    recovery(F4, F5); print('recovery', flush=True)
    destinations(F4, m4); print('destinations', flush=True)
    prediction_robustness(F4, F5); print('prediction robustness', flush=True)
    print('Done: game_types/outputs/ and docs/figures/return_by_type.png')
