# Feature definitions

Every feature is available at the moment a 7-day break is confirmed. t0 = the last time a positive playtime increment was observed for the game; tc = t0 + 7 days. Whether future records bracket the observation window, the outcome label, and the split columns are not predictive features.

| Feature | Meaning |
| --- | --- |
| focal_minutes28 / focal_minutes90 | Sum of corrected recorded minutes for the game in the 28 / 90 days before t0, within the current inferred observation period. If fewer than 90 days are available, only the available history is used |
| focal_days28 / focal_days90 | Number of 24-hour bins with activity in the corresponding window. The 28-day window is complete; the 90-day window counts from the actual start of history |
| focal_hours28 | Number of UTC hours in the 28 days with a positive increment for the game. Not a session count |
| focal_recent7_days | Number of active bins for the game in the 7 days before the break |
| focal_active_trend | Active share in the last 7 days minus active share in the preceding 21 days |
| last_update_minutes | Minutes in the last positive increment at t0. Not the length of the actual last session |
| focal_seen_days | Days from the player's earliest clean record of the game to t0. Not when they actually started playing |
| monitoring_days | Days from the start of the current continuous inferred observation period to t0 |
| covered_history90_days | min(90, monitoring_days) |
| gap_median / gap_q90 | Median and 90th percentile of gaps between active UTC dates over 90 days. Requires 90-day coverage and at least 3 gaps |
| gap_cv | Same requirements. Standard deviation of day gaps ÷ mean |
| gap_share_ge7 | Same requirements. Share of gaps of 7 days or more |
| seven_day_percentile | Same requirements. Share of gaps of 7 days or less. Both this and the previous feature include exactly 7 days, so they do not sum to 1 |
| rhythm_missing | Coverage under 90 days, or fewer than 3 day gaps |
| other_minutes_pause / other_days_pause | Corrected minutes and number of active 24-hour bins for other titles in (t0, tc) |
| other_any_pause | Whether any other title had a positive increment during the break |
| other_minutes28 / other_days28 | Minutes and active bins for other titles in the 28 days before the break |
| other_titles_pause | Number of other appids played during the break |
| other_top_share | Time share of the most-played other title during the break |
| other_hhi | Sum of squared time shares of other titles during the break |
| other_first_observed_share | Time share, during the break, of other titles whose earliest clean record for the player is after t0 |

If no other game was played, the composition features are 0. Model C includes the any-activity indicator explicitly; model D adds composition. Some non-negative features (minutes, counts, gaps) are log1p-transformed (see the LOG list in the code), then imputed and standardized using the training data. Rare appid categories are those with fewer than 20 occurrences in the training sample.
