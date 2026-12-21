#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
T="/home/irteam/experiments/_shared/timelens"
export PYTHONPATH="$T/runtime/timelens_deps:$T/vendor/TimeLens:/home/irteam/experiments/zero-shot/_lib:/home/irteam/experiments/_lib"
export CUDA_VISIBLE_DEVICES="${VTG_GPU:-0}" HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 TOKENIZERS_PARALLELISM=false
export PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
PY="$T/.venv_recovered/bin/python"
R=artifacts/runs/grounding/gt_sft/pilot/96
mkdir -p "$R"/{logs,training,metadata,validation,adapters,evaluation}
exec 9>"$R/metadata/run.lock"
flock -n 9 || { echo 'The baseline is running'; exit 2; }
if [[ "${1:-run}" == run && ! -f "$R/validation/comparison.json" ]]; then
  "$PY" -B _lib/train_gt.py
fi
"$PY" -B _lib/finish.py 9>&-
