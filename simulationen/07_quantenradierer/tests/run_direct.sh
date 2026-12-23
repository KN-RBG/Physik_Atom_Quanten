#!/bin/bash
set -e
export MPLCONFIGDIR=/tmp/phys-mpl-qm07directfinal PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
mkdir -p /tmp/qm07directfinal-cache /tmp/qm07directfinal-fontcache
export XDG_CACHE_HOME=/tmp/qm07directfinal-cache
cat >/tmp/qm07directfinal-fonts.conf <<'XML'
<?xml version="1.0"?>
<!DOCTYPE fontconfig SYSTEM "fonts.dtd">
<fontconfig>
<dir>/usr/share/fonts/truetype/dejavu</dir>
<dir>/usr/share/fonts/truetype/liberation2</dir>
<cachedir>/tmp/qm07directfinal-fontcache</cachedir>
<alias><family>sans-serif</family><prefer><family>DejaVu Sans</family></prefer></alias>
</fontconfig>
XML
export FONTCONFIG_FILE=/tmp/qm07directfinal-fonts.conf
export XAUTHORITY=/tmp/qm07directfinal-xauth DISPLAY=127.0.0.1:240
: > "$XAUTHORITY"; chmod 600 "$XAUTHORITY"
cookie=$(python -c 'import secrets;print(secrets.token_hex(16))')
xauth -f "$XAUTHORITY" add "$DISPLAY" MIT-MAGIC-COOKIE-1 "$cookie"
sim05-local/tools/xvfb/usr/bin/Xvfb :240 -screen 0 1650x950x24 -listen tcp -nolisten unix -nolisten local -auth "$XAUTHORITY" -noreset > kapitel-qm/07/tests/direct-xvfb.log 2>&1 & pid=$!
trap 'kill "$pid" 2>/dev/null || true' EXIT
sleep 2
python -u kapitel-qm/07/quantenradierer.py > kapitel-qm/07/tests/direct-app.log 2>&1 & app=$!
trap 'kill "$app" "$pid" 2>/dev/null || true' EXIT
for i in $(seq 1 30); do
  kill -0 "$app" 2>/dev/null || { cat kapitel-qm/07/tests/direct-app.log; exit 1; }
  if xwininfo -root -tree | grep -q 'Welcher-Weg-Information und Quantenradierer'; then
    sleep 2
    python -c 'from PIL import ImageGrab;ImageGrab.grab(bbox=(0,0,1280,800)).save("kapitel-qm/07/tests/QM07_Direktstart.png")'
    echo "PASS: Python-Einstiegspunkt gestartet, reales Tk-Fenster vorhanden, Screenshot erfasst." > kapitel-qm/07/tests/direct-start.log
    test ! -s kapitel-qm/07/tests/direct-app.log
    exit 0
  fi
  sleep 1
done
exit 1
