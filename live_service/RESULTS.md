# Live-service silence: by subtype and title (results)

Exploratory and descriptive; associations only. Definitions: [README.md](README.md). Tables: `outputs/`. "Heavy" means 4+ active days in the 28 days before the break. *c*<sub>14</sub> means: silent for 14 days, then back within the next 30.

**Why this stage existed.** The game-type follow-up showed that recent play predicts return more weakly in story games. That was mostly the obvious explanation: players finish them. It also has little use for a live-service team. This stage turned to live-service games themselves and asked two questions, with specific subtypes and titles rather than "long-running games" in general:
- How long can a player stay silent and still be likely to return?
- Which games keep that window open longest?

## 1. One year out: most heavy players of open-ended games come back eventually

`C_switch_long_return.csv`, Switch, heavy players with 8+ prior active days. Kaplan–Meier, censored at the end of coverage, 300 player resamples.

| Class | Breaks | Back by day 14 | by 90 | by 180 | **by 365** | Back by 365, if not back by day 14 |
|---|---|---|---|---|---|---|
| Open-ended | 2,528 | 42.5% | 81.1% | 87.0% | **91.7% [90.4, 92.9]** | 85.6% [83.5, 87.5] |
| Mixed (Pokémon Scarlet/Violet, Sword/Shield) | 685 | 42.0% | 74.8% | 80.0% | 84.8% [80.8, 88.0] | 73.8% [67.7, 79.1] |
| Story / campaign | 1,958 | 27.6% | 56.1% | 61.8% | **67.4% [64.7, 69.8]** | 55.0% [51.8, 57.8] |

> **Revised.** The first version of this table ran before the label fixes and counted the two Pokémon titles as story. It reported story at **72.0%** by day 365 and 59.2% for the "not back by day 14" column. With the Pokémon titles in their own row, story falls to 67.4%.

Pokémon Scarlet/Violet had 14 and 15 returns after 30+ days of silence in its two DLC release weeks, against a weekly mean of 5.25 (`C_pokemon_sv_long_gap_returns_by_week.csv`). But three weeks without a release had as many or more: two December 2024 weeks with 17 each, and a March 2025 week with 16. Calendar effects (holidays, other releases) are at least as large, so this does not show a DLC effect.

![One-year return by class and prior activity](../docs/figures/live_long_return.png)

## 2. Subtypes: how long the window stays open

`D_subtype_silence_boundary.csv`, heavy players, 200 player resamples. The "below 50% from day" column is the first day of silence at which fewer than half of the still-silent breaks return within the next 30 days; 7 means it is already below 50% when the break starts.

| Platform | Subtype | Breaks / players | *c*<sub>14</sub> | *c*<sub>30</sub> | Below 50% from day | Players at risk on day 44 |
|---|---|---|---|---|---|---|
| Steam | competitive PvP | 2,369 / 813 | 47 [44, 50] | 24 [21, 28] | 14 [13, 15] | 426 |
| Steam | co-op / party | 1,992 / 749 | 40 [38, 43] | 21 [18, 24] | 10 [9, 12] | 436 |
| Steam | sports / racing / fighting | 215 / 111 | 34 [27, 43] | 17 [10, 28] | 9 [7, 11] | 63 |
| Steam | roguelike | 999 / 423 | 32 [28, 35] | 18 [14, 22] | 7 | 273 |
| Steam | MMO / looter | 713 / 355 | 31 [27, 35] | 13 [9, 16] | 8 | 210 |
| Steam | sim / management | 1,863 / 800 | 30 [28, 33] | 15 [13, 17] | 7 | 535 |
| Steam | gacha / live-service RPG | 204 / 118 | 29 [20, 39] | 17 [9, 27] | 8 | 64 |
| Steam | strategy / card | 784 / 341 | 29 [24, 33] | 12 [9, 16] | 7 | 222 |
| Steam | sandbox / survival | 1,450 / 687 | 24 [21, 27] | 12 [9, 14] | 7 | 495 |
| Steam | *story / campaign (reference)* | 2,501 / 926 | 22 [19, 24] | 10 [8, 12] | 7 | 674 |
| Switch | competitive fighting (Smash) | 650 / 167 | 58 [52, 63] | 33 [27, 40] | 19 [16, 22] | 124 |
| Switch | competitive shooter (Splatoon) | 527 / 108 | 56 [49, 63] | 34 [28, 41] | 17 [14, 20] | 82 |
| Switch | sports / motion | 226 / 76 | 53 [45, 61] | 38 [29, 46] | 18 [11, 27] | 60 |
| Switch | racing (Mario Kart 8 Deluxe) | 1,321 / 381 | 51 [48, 55] | 37 [33, 41] | 15 [13, 19] | 305 |
| Switch | competitive MOBA (Pokémon UNITE) | 174 / 50 | 51 [40, 62] | 24 [15, 33] | 15 [9, 19] | 39 |
| Switch | party | 703 / 216 | 47 [42, 51] | 29 [24, 35] | 14 [11, 15] | 171 |
| Switch | battle royale (online-only) | 148 / 47 | 45 [32, 57] | 30 [16, 42] | 13 [10, 17] | 36 |
| Switch | life sim (Animal Crossing) | 1,690 / 487 | 45 [41, 48] | 30 [27, 34] | 12 [10, 14] | 405 |
| Switch | story + competitive (mixed) | 1,345 / 353 | 43 [37, 46] | 25 [21, 29] | 11 [9, 13] | 304 |
| Switch | creation | 120 / 36 | 42 [30, 50] | 30 | 12 [7, 15] | 30 |
| Switch | *story / campaign (reference)* | 3,991 / 870 | 30 [28, 32] | 17 [15, 19] | 7 | 815 |

