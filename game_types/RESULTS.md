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

## 2. Where prior activity sat in time: says nothing about burnout

> **Corrected December 2026.** These groups were first called "cooling / even / late burst" and read as evidence about burnout. That naming was wrong, and the burnout reading is withdrawn. See [REVISIONS.md](../REVISIONS.md).

Breaks with at least 3 prior play days, grouped by the share of those days that fell in the last 7 of the 28: low (at most 1/3), middle, or high (over 2/3). Open-ended games; odds ratios against "middle", holding title, prior days (capped at 15) and prior minutes fixed; 150 player resamples (`saturation_odds.csv`).

| Platform | Model | Low last-week share | High last-week share |
|---|---|---|---|
| Steam | unadjusted | 0.88 [0.78, 0.96] | 0.89 [0.79, 1.04] |
| Steam | adjusted for how new the player is | 0.84 [0.75, 0.92] | 1.02 [0.88, 1.19] |
| Switch | unadjusted | 0.87 [0.76, 0.96] | 0.80 [0.67, 0.95] |
| Switch | adjusted for how new the player is | 0.86 [0.76, 0.95] | 0.83 [0.72, 0.99] |
| Switch | players first seen ≥ 90 days before | 0.89 [0.77, 1.01] | 0.81 [0.67, 1.01] |

Why these groups cannot measure a trajectory:
- A player who plays 2 days every week has 2 of 8 days (25%) in the last week and lands in the "low" group, which was called "cooling".
- The "high" group is impossible for anyone with 11 or more prior active days, because the last week holds at most 7 (7/11 < 2/3). It is therefore mostly light and new players. On Steam, 77% of its open-ended breaks belong to players first seen less than 28 days earlier (`saturation_rates.csv`).

A trajectory would need the direction of play across all four weeks, which this split does not give.

## 3. Coming back vs recovering (superseded)

> **Superseded by [`reengagement/`](../reengagement/RESULTS.md).** This section counts active days after a return by the 24-hour bin in which each session *starts*, while activity before the break counts every bin a session *occupies*. It also has no fixed follow-up horizon. The re-engagement analysis fixes both. The table is kept as the record.

Frequency ratio = (days played in the 14 days after return ÷ 14) ÷ (days played in the 28 days before the break ÷ 28). Returns whose 14 days were not fully observed are left out (`recovery_by_type.csv`).

| Platform | Prior days | One-day visit, open-ended | One-day visit, story | Back to full frequency, open-ended | Back to full frequency, story |
|---|---|---|---|---|---|
| Steam | 4–7 | 32.2% | 40.0% | 51.5% | 46.7% |
| Steam | 8+ | 22.5% | 29.3% | 26.6% | 20.9% |
| Switch | 4–7 | 33.9% | 35.7% | 48.2% | 49.7% |
| Switch | 8+ | 20.3% | 25.5% | 26.1% | 22.2% |

The ratio falls with prior activity partly by construction (a player with one prior day who returns for one day is already "fully recovered"), so compare types within a row only.

**First session after return (Switch): withdrawn.** The earlier claim was that a short first session (under half the usual length) is followed by *less* disappearance: −3.6 points [−7.1, −0.1]. Two problems undo it:
- "Usual length" was measured in a window anchored to the return, not to the break.
- More importantly, a restart within the first 24 hours counted as continued play. After a short first session, 15.7% of returners play again only within those 24 hours, against 6.9% after a usual one.

Once that first day no longer counts, the sign flips: short first sessions go with *more* disappearance, +5.0 points [+1.1, +9.2]. See [`reengagement/RESULTS.md`](../reengagement/RESULTS.md#5-first-session-after-a-return-the-answer-depends-on-the-endpoint). `first_session_*.csv` here keep the original definition as the record.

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

> **Caution added December 2026.** The table splits open-ended destinations into "already played in the previous 28 days" and "not played", but it does not split story destinations the same way. Comparing "a story game" with the open-ended rows therefore mixes game type with novelty.
>
> An independent review split both types symmetrically and controlled for title, prior activity, quarter and other-game time. Its result:
> - A destination *not played in the previous 28 days* goes with less return: −3.5 points [−5.2, −1.8].
> - Story vs open-ended among recently played destinations: −1.6 points [−4.4, +1.2].
> - Type × novelty interaction: −0.1 points [−4.4, +4.2].
>
> So the earlier reading, "a story game in between pulls players away", is not supported. Recent novelty in what was played fits better. That review's code is not part of this repository.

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
- Corrections made after independent review are listed in [REVISIONS.md](../REVISIONS.md).
