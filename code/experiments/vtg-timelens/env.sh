#!/bin/bash
cd "$(dirname "${BASH_SOURCE[0]}")"
T=/home/irteam/experiments/_shared/timelens
export PYTHONPATH="$PWD/_lib:$T/runtime/timelens_deps:$T/vendor/TimeLens:/home/irteam/experiments/zero-shot/_lib:/home/irteam/experiments/_lib:/home/irteam/experiments/vtg-baselines/_lib"
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 TOKENIZERS_PARALLELISM=false CUDA_VISIBLE_DEVICES=0
export PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
export PY="$T/.venv_recovered/bin/python"
