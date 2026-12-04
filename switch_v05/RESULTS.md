# Steam–Switch check and Switch replication v05 (results)

2026-12-01. Completed the check of cross-platform denominators, the fixed model comparison on Switch, and the persistence-after-return tabulation. Status: an exploratory cross-platform replication after amending the quality check, not independent confirmatory evidence.

## Main findings

1. Judging coverage by each account's pull cutoff, 655 players on both platforms have 9,332 comparable Steam breaks. Among them, 477 players have 1,386 "silent on Steam" breaks, and 230 of these had Switch activity: 16.59% per break and 15.36% per player. Reducing silent windows to non-overlapping ones gives 860 windows with 131 positive, 15.23%. 107 players had Switch activity in at least one silent window.
2. A selective denominator requiring continued Switch play afterwards gives 37.50%, but this should not be treated as a lower bound on the overall switching rate. The main conclusion is that being silent on one platform is not the same as having stopped playing on all platforms.
3. The final Switch sample is 36,785 breaks from 1,613 players. The 2025 test has 10,684 breaks from 1,301 players, with a return rate of 18.79%. Brier: A = 0.142035, ABCD = 0.141745, ACD = 0.142063; the relative improvement with all information is about 0.204%. The new time-slot regularity (R) gave no improvement.
4. 90-day rhythm was estimable for 46.47% of training data, far above Steam's 6.32%, yet no large improvement appeared. The higher estimable share does not prove that "rhythm is useless"; the result applies only to these features and models.
5. Of 7,294 returns within 7 days, 7,232 had 14 days of follow-up: 2,785 played on 1 day, 1,388 on 2 days, and 3,059 on 3 or more days. 3+ days cannot be called "back to the original frequency".

## Limitations to keep in view

- Nintendo records cover only titles published or distributed by Nintendo; this is not observation of all platforms or all games. The platform's pull cutoff is an operational observation boundary, not independent evidence of complete hourly coverage.
- Conditioning on first and last play records bracketing the window selects people who stay active. The data-donation roster and later recruitment also limit extrapolation. Overlapping breaks and independent players are not the same unit.
- Switch and Steam differ in participants, titles, history length and recording method, so cross-platform Brier differences cannot identify measurement granularity or mechanisms.
- Retrospective records come from people who later consented to share data, so the training population carries recruitment and survival selection. This is not an evaluation of real online operation at the time.
- The player-level bootstrap for fixed models does not include refitting, shared game/calendar variation, or post hoc analyst choices. 1% relative Brier is an exploratory practical reference, not a business proof. An upper bound below it here does not mean the information has no value in any model.
- All models selected 0.1, the lower end of the original C range. The search range was not widened to chase test improvements, so the results do not extrapolate to all model types. The direction of improvement by quarter is not consistent either.

## Quality-check amendment

The first version treated every raw record with positive length (including launches of a few seconds) as activity that should remain in clean, and excluded 11,284 breaks. After confirming the upstream criterion of duration ≥ 1 minute, the raw quality check was amended to require 1 minute or more as well, and in the end only 86 breaks were excluded for missing focal activity. The first-version strict results are kept in full, along with the original protocol and the pre-fit hash. Because the first results have been seen, the conclusions cannot be upgraded to confirmatory.

The clean table has 359 sessions before account creation time. This analysis bounds the start of history and follow-up by creation time, but the "days since first observed" feature reflects records only and should not be read as actual account age or when play began. The clean table has no sessions after the actual pull time; 2,043 are after this analysis's cutoff and do not enter final outcome windows. 310 final breaks carry a flag that 1+ minute focal activity in the previous 28 days was not retained upstream; they remain in the break table.

## Next stage for this project

No more rhythm features are added for now. First, the existing checks and replication are organized into an explainable case; then a decision is made on whether to start a daily-survey experience module. The latter would start from survey time points, link to specific titles, and need its own analysis protocol. That module has not been started.
