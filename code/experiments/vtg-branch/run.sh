#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export CUDA_VISIBLE_DEVICES="${VTG_GPU:-0}"
export PYTHONDONTWRITEBYTECODE=1 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 TOKENIZERS_PARALLELISM=false
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONUNBUFFERED=1 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
T=/home/irteam/experiments/_shared/timelens
export PYTHONPATH="$T/runtime/timelens_deps:$T/vendor/TimeLens:/home/irteam/experiments/zero-shot/_lib:/home/irteam/experiments/_lib"
PY="$T/.venv_recovered/bin/python"
R=artifacts/runs/grounding/start_branch/pilot/96
finish_results() {
  "$PY" -B _lib/input_checks.py --record-missing
  "$PY" -B _lib/audit.py
  "$PY" -B _lib/report.py
  "$PY" -B _lib/publish.py
  "$PY" -B _lib/verify.py
}
case "${1:-run}" in
  finalize) finish_results; exit 0 ;;
  inputs) exec "$PY" -B _lib/input_checks.py ;;
  publish|verify|audit) exec "$PY" -B "_lib/$1.py" ;;
  prepare|run|compute|smoke)
    if [[ ! -s "$R/validation/frame_check.json" ]]; then
      mkdir -p "$R/logs"
      "$PY" -B _lib/data.py --workers 5 2>&1 | tee -a "$R/logs/frames.log"
    fi
    if [[ "${1:-run}" == prepare ]]; then exit 0; fi ;;
  test|report) ;;
  *) echo 'Usage: bash run.sh [prepare|inputs|test|smoke|compute|run|report|audit|publish|verify|finalize]' >&2; exit 2 ;;
esac
if [[ "${1:-run}" == run || "${1:-run}" == compute ]]; then
  if ! "$PY" -B -c 'import json,sys,pathlib;p=pathlib.Path(sys.argv[1]);sys.exit(not (p.is_file() and json.loads(p.read_text()).get("stage")=="complete"))' "$R/metadata/status.json"; then
    "$PY" -B _lib/pilot.py "$@" 2>&1 | tee -a "$R/logs/progress.log"
  fi
  if [[ "${1:-run}" == compute ]]; then
    "$PY" -B _lib/input_checks.py --record-missing
    "$PY" -B _lib/audit.py
    "$PY" -B _lib/report.py
  else
    finish_results 2>&1 | tee -a "$R/logs/finalize.log"
  fi
else
  exec "$PY" -B _lib/pilot.py "$@"
fi
