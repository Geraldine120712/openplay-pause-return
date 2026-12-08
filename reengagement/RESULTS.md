# Coming back vs coming back to play (results)

Nintendo Switch, Open Play. Exploratory and descriptive. Everything here is association; none of it estimates what a notification, event or update would cause. Definitions are in [README.md](README.md); tables are in `outputs/`. Intervals are 95% percentile intervals over 1,000 player resamples.

**Cohort.** The cohort is 7-day breaks in open-ended titles with at least 4 active days in the 28 days before the break, where the account is observed for at least 194 days afterwards. That gives 4,739 breaks from 909 players. Because of the 194-day requirement, a return before day 180 always has 14 fully observed days after it. "Active day" means an occupied rolling 24-hour bin, counted the same way before the break and after the return.

**Re-engaged** means the player came back to their prior frequency: active days in the 14 days after the first return ≥ half the active days in the 28 days before the break.

## 1. Most come back; few come back to play

`funnel_by_horizon.csv`. Columns give the first return before each day.

| Open-ended titles | Day 14 | Day 30 | Day 90 | Day 180 |
|---|---|---|---|---|
| **Came back**, each break counts once | 36.6% [34.5, 38.6] | 60.1% [57.9, 62.2] | 78.1% [76.5, 79.7] | **85.4% [84.0, 86.7]** |
| **Came back to prior frequency**, each break | 14.2% [12.9, 15.4] | 22.2% [20.5, 23.7] | 27.3% [25.6, 28.8] | **29.4% [27.7, 30.9]** |
| Came back, each player weighs equally | 24.6% [23.0, 26.3] | 43.0% [40.8, 45.2] | 61.9% [59.4, 64.3] | 71.8% [69.2, 74.2] |
| Came back to prior frequency, each player equal | 8.4% [7.6, 9.4] | 13.5% [12.3, 14.8] | 17.7% [16.3, 19.2] | 20.5% [19.0, 22.0] |
| Came back, first qualifying break per player (909) | 32.5% [29.4, 35.4] | 51.0% [47.6, 54.3] | 68.3% [65.0, 71.5] | 77.4% [74.4, 80.2] |
| Came back to prior frequency, first break per player | 11.8% [9.7, 13.9] | 16.9% [14.6, 19.4] | 21.3% [18.9, 24.2] | 24.8% [22.2, 27.6] |

Among breaks that ended with a return before day 180 (each break counted once):
- **35.7% [33.8, 37.8] were a short visit**: one active day in the 14 days after.
- 34.4% [32.9, 36.1] came back to prior frequency.
- The mean was 3.26 [3.12, 3.40] active days out of 14.

Story / campaign titles in the same cohort (3,408 breaks, 801 players): 65.0% [62.8, 67.4] came back by day 180 and 20.5% [18.9, 22.1] came back to prior frequency.

The three estimands answer different questions:
- **Each break** is what an operator counting lapse events sees.
- **Each player equal** averages the outcome proportion within each player, giving all players the same total weight across their qualifying breaks. It is not the proportion of unique players who ever returned. All four headline rates are lower under this weighting.
- **First qualifying break** is the first break in this observation window, not the first of a player's life.

First-break selection and weights are fixed on the full qualifying cohort within each group, before conditioning on return. Ties for first break are resolved by `event_id`. Conditional shares retain these choices, so the re-engaged share among returns equals the re-engagement rate divided by the return rate under each estimand. Confidence intervals resample players from that same full cohort.

Conditional re-engagement among returns before day 180, retaining the original cohort selection and weights:

| Estimand | Re-engaged share among returns (95% interval) |
|---|---|
| Each break | 34.4% [32.9, 36.1] |
| Each player equal | 28.5% [26.7, 30.4] |
| First qualifying break per player | 32.0% [28.6, 35.4] |

The gap between "came back" and "came back to prior frequency" is large under all three.

## 2. The later the return, the more often it is a single visit

