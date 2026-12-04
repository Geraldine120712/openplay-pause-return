# Where "recent play predicts return" breaks (results)

Exploratory follow-up. All periods are used; the prediction section reuses the main study's time split. Game types: see [README.md](README.md). Intervals resample players (repeated breaks by one player are not independent). Tables are in `outputs/`.

## 1. The rule is much weaker in story/campaign games

![Return rate by prior activity and game type](../docs/figures/return_by_type.png)

Share of 7-day breaks followed by a return to the same game within 7 days, by days played in the 28 days before the break (`return_by_activity_and_type.csv`).

| Days played before | Steam open-ended | Steam story | Switch open-ended | Switch story |
|---|---|---|---|---|
| 1 | 11.7% | 10.3% | 11.6% | 10.3% |
| 4–7 | 26.6% | 18.6% | 30.6% | 26.1% |
| 12–17 | 40.4% | 25.2% | 44.6% | 29.5% |

Within the same title (logistic regression of return on log prior days with one fixed effect per title, titles with at least 30 breaks, 200 player resamples; `slope_by_type_within_title.csv`):

| Platform | Breaks | Titles | Odds per doubling of prior days, story | Open-ended | Difference in log-odds slope |
|---|---|---|---|---|---|
| Steam | 20,352 | 205 | ×1.24 | ×1.45 | +0.22 [0.11, 0.30] |
| Switch | 29,857 | 69 | ×1.40 | ×1.57 | +0.17 [0.10, 0.23] |

The gap does not come from which titles fall into each group.

## 2. Burnout before a break: not established

Breaks with at least 3 prior play days, by the share of those days that fell in the last 7: early-heavy (cooling, at most 1/3), even, or late burst (over 2/3). Open-ended games; odds ratios against "even", holding title, exact prior days and prior minutes fixed; 150 player resamples (`saturation_odds.csv`).

| Platform | Model | Cooling | Late burst |
|---|---|---|---|
| Steam | unadjusted | 0.88 [0.78, 0.96] | 0.89 [0.79, 1.04] |
| Steam | adjusted for how new the player is | 0.84 [0.75, 0.92] | 1.02 [0.88, 1.19] |
| Switch | unadjusted | 0.87 [0.76, 0.96] | 0.80 [0.67, 0.95] |
| Switch | adjusted for how new the player is | 0.86 [0.76, 0.95] | 0.83 [0.72, 0.99] |
| Switch | players first seen ≥ 90 days before | 0.89 [0.77, 1.01] | 0.81 [0.67, 1.01] |

On Steam, 77% of late-burst breaks in open-ended games belong to players first seen less than 28 days before the break (`saturation_rates.csv`): newcomers trying a game. Once that is accounted for, the late-burst effect disappears on Steam. On Switch a weaker effect remains among long-time players, but its interval reaches 1. A cooling pattern goes with less return on both platforms.

## 3. Coming back vs recovering

Frequency ratio = (days played in the 14 days after return ÷ 14) ÷ (days played in the 28 days before the break ÷ 28). Returns whose 14 days were not fully observed are left out (`recovery_by_type.csv`).

| Platform | Prior days | One-day visit, open-ended | One-day visit, story | Back to full frequency, open-ended | Back to full frequency, story |
|---|---|---|---|---|---|
| Steam | 4–7 | 32.2% | 40.0% | 51.5% | 46.7% |
| Steam | 8+ | 22.5% | 29.3% | 26.6% | 20.9% |
| Switch | 4–7 | 33.9% | 35.7% | 48.2% | 49.7% |
| Switch | 8+ | 20.3% | 25.5% | 26.1% | 22.2% |

The ratio falls with prior activity partly by construction (a player with one prior day who returns for one day is already "fully recovered"), so compare types within a row only.

**First session after return (Switch).** When the first session after a return is under half the player's usual session length, the share who do not play again in the following 14 days is 3.6 points lower than after a usual-length session in open-ended games (95% interval −7.1 to −0.1; 3,735 returns, averaged over prior-activity strata, 500 player resamples), and 2.5 points lower in story games (−6.7 to +1.9). Follow-up starts when that first session ends (`first_session_summary.csv`).

## 4. Steam: what was played during a break of an open-ended game

Each break is assigned by what took most of the other-game time during the break (`steam_break_destinations.csv`).

| Mostly played during the break | Breaks | Returned within 7 days | Standardized* |
|---|---|---|---|
| no other play observed | 4,033 | 27.2% | |
| an open-ended game already played in the previous 28 days | 13,902 | 22.6% | 22.6% |
| unclassified titles | 588 | 22.1% | 21.1% |
| a story game | 3,313 | 19.3% | 19.4% |
| an open-ended game not played in the previous 28 days | 5,722 | 19.1% | 19.1% |

*Standardized to the same mix of prior activity and time spent on other games. Switch is left out because its records cover Nintendo titles only.

## 5. The prediction result does not depend on story games

Relative Brier gain from adding personal rhythm and other-game activity to the game's own history (`prediction_by_type.csv`):

| Platform | Models trained on | Evaluated on | Gain | 95% interval |
|---|---|---|---|---|
| Steam | all titles | all | +0.36% | 0.00% to +0.72% |
| Steam | open-ended only | open-ended | +0.59% | +0.21% to +1.00% |
| Steam | all except story | all except story | +0.50% | +0.12% to +0.88% |
| Switch | all titles | all | +0.20% | −0.18% to +0.54% |
| Switch | open-ended only | open-ended | +0.38% | −0.03% to +0.80% |

On replayable Steam games the gain is now reliably above zero, but still at most 1%. (The "all titles" intervals here use a different bootstrap seed from the main study, so they differ in the second decimal.)

## Limits

- Game types are rules on store tags and hand labels, not an official taxonomy.
- Exploratory: several cuts were tried and none was pre-registered.
- Associations, not effects.
