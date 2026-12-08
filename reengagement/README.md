# Coming back vs coming back to play

The project's main line since the December 2026 revision. It separates two things a live-service team often merges:

- a lapsed player **coming back** (a reactivation), and
- a lapsed player **coming back to play**, meaning they return to the frequency they had before the break (re-engagement).

Results: [RESULTS.md](RESULTS.md). Why the main line changed: [../REVISIONS.md](../REVISIONS.md).

## Definitions

| Term | Meaning |
|---|---|
| Break | No play of a title for 7 days after its last session `t0` (from `switch_v05`) |
| Cohort | Breaks in open-ended titles with ≥ 4 active days in the 28 days before `t0` and ≥ 194 days of account coverage after `t0` |
| Active day | An occupied rolling 24-hour bin, counted from session start to end. This is the same measure `switch_v05` uses for prior activity. After a return, bins start at the first returning session |
| Came back by day *h* | First session of the title in [`t0` + 7 days, `t0` + *h*) |
| Came back to prior frequency (re-engaged) | Came back by day *h*, and active days in the 14 days from the first return ≥ active days in the 28 days before ÷ 2 |
| Short visit | Exactly one active day in the 14 days after the first return |
| Estimands | **each break** counts once; **each player equal** (a player's breaks share weight 1); **first qualifying break** per player in this observation window |
| Intervals | 95% percentile intervals over 1,000 resamples of players; conditional ratios omit resamples with a zero denominator |

For every funnel group, weights and first-break selection are fixed before checking whether a return occurred. The conditional columns keep those weights and restrict their denominator to returns before day 180. Thus `reengaged_share_of_returners = reengaged_180 / returned_180` under all three estimands. First-break ties use the smallest `event_id`, without using outcomes. Player-equal rates are averages of per-player event proportions, not percentages of unique players who ever returned.

Open-ended and story titles use the hand labels in `../game_types/analyze.py`. Pokémon Scarlet/Violet and Sword/Shield are labelled *mixed* (story plus online competitive) and are kept out of both groups.

## Files

| File | Contents |
|---|---|
| `analyze.py` | Everything below, from `switch_v05/outputs/features.csv.gz` and the raw Switch sessions (~20 s) |
| `outputs/funnel_by_horizon.csv` | Came back / came back to prior frequency by day 14, 30, 90, 180; short-visit share and mean active days among returners; for open-ended, story and seven titles; all three estimands |
| `outputs/early_vs_late_standardized.csv` | Returns after 7–13 vs 30–179 days, standardized over title × prior activity |
| `outputs/activity_after_return_by_prior.csv` | Mean active days after return by prior activity and timing of the return |
| `outputs/prior_frequency_after_gap_models.csv` | Linear models: does prior frequency predict activity after a late return as well as after an early one? Across players, and within player × title |
| `outputs/title_cases_180d.csv` | Per title (≥ 100 breaks): came back by day 180, re-engaged share of returners (raw and standardized to a common prior-activity mix), short visits, mean active days |
| `outputs/first_session_endpoint_sensitivity.csv` | Short vs usual first session after a return, with and without counting a restart within 24 hours |
| `../docs/figures/reengagement.png` | Headline figure |

## Checks

- **Independent audit.** It rebuilt the funnel, the early-vs-late contrast and the activity table with separate code. This script gives the same numbers to the third decimal (for example 85.4% / 29.4% by day 180; +20.1 points for short visits).
- **Independent review.** This script reproduces the review's first-session endpoint reversal: −3.7 vs −3.8 points including the first 24 hours, +5.0 vs +5.0 excluding them.
- **pandas versions.** Outputs are identical under pandas 2.2.3 (the pinned version) and pandas 3.0.5.

- **Fixed-cohort regression checks.** Run `python -m unittest discover -s reengagement -p "test_*.py"`. Synthetic cases cover a later successful return after a non-returning first break, unequal break counts, simultaneous first breaks and undefined conditional rates; the published funnel is checked for the same-population identity.