`early_vs_late_standardized.csv`. This compares returns after 7–13 days with returns after 30–179 days. The comparison is limited to cells (title × prior active days 4–7, 8–13, 14–28) with at least 10 returns of each kind, and both groups are standardized to the cells' combined mix. That leaves 2,550 returns from 679 players in 19 cells. 998 of 1,000 resamples had every cell filled; intervals use those 998.

| In the 14 days after the first return | Back after 7–13 days | Back after 30–179 days | Late − early |
|---|---|---|---|
| Short visit (1 active day) | 27.8% | 47.9% | **+20.1 points [+15.9, +23.9]** |
| In between | 31.0% | 24.5% | −6.5 [−9.6, −3.2] |
| Back to prior frequency | 41.2% | 27.6% | **−13.6 [−17.3, −9.7]** |
| Mean active days | 3.68 | 2.67 | −1.01 [−1.26, −0.76] |

Late returns shift toward a single visit, and some still come back to prior frequency. The middle group shrinks less than the re-engaged group, so this is a shift toward short visits, not two separate populations of nostalgic visitors and re-hooked players.

This is not an experiment. Late returners can differ from early returners in player state, tenure or what the game released in between.

## 3. After a long gap, prior frequency separates players less (exploratory)

`activity_after_return_by_prior.csv`: mean active days in the 14 days after the first return, unadjusted, among returners before day 180.

| Prior active days (of 28) | Back after 7–13 days | Back after 14–29 | Back after 30–179 |
|---|---|---|---|
| 4–7 | 3.15 [2.95, 3.34] (819) | 2.68 [2.50, 2.86] (629) | 2.43 [2.27, 2.62] (750) |
| 8–13 | 4.04 [3.77, 4.29] (568) | 3.38 [3.08, 3.70] (331) | 2.77 [2.48, 3.10] (287) |
| 14–28 | 4.92 [4.37, 5.52] (347) | 4.50 [3.88, 5.10] (155) | 2.94 [2.46, 3.44] (162) |

Among early returners, the players who had been most active before the break are clearly the most active afterwards. Among late returners the three rows nearly converge. This uses absolute active days, so it is not the mechanical effect of a higher re-engagement bar for heavier players.

`prior_frequency_after_gap_models.csv` fits linear models of active days after the return on prior active days (per 5 days), a late-return indicator (30–179 vs 7–13 days), their interaction, and the calendar quarter:

| Model | Returns / players | Prior days (per 5) | Prior × late return |
|---|---|---|---|
| Across players | 2,933 / 714 | +0.66 [+0.47, +0.85] | **−0.45 [−0.70, −0.18]** |
| Within player × title (one effect per pair; pairs with both an early and a late return) | 1,845 / 352 (450 pairs) | −0.00 [−0.26, +0.24] | −0.42 [−0.80, −0.04] |

The across-player pattern is clear. The within-pair version is borderline. Its point estimate is the same, but the upper end of the interval sits close to zero, and an independent audit with a different specification (adding observed tenure) got −0.41 [−0.86, +0.03]. Within a pair, prior days also barely predict activity after early returns, so there is little variation left to work with.

The safe statement: *across players*, how often someone played before a break tells you less about their activity after a long gap than after a short one. Whether a long gap erases an individual's own habit is not established.

## 4. Titles: who turns a return into play

`title_cases_180d.csv`. Titles with at least 150 breaks in the cohort; returns before day 180. The re-engaged share among returners is standardized to the cohort's prior-activity mix, because the re-engagement bar rises with prior frequency.

