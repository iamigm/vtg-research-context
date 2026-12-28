#!/bin/bash
set -euo pipefail
source "$(dirname "$0")/env.sh"
R=artifacts/runs/charades-timelens/zero-shot-gt-sft/pilot/256
mkdir -p "$R/logs"
exec 9>"$R/logs/gpu.lock"
flock -n 9 || { echo "Another run is active"; exit 1; }
function run_checked_stage() {
  local stage="$1" attempt
  shift
  for attempt in 1 2 3; do
    echo "$(date -Is) | $stage | attempt $attempt | $*"
    if "$PY" -B "_lib/$stage.py" "$@"; then return 0; fi
    if [[ "$attempt" != 3 ]]; then sleep $((10*attempt)); fi
  done
  echo "$(date -Is) | failed | $stage" >&2
  return 1
}
mode="${1:-all}"
echo "$(date -Is) | start | $mode"
trap 'echo "$(date -Is) | stopped | $mode | line $LINENO" >&2' ERR
case "$mode" in
  smoke) run_checked_stage first --smoke-only ;;
  all|val)
    if [[ ! -s "$R/metadata/evaluation_lock.json" ]]; then
      if [[ ! -s "$R/validation/checkpoints.json" ]]; then
        run_checked_stage first
      fi
      run_checked_stage develop
    fi
    if [[ "$mode" == all ]]; then
      run_checked_stage final
      run_checked_stage deliver
    fi ;;
  test) run_checked_stage final; run_checked_stage deliver ;;
  report) run_checked_stage deliver ;;
  *) exit 2 ;;
esac
echo "$(date -Is) | complete | $mode"
