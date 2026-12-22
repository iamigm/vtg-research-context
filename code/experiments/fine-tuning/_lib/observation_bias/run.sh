#!/bin/bash
set -eo pipefail
source env.sh
trap 'echo "$(date -Is) failure at line $LINENO"' ERR
echo "$(date -Is) start $*"
if [ "${1:-all}" != "--report-only" ];then
 "$PY" -B -m observation_bias.common
 "$PY" -B -m observation_bias.generate
fi
export CUDA_VISIBLE_DEVICES=""
"$PY" -B -m observation_bias.report
echo "$(date -Is) complete"
