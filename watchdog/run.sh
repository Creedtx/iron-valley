#!/usr/bin/env bash
# The whole-game watchdog, all three weathers at once (about an hour). Reports go to watchdog/reports/<date>/.
#   bash watchdog/run.sh            all eight levels
#   bash watchdog/run.sh 5 6        only Levels 5-6 (earlier levels are skipped with their leftovers)
# Needs the test libraries once: cd tools && npm install
set -u
cd "$(dirname "$0")/.."
FROM=${1:-1}; TO=${2:-8}
OUT="${WATCHDOG_OUT:-watchdog/reports/$(date +%Y-%m-%d)}"; mkdir -p "$OUT"   # WATCHDOG_OUT=<dir> to write elsewhere
PIDS=(); SERVERS=()
for i in 0 1 2; do   # a local web server for each weather, serving game/ (only started if none is there; stopped at the end)
  port=$((8765 + i))
  if ! curl -s -o /dev/null "http://localhost:$port/"; then python3 -m http.server "$port" --directory game </dev/null >/dev/null 2>&1 & SERVERS+=($!); fi
done
sleep 1
i=0
for wx in mixed wet snow; do
  port=$((8765 + i))
  node watchdog/watchdog.mjs "http://localhost:$port/" "$OUT" "$wx" "$FROM" "$TO" </dev/null > "$OUT/$wx.log" 2>&1 &
  PIDS+=($!); i=$((i + 1))
done
echo "watchdog: three weathers running, Levels $FROM-$TO; logs in $OUT"
for p in "${PIDS[@]}"; do wait "$p"; done
for wx in mixed wet snow; do echo "== $wx"; grep -E "^L[0-9]: |WATCHDOG CLEAN|RULES BROKEN" "$OUT/$wx.log"; done
echo "reports: $OUT/watchdog_<weather>.md (read) and .json (data)"
for s in "${SERVERS[@]}"; do kill "$s" 2>/dev/null; done