Reweighting every subtype to the same prior-activity mix leaves the order essentially unchanged (`E_subtype_boundary_reweighted.csv`).

How to read it:
- **Competitive titles keep the window open longest on both platforms.** Every live-service subtype sits above the story reference.
- **Most Switch subtypes are effectively one title**, shown in brackets. They describe that title, not a genre.
- **Steam observation is short** (3–12 months), so Steam curves stop around day 45. Switch curves run to day 120.
- **The "below 50% from day" ranking is secondary.** A single threshold is sensitive to weighting: counting each player once moves most thresholds to 7–13 days. The *c*<sub>14</sub> column is more robust, and it is what the figure shows.

![Return after 14 days of silence by subtype](../docs/figures/live_subtypes.png)

## 3. Titles

`F_title_return_curves_summary.csv`: titles with 150+ heavy breaks, *c*<sub>14</sub> under three estimands.

![Titles, silent 14 days: all breaks vs first break](../docs/figures/live_titles.png)

Blue marks open-ended and mixed titles; grey marks story titles. Filled markers count every break, standardized to the platform's prior-activity mix. Open markers count each player's first break; they are missing where fewer than 30 first breaks are still observed at day 44.

| Platform | Highest *c*<sub>14</sub> (each break) | Lowest |
|---|---|---|
| Steam | Helldivers 2 58%, Dead by Daylight 57%, PEAK 53%, Counter-Strike 2 53%, Marvel Rivals 53%, Balatro 50% | Schedule I 18%, Baldur's Gate 3 33%, Stardew Valley 40% |
| Switch | Splatoon 3 59%, Smash 58%, Switch Sports 54%, Mario Kart 8 Deluxe 53% | Zelda: Echoes of Wisdom 17%, Pokémon BD/SP 20%, Zelda: Breath of the Wild 27% |

**Estimands.** Counting each player equally (pure 1 / breaks per player) lowers every title, by 4 to 21 points. Players who pause and return often weigh less there.

The ranking holds well (`F_rank_agreement_first_break.csv`):

| Platform | Rank correlation with player-equal | Rank correlation with first break |
|---|---|---|
| Steam | 0.94 (12 titles) | 0.89 (only 7 of 12 titles have a first-break estimate) |
| Switch | 0.97 (18 titles) | 0.90 (15 of 18) |

Absolute values are not robust. Mario Kart 8 Deluxe falls from 53% to 43% with first breaks, and Animal Crossing from 46% to 33%.

**Curve shapes** (`F_title_curves_points.csv`, ![](../docs/figures/live_switch_curves.png)):
- Splatoon 3 and Smash have their returns concentrated early.
- Mario Kart 8 Deluxe keeps *c*<sub>d</sub> between 19% and 32% from day 40 to day 100.
- Pokémon Scarlet/Violet and Sword/Shield cross over.

