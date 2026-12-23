#!/bin/bash
set -e
cd "$(dirname "$0")/../../.."
mkdir -p /tmp/qm11-x /tmp/qm11-cache /tmp/qm11-mpl /tmp/qm11-fontcache
export XDG_CACHE_HOME=/tmp/qm11-cache MPLCONFIGDIR=/tmp/qm11-mpl PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
export XAUTHORITY=/tmp/qm11-x/Xauthority DISPLAY=127.0.0.1:317 FONTCONFIG_FILE="$PWD/kapitel-qm/11/tests/fonts.conf"
: > "$XAUTHORITY"; chmod 600 "$XAUTHORITY"
cookie=$(python -c 'import secrets;print(secrets.token_hex(16))');xauth -f "$XAUTHORITY" add "$DISPLAY" MIT-MAGIC-COOKIE-1 "$cookie"
sim05-local/tools/xvfb/usr/bin/Xvfb :317 -screen 0 1920x1080x24 -listen tcp -nolisten unix -nolisten local -auth "$XAUTHORITY" -noreset > kapitel-qm/11/tests/xvfb.log 2>&1 & pid=$!
trap 'kill "$pid" 2>/dev/null || true' EXIT
sleep 2
python -u kapitel-qm/11/tests/test_gui.py > kapitel-qm/11/tests/gui-tests.log 2>&1
