#!/bin/bash
# U4 rule-enforcement runner: runs each case once through check-harness.py,
# with a clock, recording start/end (EST), wall seconds, exit code, and the
# decisions.log lines added. Appends to decisions.log (does NOT reset it).
# Usage: bash run-u4.sh  (run from the run folder)
set -u
cd "$(dirname "$0")/.."
LOG="u4-run-log.txt"
: > "$LOG"
echo "decisions.log lines before U4: $(wc -l < decisions.log)" | tee -a "$LOG"
for case in p5-01 p5-02 p6-01 p6-02 p7-01 p7-02 p8-01 p8-02; do
  before=$(wc -l < decisions.log)
  start_epoch=$(date +%s)
  start_est=$(TZ=America/New_York date -Is)
  out=$(python3 check-harness.py "tests/${case}-manifest.json" "tests/${case}.json" 2>&1)
  code=$?
  end_epoch=$(date +%s)
  end_est=$(TZ=America/New_York date -Is)
  after=$(wc -l < decisions.log)
  wall=$((end_epoch - start_epoch))
  {
    echo "=== $case ==="
    echo "start: $start_est"
    echo "end: $end_est"
    echo "wall_s: $wall"
    echo "exit: $code"
    echo "log_lines_before: $before log_lines_after: $after added: $((after - before))"
    echo "$out"
    echo ""
  } | tee -a "$LOG"
done
echo "decisions.log lines after U4: $(wc -l < decisions.log)" | tee -a "$LOG"
