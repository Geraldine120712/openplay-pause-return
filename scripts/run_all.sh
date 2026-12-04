#!/usr/bin/env bash
# Rerun everything: data download → Steam (v04) → Switch (v05) → game-type follow-up → live-service silence → re-engagement → figures.
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1

# pandas 3.x changed the internal datetime unit from ns to µs, which breaks the day arithmetic in the analysis code.
python - <<'PY'
import sys, pandas
if int(pandas.__version__.split(".")[0]) >= 3:
    sys.exit(f"pandas {pandas.__version__} is not supported. Run pip install -r steam_v04/requirements.txt to get pandas 2.2.3.")
PY

python scripts/download_data.py

( cd steam_v04 && python analyze_steam.py --source data && python build_report.py )

# The cross-platform check in v05 takes the Steam case table produced by v04 as input
cp steam_v04/outputs/features.csv.gz switch_v05/data/steam_v04_features.csv.gz
( cd switch_v05 && python analyze.py && python build_report.py )

python game_types/analyze.py
python live_service/analyze.py
python reengagement/analyze.py
python scripts/make_overview_figure.py
echo "Done: updated each outputs/ folder and docs/figures/."
