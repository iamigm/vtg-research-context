#!/bin/bash
set -euo pipefail
source "$(dirname "$0")/env.sh"
D=artifacts/common/charades_timelens
mkdir -p "$D"
exec 9>"$D/gpu.lock"
flock 9
function run_checked_stage() {
  local id="$1" attempt
  shift
  for attempt in 1 2 3; do
    echo "$(date -Is) | $id | attempt $attempt | $*"
    if "$PY" -B _lib/experiment.py "$@"; then return 0; fi
    sleep $((10*attempt))
  done
  echo "Failed stage $id" >&2
  return 1
}
function execute_campaign() {
  local reports_failed=() name
  case "${1:-all}" in
    all)
      run_checked_stage base base || return 1
      run_checked_stage sft sft || return 1
      run_checked_stage sft_report report gt_sft || reports_failed+=(gt_sft)
      run_checked_stage observations observe || return 1
      run_checked_stage observation_report report confidence_observation || reports_failed+=(confidence_observation)
      run_checked_stage policy policy || return 1
      run_checked_stage policy_report report observation_policy || reports_failed+=(observation_policy)
      run_checked_stage entropy entropy || return 1
      run_checked_stage final_report report confidence_error || reports_failed+=(confidence_error)
      for name in "${reports_failed[@]}"; do run_checked_stage retry_report report "$name" || return 1; done ;;
    sft) run_checked_stage sft sft && run_checked_stage sft_report report gt_sft || return 1 ;;
    observe) shift; run_checked_stage observations observe "$@" || return 1
      if [[ "$*" != *96* ]]; then run_checked_stage observation_report report confidence_observation || return 1; fi ;;
    policy) run_checked_stage policy policy && run_checked_stage policy_report report observation_policy || return 1 ;;
    entropy) run_checked_stage entropy entropy && run_checked_stage final_report report confidence_error || return 1 ;;
    report|base) run_checked_stage "$1" "$@" || return 1 ;;
    *) return 2 ;;
  esac
}
echo "$(date -Is) | start | $*"
if execute_campaign "$@"; then echo "$(date -Is) | complete | $*"; else echo "$(date -Is) | stopped | $*" >&2; exit 1; fi
