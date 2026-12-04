# Protocol v05: Steam–Switch cross-platform check and Switch replication (English translation)

> This is an English translation of [PROTOCOL.md](PROTOCOL.md) (Chinese original). The original was written before the Switch models were fitted, and `analyze.py` checks its SHA-256 before running, so it is kept unchanged. If the two disagree, the original prevails.

2026-12-01. Written before this round of Switch model fitting and model comparison. This protocol is not a formal preregistration. The Steam v04 results, the rough overall Switch return rate, and some of the cross-platform destinations have already been seen. The aim is a transparent cross-platform replication and a test of a new rhythm hypothesis, not entirely new independent confirmatory evidence. The original v04 files are kept.

## What is known and aims

The main Steam question remains: after a 7-day break in a game is confirmed, does the player return to that game in the next 7 days, play other titles, or show no observable activity on the platform? Switch records are limited to titles published or distributed by Nintendo. The cross-platform comparison does not identify intervention effects such as recommendations, and concurrent play is not called switching. The sample consists of people who later consented to share data, and retrospective records carry recruitment and survival selection. The same people overlap on both platforms, so this is not a validation in an independent sample.

Pinned to upstream commit 7e55b04db889bfc2b2b1df5632271bd048dbe602. Each person's pull cutoff (2025-09-26 or 2025-10-17) is set from time_of_pull in the raw Nintendo data, with an overall cut at 2025-10-01. The left edge is max(2022-05-01, account creation time). The platform providing history supports this operational coverage period, but complete hourly monitoring has not been verified, and third-party titles are not included. The last play record is not used as the main right edge.

## Cross-platform check

- The original Steam v04 breaks are the input, and their labels are not changed by these results. All four destinations are reported.
- Main denominator: the player of a Steam break is in the raw Nintendo roster, and that account's operational coverage period fully contains the outcome window. Play reappearing after the outcome window is not required.
- Sensitivity analyses: clean overlap without a future-activity requirement; first and last play records bracket the outcome window (selected on future activity); players who already played on Nintendo before confirmation; players whose intake date is not after the confirmation time.
- Positive: any clean Nintendo session overlaps [confirmation, window_end) with positive length. Whether cumulative time overlapping the window is at least 5 minutes is reported separately.
- Reported with both per-break and per-player weights, with player-level bootstrap intervals. No share is extrapolated to all Steam players or called a lower bound on the actual switching rate.
- To remove overlapping exposure, non-overlapping 7-day windows are chosen greedily per player in order of confirmation time (the next start is at or after the previous end; ties broken by event_id). Silent windows are selected separately, and other destinations shown separately. Quantities with different sampling units are not mixed in one table as if from the same population.
- In addition, each person's silent windows are merged into intervals, and the number of people with at least one Switch activity is reported as a separate estimand. The number of windows is not the number of independent players.

## Switch events and quality

- Clean actual sessions are [session_start, session_end); overlapping or adjacent sessions for the same player × title are merged. t0 is the end of a contiguous session for the game; tc = t0 + 7 days.
- A candidate is when the next start of the game is at or after tc (or there is none). The main sample requires the 28-day history, 7-day break and 7-day outcome all to lie within the operational coverage period.
- returned = the next start falls in [tc, tc + 7 days). Other titles during the outcome window are allowed. Boundaries between t0 and the next start are checked on artificial cases.
- Raw sessions with positive length, valid endpoints and an end not after the pull time are used as a quality-check aid. A raw session not fully contained in a clean session interval for the same title is taken as evidence of activity removed or not retained upstream. If it overlaps (t0, window_end) with positive length, the focal-game break is excluded, so that removed activity is not mistaken for a break or non-return. Similar evidence in the history window is only flagged; missing records are not taken as true zeros.
- Duplicate pulls of raw sessions are removed first. Abnormal durations, endpoints, sessions before account creation and similar problems are counted, not silently dropped.
- A carries over from v04: the focal game's 28- and 90-day time, active bins and hours, recent 7-day trend, last session length, days since first observed, length of coverage, and title encoding. Minutes are counted as the overlap of actual sessions with the window, and active days as 24-hour bins anchored at t0. This is not an exact replication of Steam's measurement.
- B carries over the gaps between active UTC days for the focal game over 90 days (requires a full 90-day period and at least 3 completed gaps), with the missing flag kept. C is other titles' activity volume during the break and other activity in the past 28 days. D is the number of titles during the break, largest share, HHI, and share of newly observed titles.
- New short-term rhythm R: split the past 28 days into two 14-day halves and sum time in each UTC weekday × 4-hour slot (42 cells). Cosine similarity and overlap share of the weekly time-slot distributions. In addition, predict the match with the focal game's slots in the second 14 days from the other titles' distribution in the first 14 days, to avoid constructing "the game fits my core time slots" directly from the same data. If either half has no activity or there are not enough other titles, the value is left missing; full coverage is not claimed.
- R is not called a chronotype or a misalignment of daily rhythm. A fixed GMT offset need not be treated as a full time zone. Separately, T = total time across all games in 28 days, active days, active hours and active weeks is added, and ACDT vs ACDTR is the main comparison for R, to reduce confounding by overall activity.

