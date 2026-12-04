# Steam: predicting return after a 7-day break (results)

The upstream clean table contains 2,801 players. After game cleaning, inferred observation periods, and the 28-day history and 14-day follow-up requirements, 2,545 players, 36,429 breaks and 4,596 appids remain. Compared with the earlier Xbox exploration (304 players, 21,473 breaks), that is 8.37× the players and 1.70× the cases. The two are neither the same population nor a strict platform comparison.

The final test period is Aug–Sep 2025: 15,065 breaks, 1,995 players, observed return rate 20.35%. The focal-history model A has a Brier score of 0.14739 and the full model D 0.14686, so D − A = −0.000534 with a player-level bootstrap 95% interval of [−0.001069, 0.000030]. The overall improvement from the added information is not stable. With equal weight per player the change is 0.000113, interval [−0.000558, 0.000821].

The larger sample makes the comparison more precise, but the current models show no stable, substantive gain from the added information. This does not mean time rhythm or cross-title activity has no value: only the pre-specified features and a regularized logistic regression were tested.

## Data quality and coverage assumptions

Steam's raw records are mainly changes in cumulative playtime, not a complete log of successful fetches. The main sample requires the whole 42 days (28 days before + 7-day break + 7-day outcome) to fall inside one inferred observation period. Known privacy changes or unlinking end a period. Without such negative events, though, the analysis relies on the assumption that the account stays observable; unrecorded outages, per-game hiding and offline reporting cannot be fully identified. No Steam record does not mean no play on any platform.

Data checks showed that the upstream clean table still contains software such as Wallpaper Engine and Blender, sometimes with steam_store_type = game. Based on software genres and obvious tool appids, 83 appids and 23,677 rows were additionally excluded (list in outputs/excluded_software.csv). The rule is applied equally to the focal game and to other titles, so that software running in the background does not count as "playing other games".

The first model results were seen before the software cleaning. After cleaning, the same models and validation procedure were rerun. This is a transparently recorded data-quality fix, and the post-fix test period can only be read as an exploratory re-check. 1,466 breaks are on focal games flagged as demos or tests; results excluding them are a post hoc subgroup, not a refit, and demo activity is not fully removed from histories. The end of a time-limited test can produce low return rates, so title-level interpretation needs separate checks.

## Share of cases with computable rhythm

27,776 of 36,429 breaks (76.25%) could not get a 90-day rhythm under the strict rule, which requires at least 90 days in the current inferred observation period and at least 3 completed gaps between active days. Of these, 20,863 had observation periods shorter than 90 days. Because Steam adds a continuous-coverage condition, this share is not directly comparable with "insufficient rhythm history" on Xbox.

So "B does not improve stably" is also constrained by how few cases have computable rhythm. A next stage should compare short-term rhythm representations with a sub-sample that has enough history, with models and validation rules fixed in advance. Missing cases are not treated as "just tried it", and cases are not trimmed to manufacture significance. Because the test period has been seen, all later changes are labeled exploratory.

Note: the later Switch check (`../switch_v05/`) could compute rhythm for 46% of training cases and still found no gain.

## Sample flow

| Step | Count |
| --- | --- |
| Candidate 7-day breaks | 53,431 |
| Excluded: overall follow-up not finished | 5,594 |
| Excluded: inferred observation period or previous 28 days insufficient | 11,046 |
| Excluded: focal increment removed upstream, or cumulative value went backwards | 362 |
| Final breaks | 36,429 |
| Final players | 2,545 |

## Time split

| Period | Breaks | Players | Titles | Return rate |
| --- | --- | --- | --- | --- |
| Train | 8,874 | 1,029 | 2,052 | 19.72% |
| Validation | 9,633 | 1,766 | 2,240 | 20.43% |
| Refit | 19,393 | 2,181 | 3,276 | 19.99% |
| Test | 15,065 | 1,995 | 2,837 | 20.35% |

## Test results for the main models

| Model | Brier ↓ | ROC-AUC ↑ | Log loss ↓ |
| --- | --- | --- | --- |
| Constant baseline (same probability for everyone) | 0.16211 | 0.50000 | 0.50528 |
| A: focal-game history | 0.14739 | 0.70229 | 0.46305 |
| B: + personal rhythm | 0.14715 | 0.70039 | 0.46251 |
| C: + activity volume in other games | 0.14711 | 0.70204 | 0.46211 |
| D: + activity composition | 0.14686 | 0.70380 | 0.46136 |
| A + activity volume (no rhythm) | 0.14734 | 0.70378 | 0.46267 |

Lower Brier is better; it is the error of probability forecasts, not accuracy. AUC is not a hit rate either.

## Paired differences and uncertainty

| Comparison (new − old) | Weighting | Brier change | 95% interval |
| --- | --- | --- | --- |
| B − A | per break | −0.000248 | [−0.000669, 0.000162] |
| B − A | per player | 0.000391 | [−0.000134, 0.000864] |
| C − B | per break | −0.000039 | [−0.000265, 0.000199] |
| C − B | per player | −0.000158 | [−0.000490, 0.000174] |
| D − C | per break | −0.000248 | [−0.000465, −0.000036] |
| D − C | per player | −0.000120 | [−0.000340, 0.000095] |
| D − A | per break | −0.000534 | [−0.001069, 0.000030] |
| D − A | per player | 0.000113 | [−0.000558, 0.000821] |
| (A + volume) − A | per break | −0.000050 | [−0.000265, 0.000178] |
| (A + volume) − A | per player | −0.000201 | [−0.000510, 0.000115] |
| C − (A + volume) | per break | −0.000237 | [−0.000665, 0.000187] |
| C − (A + volume) | per player | 0.000434 | [−0.000091, 0.000917] |

