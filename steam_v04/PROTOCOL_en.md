# Steam analysis protocol (English translation)

> This is an English translation of [PROTOCOL.md](PROTOCOL.md) (Chinese original). The original was written before any Steam model results were seen and is kept unchanged as the record. If the two disagree, the original prevails.

Written before Steam model results were available. An exploratory protocol, not a preregistration.

The research question is unchanged: after a 7-day break in a game is confirmed, do personal play rhythm and the volume and composition of activity in other games add information for predicting a return in the next 7 days? Only what is observable within Steam is used, and no intervention effects are estimated.

## Observation and coverage

- Pinned to Open Play commit 7e55b04db889bfc2b2b1df5632271bd048dbe602. The Steam clean table contains 2,801 players; the raw change records contain 3,027.
- The raw table mainly records changes in cumulative playtime, not a complete log of successful fetches. Absence of a record cannot unconditionally be treated as "not playing". The owned-games table is mostly a one-off snapshot and cannot fill in daily coverage.
- accountLinked only means observation may begin; it is not assumed to imply a public profile. An "inferred observation period" begins with steamDataPublic, or with a successful fetch of game records after linking. steamDataPrivate and accountUnlinked end it. When positive and negative events coincide, the negative event wins. While linking continues, a successful fetch restarts a period.
- Absent a new negative event, the state is assumed to continue. Censoring is at 2025-10-01 UTC. Unrecorded fetch failures and per-game hiding cannot be ruled out, hence "inferred" observation period; hourly coverage is not claimed to be proven.
- The main sample requires all of [t0 − 28 days, t0 + 14 days] to fall within one inferred observation period. The first change right after a period restarts can contain playtime accumulated offline, so records at the start of a period are not used as features or activity.
- 90-day features use only history covered within the current period, and the number of covered days is added as a feature. If the period is shorter than 90 days, 90-day rhythm is not estimated. The main analysis requires full 28-day coverage; full 90-day coverage is a sensitivity analysis.
- A conservative sub-sample with raw records after the outcome window is reported separately. Because this filter depends on future activity, it is selection-biased and replaces neither the main analysis nor evidence about overall stopping rates.

## Steam event definition and features

- Steam session starts and ends are inferred from changes in cumulative time, not actual sessions. Each clean record is assigned to its timestamp (observation time), and the corrected minutes are used as time.
- Records with the same player, appid and timestamp are summed. title_id names are for display; titles are identified by appid.
- t0 is the last time a positive playtime increment was observed for the game; tc = t0 + 7 days. A break is defined when there is no positive increment for the game in (t0, tc) and the next increment is not before tc. The outcome is whether there is an increment for the game in [tc, tc + 7 days).
- Because activity is assigned to observation time rather than actual play time, this approximates "a 7-day break and return as recorded", and is especially affected by cumulative reports after offline play.
- History is (t0 − L, t0] and the break is (t0, tc); a focal increment exactly at tc counts toward the outcome, not the features. No information after the prediction time is used as a predictor.
- A: focal game's 28- and 90-day recorded time, number of active 24-hour bins, number of active hours, recent trend, minutes of the last increment, days since the game was first observed, days in the current observation period, days actually covered in the 90-day history, and appid.
- B: A + median, 90th percentile, coefficient of variation of gaps between active UTC dates over 90 days, share of gaps of 7 days or more, and the empirical percentile of 7 days. Requires 90-day coverage and at least 3 completed gaps; otherwise flagged as missing.
- C: B + other games' time, active bins and any-activity during the break, and other games' time and active bins in the previous 28 days.
- D: C + number of other games during the break, largest time share, HHI (concentration), and time share of titles not previously seen in the records.
- An "A + volume (without B)" comparison is also run. Raw playtime_forever and future owned-games snapshots are not used as features.

## Models and validation

- Same method as the earlier Xbox analysis: L2-regularized logistic regression. Same sample and split for all models; imputation, log1p transformation and standardization use training data only. Rare appids are pooled. No player IDs or class weights.
- Steam has few early records and recruitment concentrated in spring–summer 2025, so training labels must be confirmed by 2025-06-01. Validation: tc ≥ 6/1 with outcome confirmed by 8/1. The final refit uses all breaks with labels confirmed by 8/1. Test: tc ≥ 8/1 with outcome confirmed by 10/1.
- Regularization strength C ∈ {0.1, 1, 10} is chosen by validation Brier; the test set is not used for tuning. Brier, AUC, log loss and calibration are compared with per-break and per-player weights.
- A paired bootstrap clustered by test player is run 1,000 times. Repeated breaks by the same person are not treated as independent, and no external validity is claimed.
- Pre-specified strata: current observation period ≥ 90 days, focal game active in ≥ 4 bins of 28 days, the original survey sub-sample, rhythm estimable / not estimable, future records bracket the window. Strata are exploratory only, with no multiple-comparison correction across subgroups.
- The four categories of return × other-game activity are kept. Available players and breaks are tabulated per title, and candidates such as Slay the Spire are shown individually, but no causal comparison across genres is made.
- Steam and Xbox differ in participants, observation method and test period, so score differences are not evidence that one platform is better.

## Data-quality amendment

Title tabulations after the first run showed that software such as Wallpaper Engine remains in the upstream clean table, sometimes with steam_store_type = game. After seeing the first model results, and without changing the models or the hyperparameter search, the following data rule was amended: exclude appids whose steam_genres include any of the software genres Utilities, Animation & Modeling, Design & Illustration, Video Production, Audio Production, Photo Editing, Software Training, Game Development, Web Publishing; additionally exclude Wallpaper Alive, SteamVR, Steam Link and Steamworks Common Redistributables explicitly. The actual exclusion list is recorded in excluded_software.csv.

Titles with the official demo genre, or with demo / beta / playtest / test server / technical test in the name, are flagged as demos or tests, and performance on the subgroup excluding breaks on those titles is reported. Titles are not removed because of low return rates. This subgroup was added after the amendment and is treated as post hoc exploration; it is not a refit with demos removed from all history and other-title activity.

Because the first test results have already been seen, the same test period after the amendment can only be treated as an exploratory re-check, not an untouched confirmatory test. The software-genre rule may exclude tools that also have game features, and software lacking genre labels may remain, so the list is kept for re-checking.
