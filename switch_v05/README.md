# Switch replication and cross-platform check (v05)

Two things are done here.

1. **Cross-platform check**: when a player had no Steam activity at all for a week, was the same person playing on Switch?
2. **Switch replication**: the Steam design is repeated on Switch, which has actual session records, to see whether the conclusion holds. A new day-of-week × time-of-day regularity feature (R) is also added.

## Files

| File | Contents |
| --- | --- |
| [RESULTS.md](RESULTS.md) | Summary of results |
| [PROTOCOL_en.md](PROTOCOL_en.md) | Analysis protocol (English translation) |
| [PROTOCOL.md](PROTOCOL.md) | Analysis protocol, original (Chinese). Written before models were fitted; `analyze.py` checks this file's SHA-256 before running. Do not edit it |
| `analyze.py` | Main analysis |
| `build_report.py` | Builds an internal working report (Chinese HTML, not committed). The public results are in `../docs/` |
| `reference/steam_v04.py` | Identical copy of `../steam_v04/analyze_steam.py`, from which `analyze.py` imports shared functions |
| `reference/PROTOCOL_initial.md`, `reference/analyze_initial_strict.py` | Protocol (Chinese) and code from before the quality-check amendment. The protocol is identical to `PROTOCOL.md` except that it lacks the final amendment section (see below) |
| `source_manifest.json` | Input SHA-256 hashes, the protocol hash, and the amendment record |
| `FINAL_CHECKS.json` | Post-run checks |
| `outputs/` | Main results after the amendment |
| `outputs_strict_any_positive/` | Results under the stricter pre-amendment rule (kept as a sensitivity analysis) |

## About the quality-check amendment

The first version treated any raw session missing from the upstream clean table, regardless of length, as "lost activity", and excluded breaks with such activity in the break or outcome window. That excluded 11,284 breaks. After confirming that upstream processing counts sessions of 1 minute or more as activity, the quality check was amended to use the same criterion. After the amendment, 86 breaks were excluded.

In the pre-amendment results (`outputs_strict_any_positive/`), the return rate drops to about 11% because short launches are more common among returning players, but the conclusion — other information adds less than 1% — is the same. The amendment was made after seeing the first results, so the final results are treated as exploratory.

## Main files in outputs/

| File | Contents |
| --- | --- |
| `crossplatform_summary.csv` | For each of the four Steam destinations, the share with Switch play in the same 7 days (several denominators, per-break and per-player weights, 95% intervals) |
| `metrics.csv` | Brier, log loss and AUC for each model |
| `paired_brier_bootstrap.csv` | Differences between models with player-level bootstrap 95% intervals |
| `relative_gain_threshold.csv` | Relative improvement compared with the 1% reference |
| `quarterly_deltas.csv` | Differences by quarter |
| `calibration.csv` | Predicted vs observed return rate by probability band |
| `split_counts.csv` / `validation_tuning.csv` | Counts per time split, and selection of regularization strength |
| `run_metadata.json` / `pre_fit_checks.json` / `run.log` | Counts and check results at run time |

Intermediate outputs with player IDs or per-break timestamps (break tables, features, test predictions, per-break cross-platform records, persistence-after-return records, account coverage periods, etc.) are not published.

Denominators (cohort) in `crossplatform_summary.csv`:

| cohort | Meaning |
| --- | --- |
| `provider_coverage` | Main denominator. The outcome window is judged observable from the Nintendo account's coverage period |
| `ever_clean_no_future_activity_requirement` | All players with any clean record; no future activity required |
| `future_activity_bracket` | Only players with Switch records before and after the outcome window. Selects people who keep playing, so the share is inflated (37.5%) |
| `provider_coverage_prior_switch_activity` | Main denominator, restricted to players who had already played on Switch before confirmation |
| `provider_coverage_intake_before_confirmation` | Main denominator, restricted to players whose study intake was before the confirmation time |
| `provider_nonoverlapping_all_windows` / `provider_nonoverlapping_quiet_windows` | Windows thinned so that the same person's windows do not overlap (all / only windows silent on Steam). For silent windows: 131 of 860 (15.2%) |

## Model names

| Name | Information included |
| --- | --- |
| A | That game's history and title |
| AB | A + personal rhythm |
| AC | A + activity volume in other games |
| ACD | AC + composition of activity in other games |
| ABCD | Everything above |
| ACDT | ACD + total 28-day activity across all games (T) |
| ACDTR | ACDT + day-of-week × time-of-day regularity (R) |
