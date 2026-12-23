#!/bin/bash
set -e
export MPLCONFIGDIR=/tmp/phys-mpl-qm13final PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
mkdir -p /tmp/qm13final-cache /tmp/qm13final-fontcache
export XDG_CACHE_HOME=/tmp/qm13final-cache
cat >/tmp/qm13final-fonts.conf <<'XML'
<?xml version="1.0"?>
<!DOCTYPE fontconfig SYSTEM "fonts.dtd">
<fontconfig>
<dir>/usr/share/fonts/truetype/dejavu</dir>
<dir>/usr/share/fonts/truetype/liberation2</dir>
<cachedir>/tmp/qm13final-fontcache</cachedir>
<alias><family>sans-serif</family><prefer><family>DejaVu Sans</family></prefer></alias>
</fontconfig>
XML
export FONTCONFIG_FILE=/tmp/qm13final-fonts.conf
export XAUTHORITY=/tmp/qm13final-xauth DISPLAY=127.0.0.1:243
: > "$XAUTHORITY"; chmod 600 "$XAUTHORITY"
cookie=$(python -c 'import secrets;print(secrets.token_hex(16))')
xauth -f "$XAUTHORITY" add "$DISPLAY" MIT-MAGIC-COOKIE-1 "$cookie"
sim05-local/tools/xvfb/usr/bin/Xvfb :243 -screen 0 1650x950x24 -listen tcp -nolisten unix -nolisten local -auth "$XAUTHORITY" -noreset > kapitel-qm/13/tests/xvfb.log 2>&1 & pid=$!
trap 'kill "$pid" 2>/dev/null || true' EXIT
sleep 2
python -u kapitel-qm/13/tests/test_gui.py > kapitel-qm/13/tests/gui-tests.log 2>&1
