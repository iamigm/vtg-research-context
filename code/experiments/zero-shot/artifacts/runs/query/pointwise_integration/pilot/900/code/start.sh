#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
export PYTHONDONTWRITEBYTECODE=1 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 TOKENIZERS_PARALLELISM=false CUDA_VISIBLE_DEVICES=0
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
export MPLCONFIGDIR="$PWD/compute_cost/cache/mpl" TMPDIR="$PWD/compute_cost/cache/tmp" TRITON_CACHE_DIR="$PWD/compute_cost/cache/triton" CUDA_CACHE_PATH="$PWD/compute_cost/cache/cuda"
mkdir -p "$TMPDIR" "$MPLCONFIGDIR" "$TRITON_CACHE_DIR" "$CUDA_CACHE_PATH"
entry=code/run.py
if [[ -f validation/cuda_graph.json ]]; then entry=code/resume_graph.py; fi
if [[ -f metadata/batch_handoff.json || $# == 1 ]]; then entry=code/throughput.py; fi
exec /home/irteam/experiments/zero-shot/.venv/bin/python -B -u "$entry" "$@" >> logs/run.log 2>&1