A negative Brier change means the new model is better.

## Four destinations, all periods

| Destination in the 7 days after the break | Breaks | Share of breaks | Share per player |
| --- | --- | --- | --- |
| No game activity observed on Steam | 5,158 | 14.16% | 32.25% |
| Other titles only | 23,931 | 65.69% | 49.30% |
| Back to the focal game only | 1,033 | 2.84% | 5.95% |
| Focal game and other titles | 6,307 | 17.31% | 12.50% |

## Test subgroups

| Subgroup | Breaks | Players | Return rate | Brier A | Brier D | D − A |
| --- | --- | --- | --- | --- | --- | --- |
| All | 15,065 | 1,995 | 20.35% | 0.147393 | 0.146859 | −0.000534 |
| Current inferred observation period ≥ 90 days | 8,580 | 1,612 | 20.50% | 0.148283 | 0.148050 | −0.000233 |
| Excluding demo/test focal games (post hoc) | 14,336 | 1,974 | 21.11% | 0.152144 | 0.151517 | −0.000627 |
| Focal game active in ≥ 4 bins of 28 days | 6,103 | 1,647 | 30.12% | 0.194855 | 0.193787 | −0.001068 |
| Later records bracket the window (selective) | 14,467 | 1,837 | 20.69% | 0.148987 | 0.148360 | −0.000627 |
| Rhythm computable | 4,811 | 1,372 | 28.29% | 0.190493 | 0.189515 | −0.000977 |
| Rhythm history insufficient | 10,254 | 1,850 | 16.63% | 0.127172 | 0.126845 | −0.000326 |
| Titles seen in training | 12,588 | 1,945 | 22.42% | 0.159308 | 0.158759 | −0.000548 |
| Players seen in training | 13,829 | 1,645 | 20.35% | 0.147704 | 0.147319 | −0.000385 |
| Survey sub-sample | 9,430 | 1,114 | 20.60% | 0.149723 | 0.148958 | −0.000765 |
| Titles not seen in training | 2,477 | 1,000 | 9.85% | 0.086844 | 0.086382 | −0.000463 |
| Players not seen in training | 1,236 | 350 | 20.39% | 0.143921 | 0.141712 | −0.002209 |

Absolute Brier scores should not be compared directly across subgroups (their return rates differ).

## Usable sample sizes for candidate titles

| Title | Eligible players | Breaks | Returns | Test players | Test breaks |
| --- | --- | --- | --- | --- | --- |
| Slay the Spire | 78 | 164 | 56 | 47 | 65 |
| Monster Train | 6 | 15 | 5 | 2 | 2 |
| Monster Train 2 | 13 | 21 | 4 | 5 | 8 |
| Balatro | 186 | 410 | 129 | 105 | 167 |
| Wildfrost | 3 | 6 | 3 | 0 | 0 |
| Cobalt Core | 3 | 5 | 2 | 0 | 0 |

## Methods and checks

- t0 is defined by observation time, not by an inferred session end. Positive increments with the same player × appid × timestamp are summed. tc = t0 + 7 days; a break requires no positive focal increment in (t0, tc), and the return label is whether there is an increment in [tc, tc + 7 days). Window boundaries were checked on synthetic data.
- All history features are available before tc. Future owned-games snapshots are not used. The count of active hours is not a session count, and minutes are the upstream-corrected values. Actual play times while offline cannot be pinned down.
- The main analysis compares only nested information blocks on the same sample. Model A has focal history and appid; B adds history rhythm, C other activity volume, D composition. "A + volume" is an extra comparison to separate the blocks' contributions.
- Training labels are those confirmed by June 1, validation covers June–July, and the final refit uses breaks whose labels were confirmed by August 1. The test period is August–September; labels that straddle a boundary do not leak into earlier training. Parameters were chosen by validation Brier only.
- Models are trained with per-break weights and evaluated with both per-break and per-player weights. The bootstrap resamples players 1,000 times and reflects only variation across test players for the fitted model; it does not include refitting or variation over time.
- For 100 breaks, the break, the return and other-title minutes were checked independently. For observation-period transitions, same-time positive/negative conflicts, records after unlinking, and re-publication boundaries were checked. Focal positive increments removed upstream within a break window, and player × title pairs whose cumulative value went backwards, were excluded.
- This is a predictive analysis; it cannot estimate the effect of interventions such as recommending another game. appid encoding and regularization do not remove all differences between titles. Subgroups are not corrected for multiple comparisons.

Source: https://github.com/digital-wellbeing/open-play/tree/7e55b04db889bfc2b2b1df5632271bd048dbe602

See [PROTOCOL_en.md](PROTOCOL_en.md) and [FEATURES.md](FEATURES.md) for definitions.
