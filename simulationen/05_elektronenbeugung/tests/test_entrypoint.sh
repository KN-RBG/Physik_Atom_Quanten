#!/bin/bash
set -e
cd "$(dirname "$0")/../../.."
mkdir -p /tmp/qm05-entry-x /tmp/qm05-cache /tmp/qm05-mpl /tmp/qm05-fontcache
export XDG_CACHE_HOME=/tmp/qm05-cache MPLCONFIGDIR=/tmp/qm05-mpl PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
export XAUTHORITY=/tmp/qm05-entry-x/Xauthority DISPLAY=127.0.0.1:314 FONTCONFIG_FILE="$PWD/kapitel-qm/05/tests/fonts.conf"
: > "$XAUTHORITY"; chmod 600 "$XAUTHORITY";cookie=$(python -c 'import secrets;print(secrets.token_hex(16))');xauth -f "$XAUTHORITY" add "$DISPLAY" MIT-MAGIC-COOKIE-1 "$cookie"
sim05-local/tools/xvfb/usr/bin/Xvfb :314 -screen 0 1366x768x24 -listen tcp -nolisten unix -nolisten local -auth "$XAUTHORITY" -noreset > /tmp/qm05-entry-x/xvfb.log 2>&1 & xp=$!
trap 'kill "$app" "$xp" 2>/dev/null || true' EXIT
sleep 2
python kapitel-qm/05/elektronenbeugung.py >/tmp/qm05-entry-x/app.log 2>&1 & app=$!
for i in {1..15};do
 if xwininfo -root -tree 2>/dev/null | grep -q 'Elektronenbeugung'; then
   xwininfo -root -tree | grep 'Elektronenbeugung'; kill -0 "$app"; echo 'PASS: standalone .py entry point opens its actual Tk window.'; exit 0
 fi
 sleep 1
done
cat /tmp/qm05-entry-x/app.log
exit 1