> **Corrected reading.** A flat *c*<sub>d</sub> was first described as Mario Kart's "long tail". That was wrong. A constant chance of returning in each 30-day window is what any memoryless process gives (for an exponential waiting time, *c*<sub>d</sub> is the same for every *d*), so it is not evidence of a heavy tail. The tail points also rest on few players.

## 4. Titles that differ from their peers

`G_titles_vs_peers.csv`. Each title with 100+ heavy breaks is compared with the other titles of its platform and subtype. Titles alone in their subtype fall back to their broad class; for example, Switch competitive titles are compared with all open-ended titles. Both sides are standardized to the platform's prior-activity mix; 200 joint player resamples.

![Titles minus peers](../docs/figures/live_titles_vs_peers.png)

Titles whose *c*<sub>14</sub> differs from their peers with an interval excluding 0. Values are title / peers, then the difference in points:

| Title | Peers | Title / peers | Difference |
|---|---|---|---|
| Balatro (Steam) | roguelike | 50 / 28 | +23 [+12, +32] |
| Helldivers 2 (Steam) | co-op / party | 58 / 39 | +19 [+10, +27] |
| PEAK (Steam) | co-op / party | 53 / 38 | +15 [+8, +23] |
| Baldur's Gate 3 (Steam) | story | 33 / 21 | +12 [+2, +20] |
| Stardew Valley (Steam) | sim / management | 40 / 29 | +10 [+1, +20] |
| Splatoon 3, Smash (Switch) | all open-ended | 59 / 49, 58 / 48 | +10 [+2, +19], +10 [+3, +15] |
| Mario Kart 8 Deluxe (Switch) | all open-ended | 53 / 49 | +4 [+0, +8]; at 30 days +9 [+4, +14] |
| **Schedule I** (Steam) | sim / management | 18 / 32 | −14 [−21, −7] |
| **Zelda: Echoes of Wisdom** (Switch) | story | 17 / 30 | −13 [−20, −6]; at 30 days −9 [−14, −3] |
| **Animal Crossing NH** (Switch) | all open-ended | 46 / 52 | −7 [−11, −2] |

A few more appear in the CSV and the figure: Bowser's Fury, Tears of the Kingdom, the two Pokémon titles.

Pairs worth a look:
- **Helldivers 2 and PEAK vs R.E.P.O. and Elden Ring Nightreign.** All four are co-op titles; the last two do not differ from their peers.
- **Balatro.** A single-player roguelike that behaves like a live-service game.
- **Schedule I vs Stardew Valley.** A 24-point spread inside one subtype.

Hypotheses only, none tested here:
- Server-wide events (Helldivers 2).
- Playing with friends (PEAK).
- Short runs (Balatro).
- A hype cohort of newcomers (Schedule I).

Checks that would test them:
- Return dates against update and event calendars.
- Newcomers vs long-time players.
- What players played with whom.

Caveats:
- 41 titles were compared, so about two "clear" differences are expected by chance.
- Steam's 30-day column is often not estimable.
- The player-equal difference is in `diff14_player_equal`.

## How this stage was revised

| Issue | Fix |
|---|---|
| The first subtype pass used a 60-day window with few Steam breaks left at risk; its "26–31 days" boundaries were void | 30-day window; at least 30 breaks at risk |
| Bootstrap intervals dropped resamples that never crossed 50%, and the point estimate used a different reliability rule than the interval | An interval is shown only when at least 95% of resamples are evaluable and the point estimate exists |
| Dead by Daylight was labelled sandbox / survival; the Pokémon titles were labelled pure story | Reviewed label fixes (`FIX` in `analyze.py`) |
| The "player-equal" curve mixed a prior-activity weight with 1 / breaks | Pure player-equal estimand, reported beside each-break and first-break |
| The long-horizon table ran before the label fixes | Labels are now applied first (story 72.0% → 67.4%) |
| "At least 30 breaks at risk" was read as enough data | Players at risk are reported; tail points are not interpreted |
| Recovery by length of silence mixed horizons and activity measures | Moved to [`../reengagement/`](../reengagement/) |