| Title | Breaks | Came back by day 180 | Re-engaged share of returners (standardized) | Short-visit share | Mean active days after |
|---|---|---|---|---|---|
| Splatoon 3 | 429 | 88.6% | 42.3% [35.7, 47.3] | 26.8% | 4.08 |
| Animal Crossing NH | 1,426 | 82.2% | 38.3% [35.2, 41.5] | 33.3% | 3.78 |
| Smash Bros. Ultimate | 512 | 89.8% | 37.9% [33.3, 42.2] | 30.2% | 3.52 |
| Zelda: Tears of the Kingdom | 766 | 74.9% | 36.4% [32.0, 40.6] | 33.3% | 3.66 |
| Pokémon Scarlet/Violet | 911 | 81.7% | 35.9% [32.7, 39.2] | 33.6% | 3.55 |
| Mario Party Superstars | 161 | 87.6% | 31.0% [24.0, 38.5] | 41.1% | 2.64 |
| **Mario Kart 8 Deluxe** | 1,057 | **89.4%** | **29.7% [26.8, 32.8]** | 41.3% | 2.68 |
| Switch Sports | 164 | 86.0% | 26.7% [19.4, 33.8] | 48.2% | 2.31 |
| **Mario Party Jamboree** | 274 | **89.8%** | **24.8% [19.2, 31.7]** | 44.3% | 2.30 |

The full table, including smaller titles, is in the CSV.

Among the open-ended titles shown, 82–90% of qualifying breaks end with a return. They differ in what happens next:
- **Mario Kart 8 Deluxe** and the party and sports titles get the most returns and the most single visits.
- **Splatoon 3, Animal Crossing and Smash** keep a larger share of their returners.

Hypotheses only. Party and casual titles may be played on occasions such as visitors, holidays or a group, while Splatoon 3 and Animal Crossing have their own schedules (seasons, daily loops). That is testable against calendar dates and holiday weeks, but this table does not test it.

Caveats:
- The order is not stable for every title under every estimand. Unstandardized, Splatoon 3's re-engaged share of returners is 39.5% per break, but 25.6% [16.3, 35.4] when only each player's first qualifying break counts (`funnel_by_horizon.csv`; 103 players). A minority of its players pause and return many times.
- Mario Kart 8 Deluxe stays low under all three estimands: 33.3% per break, 27.9% per player, 31.7% first break, all unstandardized.
- Title-level logs cannot tell apart finishing a game, PvP, a party, a check-in, satisfaction or disappointment.

## 5. First session after a return: the answer depends on the endpoint

`first_session_endpoint_sensitivity.csv`. Open-ended titles. The sample is returns within days 7–13 (the main study's label) that have 14 observed days after the first returning session ends: 2,356 returns from 716 players.

- **Short** means a first session at most 0.5 × the player's median session length for that title in the 28 days *before the break*. **Usual** means 0.5–1.5 ×.
- Both groups are standardized over title × prior-activity cells; 949 of 1,000 resamples had every cell filled.

| Outcome | Short first session | Usual first session | Short − usual |
|---|---|---|---|
| No further session in [0, 14 days) after the first session ends | 25.2% | 28.9% | −3.7 [−7.5, +0.0] |
| No further session in [24 hours, 14 days) after it ends | 40.9% | 35.9% | **+5.0 [+1.1, +9.2]** |
| Played again *only* within the first 24 hours | 15.7% | 6.9% | +8.8 [+6.2, +11.5] |

After a short first session, players are more than twice as likely to restart within a day and then stop. When that restart counts as continued play, short first sessions look reassuring. When it does not, they look like a warning. The earlier claim ("short first sessions are routine check-ins, not a warning sign") rested on the first version and is withdrawn ([REVISIONS.md](../REVISIONS.md)).

Neither version shows that a short session *causes* anything. Session splitting, real-life interruptions and player state can drive both.

## Limits

- **Switch only, Nintendo first-party titles only.** Steam records changes in cumulative playtime, not sessions, and is observed for 3–12 months, so the same funnel cannot be built there.
- **Selection.** The cohort requires half a year of observation after the break and at least 4 prior active days.
- **The re-engagement bar rises with prior frequency.** A player active on all 28 prior days must be active on all 14 days afterwards. That is why mean active days are reported alongside.
- **Exploratory.** These cut-offs follow an independent audit's corrected definitions. Nothing was pre-registered, and no new period was held out.
- **Small cells.** Title-level intervals are wide below a few hundred breaks.
