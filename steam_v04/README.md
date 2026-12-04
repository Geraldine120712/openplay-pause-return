# Steam analysis (v04)

Predicts, from Steam play records, whether a player returns to a game in the 7 days after a 7-day break, and tests whether information beyond that game's history (personal rhythm, activity in other games) adds to the prediction.

## Files

| File | Contents |
| --- | --- |
| [RESULTS.md](RESULTS.md) | Summary of results |
| [PROTOCOL_en.md](PROTOCOL_en.md) | Analysis protocol (English translation) |
| [PROTOCOL.md](PROTOCOL.md) | Analysis protocol, original (Chinese). Written before model results were seen and kept unchanged as the record |
| [FEATURES.md](FEATURES.md) | Feature definitions |
| `analyze_steam.py` | Main analysis: data checks → inferred observation periods → breaks and features → model comparison |
| `build_report.py` | Builds an internal working report (Chinese HTML, not committed). The public results are in `../docs/` |
| `source_manifest.json` | Source URLs and SHA-256 hashes of the input data |
| `outputs/` | Aggregate results |

## Main files in outputs/

| File | Contents |
| --- | --- |
| `metrics.csv` | Brier, log loss and AUC for each model (overall and by subgroup) |
| `paired_brier_bootstrap.csv` | Differences between models with player-level bootstrap 95% intervals |
| `calibration.csv` | Predicted vs observed return rate by probability band |
| `four_destinations.csv` | The four destinations in the 7 days after a break |
| `history_strata_test.csv` | Return rate by days played in the 28 days before the break (test period) |
| `split_counts.csv` / `validation_tuning.csv` | Counts per time split, and selection of regularization strength |
| `excluded_software.csv` | Excluded software (Wallpaper Engine, etc.) |
| `game_sample_counts.csv` / `selected_game_counts.csv` | Counts per title (the latter is written by `build_report.py`) |
| `run_metadata.json` / `run.log` | Counts, check results and library versions at run time |

Intermediate outputs containing player IDs or per-break timestamps (`events.csv.gz`, `features.csv.gz`, `test_predictions.csv.gz`, `inferred_coverage_intervals.csv.gz`) are not published. Running `../scripts/run_all.sh` regenerates them locally.

## Model names

| Name | Information included |
| --- | --- |
| A | That game's history (28/90-day time and active days, last 7 days, trend, etc.) and title |
| B | A + personal rhythm (distribution of gaps between active days over 90 days) |
| C | B + activity volume in other games during the break and in the previous 28 days |
| D | C + composition of activity in other games (number of titles, concentration, etc.) |
| A + volume | A + activity volume in other games (no rhythm) |
