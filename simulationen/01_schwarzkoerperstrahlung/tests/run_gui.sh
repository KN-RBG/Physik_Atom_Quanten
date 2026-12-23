#!/bin/bash
set -e
export MPLCONFIGDIR=/tmp/phys-mpl-qm01final2 PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
mkdir -p /tmp/qm01final2-cache /tmp/qm01final2-fontcache
export XDG_CACHE_HOME=/tmp/qm01final2-cache
cat >/tmp/qm01final2-fonts.conf <<'XML'
<?xml version="1.0"?>
<!DOCTYPE fontconfig SYSTEM "fonts.dtd">
<fontconfig>
<dir>/usr/share/fonts/truetype/dejavu</dir>
<dir>/usr/share/fonts/truetype/liberation2</dir>
<cachedir>/tmp/qm01final2-fontcache</cachedir>
<alias><family>sans-serif</family><prefer><family>DejaVu Sans</family></prefer></alias>
</fontconfig>
XML
export FONTCONFIG_FILE=/tmp/qm01final2-fonts.conf
export XAUTHORITY=/tmp/qm01final2-xauth DISPLAY=127.0.0.1:235
: > "$XAUTHORITY"; chmod 600 "$XAUTHORITY"
cookie=$(python -c 'import secrets;print(secrets.token_hex(16))')
xauth -f "$XAUTHORITY" add "$DISPLAY" MIT-MAGIC-COOKIE-1 "$cookie"
sim05-local/tools/xvfb/usr/bin/Xvfb :235 -screen 0 1650x950x24 -listen tcp -nolisten unix -nolisten local -auth "$XAUTHORITY" -noreset > kapitel-qm/01/tests/xvfb.log 2>&1 & pid=$!
trap 'kill "$pid" 2>/dev/null || true' EXIT
sleep 2
python -u kapitel-qm/01/tests/test_gui.py > kapitel-qm/01/tests/gui-tests.log 2>&1
