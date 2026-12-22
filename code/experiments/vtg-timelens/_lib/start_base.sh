#!/bin/bash
set -euo pipefail
source /home/irteam/experiments/vtg-timelens/env.sh
exec 9>artifacts/common/charades_timelens/gpu.lock
flock -n 9 || exit 21
"$PY" -B _lib/start_base.py "$@"
