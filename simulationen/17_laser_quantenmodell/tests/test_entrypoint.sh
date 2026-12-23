#!/bin/bash
set -e
cd "$(dirname "$0")/../../.."
mkdir -p /tmp/qm17-entry-x /tmp/qm17-cache /tmp/qm17-mpl /tmp/qm17-fontcache
export XDG_CACHE_HOME=/tmp/qm17-cache MPLCONFIGDIR=/tmp/qm17-mpl PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
export XAUTHORITY=/tmp/qm17-entry-x/Xauthority DISPLAY=127.0.0.1:322 FONTCONFIG_FILE="$PWD/kapitel-qm/17/tests/fonts.conf"
: > "$XAUTHORITY"; chmod 600 "$XAUTHORITY";cookie=$(python -c 'import secrets;print(secrets.token_hex(16))');xauth -f "$XAUTHORITY" add "$DISPLAY" MIT-MAGIC-COOKIE-1 "$cookie"
sim05-local/tools/xvfb/usr/bin/Xvfb :322 -screen 0 1366x768x24 -listen tcp -nolisten unix -nolisten local -auth "$XAUTHORITY" -noreset > /tmp/qm17-entry-x/xvfb.log 2>&1 & xp=$!
trap 'kill "$app" "$xp" 2>/dev/null || true' EXIT
sleep 2
python kapitel-qm/17/laser_quantenmodell.py >/tmp/qm17-entry-x/app.log 2>&1 & app=$!
for i in {1..15};do
 if xwininfo -root -tree 2>/dev/null | grep -q 'Laser als Quantensystem'; then
   xwininfo -root -tree | grep 'Laser als Quantensystem'; kill -0 "$app"; echo 'PASS: standalone .py entry point opens its actual Tk window.'; exit 0
 fi
 sleep 1
done
cat /tmp/qm17-entry-x/app.log
exit 1
