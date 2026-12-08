# Revisions

## 2026-12-08: keep the funnel cohort fixed when conditioning on return

- **Problem.** The funnel selected each player's first qualifying break for the return rate, but selected the first *returning* break again for post-return outcomes. It also recalculated player-equal weights among returning events. Those conditional columns therefore described a different population from the rates on the same row.
- **Correction.** Fix first-break selection and `1 / qualifying breaks per player` weights within each full group before conditioning on return. Keep non-returning cases with zero conditional numerator and denominator. Resolve simultaneous first breaks by `event_id`, independently of outcomes. Resample players from the same full cohort; omit conditional bootstrap draws only if their denominator is zero.
- **Results.** The open-ended first-break conditional re-engagement share changes from 31.5% to **32.0% [28.6, 35.4]**. Mario Kart 8 Deluxe changes from 27.6% to **27.9%** under player weighting and from 32.0% to **31.7%** under first-break selection. Splatoon 3's first-break point estimate stays 25.6%; its interval is now **[16.3, 35.4]**. Other conditional means, short-visit shares and intervals are updated in `reengagement/outputs/funnel_by_horizon.csv`.
- **Unchanged.** All unconditional return/re-engagement rates and intervals, including **85.4% / 29.4%** and player-equal **71.8% / 20.5%**, are unchanged. The other five re-engagement output tables, including the **+20.1-point** early/late contrast, reproduce the previous values.
- **Presentation.** The English README, page metadata and explanatory prose now describe the headline percentages as shares of qualifying breaks. Player-equal rates are explicitly described as averages of players' event proportions, not the percentage of unique players who ever returned.
- **Rerun.** Downloaded pinned upstream data and verified all raw-file SHA-256 hashes; rebuilt the Steam and Switch event/features tables using the pinned dependency versions. The original re-engagement code reproduced all six committed CSV tables (`rtol=1e-10`, `atol=1e-12`). The corrected analysis was then rerun, and a separate direct group-by calculation agreed with all 27 funnel rows at every horizon (`atol=1e-12`). Regression tests cover outcome-dependent first-break selection, reweighting, ties and undefined conditional rates; the original published funnel failed the consistency check, and the corrected one passes.
- **Reproduction prerequisite.** The Switch stage previously compared a newly generated Steam gzip file with a historical compressed-file hash. Gzip headers vary between runs. The manifest retains the historical artifact hash and adds a decompressed CSV hash from this verified rebuild; the script checks that content hash for this generated input only. All upstream checksums remain unchanged. Validation accepts differently compressed copies of the same CSV and rejects altered CSV content.

Commands used for the data and corrected analysis:

```sh
python scripts/download_data.py
(cd steam_v04 && python analyze_steam.py --source data)
cp steam_v04/outputs/features.csv.gz switch_v05/data/steam_v04_features.csv.gz
python switch_v05/analyze.py
python reengagement/analyze.py
python -m unittest discover -s reengagement -p 'test_*.py'
```

Run with `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1`; Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, scikit-learn 1.8.0, Matplotlib 3.10.8. Player-level intermediate data remain untracked.

## December 2026: independent review

Two independent reviews were run in December 2026: an audit that re-ran the analysis package from the same inputs, and a follow-up review. Both re-ran the code from inputs with matching SHA-256 hashes.

**What reproduced.** 18 of 19 tables matched exactly; the 19th, the prediction table, differed by at most 6.5 × 10⁻¹⁰. A separate implementation of the survival calculations agreed too. So the problems below are about definitions and interpretation, not about numbers that fail to reproduce.

Each item gives the original claim, what was wrong, and what replaces it. Superseded tables stay in the repository as the record.

### Withdrawn