## Time-based validation and fixed comparisons

Train: outcome window ends on or before 2024-01-01. Validation: confirmation on or after 2024-01-01 and outcome ends on or before 2025-01-01. Refit: outcome window ends on or before 2025-01-01. Test: confirmation on or after 2025-01-01 and outcome ends on or before each person's cutoff / 2025-10-01. Labels not confirmed by a boundary do not enter the earlier period. If early training data are insufficient, that is reported as not estimable; boundaries are not quietly moved.

Models: L2 logistic regression — A, AB, AC, ABCD, ACD, ACDT, ACDTR, all on the same sample. The search over C is fixed at [0.1, 1, 10] as in v04 and chosen by validation per-break Brier. Imputation, standardization and pooling of rare title categories (fewer than 20) happen within the training / refit data only. No player IDs. No tree models, motivation interactions or psychological scales this round.

Main comparisons: AB − A, ACD − A, ABCD − A, ACDTR − ACDT, with ACD − AC added for composition. Brier, log loss, AUC and calibration are reported with both weightings. A player-level bootstrap is run 1,000 times on the same fixed test predictions; it does not include refitting or title/calendar variation shared across players. The main comparisons are reported by fixed quarter; quarters are not picked after seeing performance.

Threshold for practical meaning: as an exploratory convention, "improvement" is defined as (old_Brier − new_Brier) / old_Brier. A 1% relative Brier improvement is the reference for interpreting intervals here (not an accepted business standard). Only when the upper bound of the improvement interval is below 1% can one say that, under these models, sample and interval assumptions, an improvement of 1% or more is ruled out. If the interval crosses 1%, the evidence is insufficient, and non-significance is not restated as equivalence. Absolute Brier scores across platforms are not used to judge which platform is better.

## Persistence after return (descriptive)

For the returns within 7 days above, the 14 days after the first return are observed, and active days for the game are counted in 24-hour bins anchored at the return. Counts of 1 day, 2 days, 3 or more days, and censored (14-day coverage not met) are reported. A frequency ratio against the weekly activity rate in the 28 days before the break is reported alongside, but 3+ days is not defined as "habit recovery". Because this sample depends on actual returns and extra follow-up, it is not used as a feature in the main regression models or for main-sample selection.

## Stopping rules

After the fixed comparisons above are run as specified, no further tuning is done to chase significance. Results are kept even if there is no improvement. The psychological-experience module is not started this round. Input file hashes, the pre-fit protocol hash, the exclusion flow, code checks and all planned outputs are submitted together.

## Quality-check amendment: after seeing the first results

The first run treated every raw record with positive length (including those of a few seconds) as evidence of activity that should have remained in the clean table, and excluded 11,284 breaks. Checking upstream data-process.qmd showed that the explicit activity criterion for the Nintendo clean table is duration ≥ 1 minute, applied before merging sessions. Of the 245,983 raw records not in clean, the median was only 0.417 minutes and at least 75% were under 1 minute. Treating sub-1-minute records as activity that "should have been kept but was lost" confused a definitional threshold with a quality gap.

Amendment: align the raw quality check with the upstream criterion — first require duration ≥ 1 minute, then check for activity not in clean. The models, time split, features and search range are not changed at all. The first-version results using all positive-length raw records are kept in full as outputs_strict_any_positive, a stricter sensitivity analysis that does not drop short launches. This amendment is not based on any game's return rate or feature gains. But because the first test results have already been seen, the final results must be labeled "an exploratory cross-platform replication after amending the quality check", not confirmatory. Remaining upstream-removed activity of 1 minute or more still makes break exclusion selective, so the exclusion flow and both definitions are reported, and it cannot be inferred that everything removed was truly inactive.