**1. "A short first session after coming back is not a warning sign; it looks like a routine check-in."**
- **Original:** short first session (under half the usual length) → 3.6 points *less* likely to have no play in the next 14 days [−7.1, −0.1] (Switch, open-ended).
- **Problem 1:** "usual length" was measured in a window anchored to the return ([return − 35, return − 7) days), not to the break.
- **Problem 2, decisive:** a restart within 24 hours counted as continued play. After a short first session, 15.7% of returners play again *only* within those 24 hours, against 6.9% after a usual one.
- **Now:** with the pre-break reference window, the difference is −3.7 [−7.5, +0.0] when the first 24 hours count and **+5.0 [+1.1, +9.2]** when they do not. The sign depends on the endpoint, so no conclusion about first sessions is drawn. See [`reengagement/RESULTS.md` §5](reengagement/RESULTS.md#5-first-session-after-a-return-the-answer-depends-on-the-endpoint).

**2. "Burnout before a break: a cooling pattern goes with less return; a late burst is mostly newcomers."**
- **Problem:** the groups split breaks by the share of prior active days that fell in the last week. A player who plays 2 days every week (25%) was labelled "cooling". The "late burst" group (> 2/3) is impossible for anyone with 11 or more prior active days.
- **Now:** the groups are renamed low / middle / high last-week share, and the odds ratios are unchanged. They say nothing about burnout or trajectories. See [`game_types/RESULTS.md` §2](game_types/RESULTS.md#2-where-prior-activity-sat-in-time-says-nothing-about-burnout).

**3. "Playing a story game in between pulls players away as much as a new live-service game."**
- **Problem:** open-ended destinations were split into recently played vs not, but story destinations were not, so type and novelty were mixed.
- **Now:** the follow-up review split both types symmetrically and controlled for title, prior activity, quarter and other-game time. A destination not played in the previous 28 days goes with less return: −3.5 points [−5.2, −1.8]. Story vs open-ended adds little: −1.6 [−4.4, +1.2]; interaction −0.1 [−4.4, +4.2].
- That reviewer's code is not part of this repository. The table carries a caution note ([`game_types/RESULTS.md` §4](game_types/RESULTS.md#4-steam-what-was-played-during-a-break-of-an-open-ended-game)).

### Superseded

**4. Recovery after a return** (`game_types/outputs/recovery_by_type.csv`).
- **Problem 1:** active days before the break counted every 24-hour bin a session occupies, while active days after the return counted only the bin where each session starts. Long sessions crossing a bin boundary were under-counted after the return.
- **Problem 2:** there was no fixed follow-up horizon.
- **Now:** [`reengagement/`](reengagement/) uses occupied bins on both sides and fixed horizons (days 14, 30, 90, 180), and reports three estimands side by side.

**5. The headline "It depends on whether the game has an ending."**
- **What still holds:** the within-title result. Recent play predicts return more weakly in story games: log-odds slope difference +0.22 [0.11, 0.30] on Steam, +0.17 [0.10, 0.23] on Switch. The audit reproduced it.
- **Why it moved down:** much of the gap is the obvious one (players finish story games), and the follow-up checks above weakened the type-based explanations around it.
- **Now:** the main line is the gap between coming back and coming back to play, which matters directly for live-service operations.

### Live-service silence analyses (now in [`live_service/`](live_service/))

These analyses were first shared in a private audit package. They are now in the repository, with the audit's corrections applied ([`live_service/RESULTS.md`](live_service/RESULTS.md#how-this-stage-was-revised)):

- **Weighting.** The "player-equal" curves combined a prior-activity weight with 1 / (breaks per player), so players did not weigh equally. They are replaced by a pure player-equal estimand, reported beside each-break and first-break. Rank agreement with each-break *c*<sub>14</sub>: 0.94 (Steam) and 0.97 (Switch).
- **Labels.** The one-year return table ran before the label fixes and counted Pokémon Scarlet/Violet and Sword/Shield as story. Heavy-player story return within a year moves from **72.0% to 67.4%**; the two Pokémon titles get their own row (84.8%).
- **Rank agreement.** First-break rank correlations rest on 7 of 12 (Steam) and 15 of 18 (Switch) titles with paired estimates. The table now says so.
- **Risk sets.** "At least 30 breaks at risk" is not 30 independent players, so players at risk are now reported. Tail points of the curves are not interpreted.
- **Recovery by length of silence** mixed horizons and activity measures. With returns capped at day 180 and occupied bins, full recovery moves from 30.1% to 29.4%. The share of recoveries that came after 14+ days of silence moves from 55% to 52%. The analysis moved to [`reengagement/`](reengagement/).
- **Single thresholds.** The ranking of subtypes by one "dormancy boundary" is kept as a secondary column. *c*<sub>14</sub> (silent 14 days, back within 30) is the primary measure.
- **Earlier fixes, before the audit.** A first 60-day-window pass had too few Steam breaks at risk, and its "26–31 day" boundaries are void. A bootstrap bug dropped resamples that never crossed 50%. Dead by Daylight and the Pokémon titles were mislabelled.

### Readings corrected in discussion (never published)

- **Mario Kart 8 Deluxe's "long tail".** A flat chance of returning in the next 30 days is what a memoryless process gives, so it is not evidence of a heavy tail.
- **"Win-back must happen early".** A low natural return rate after a long silence says nothing about what an intervention would achieve.
- **Pokémon Scarlet/Violet DLC weeks.** They had 14 and 15 long-gap returns, but three weeks without a release had 16–17, so they do not show a DLC effect.
