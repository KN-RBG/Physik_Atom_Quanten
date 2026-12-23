#!/bin/bash
set -e
export MPLCONFIGDIR=/tmp/phys-mpl-qm01directfinal2 PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
mkdir -p /tmp/qm01directfinal2-cache /tmp/qm01directfinal2-fontcache
export XDG_CACHE_HOME=/tmp/qm01directfinal2-cache
cat >/tmp/qm01directfinal2-fonts.conf <<'XML'
<?xml version="1.0"?>
<!DOCTYPE fontconfig SYSTEM "fonts.dtd">
<fontconfig>
<dir>/usr/share/fonts/truetype/dejavu</dir>
<dir>/usr/share/fonts/truetype/liberation2</dir>
<cachedir>/tmp/qm01directfinal2-fontcache</cachedir>
<alias><family>sans-serif</family><prefer><family>DejaVu Sans</family></prefer></alias>
</fontconfig>
XML
export FONTCONFIG_FILE=/tmp/qm01directfinal2-fonts.conf
export XAUTHORITY=/tmp/qm01directfinal2-xauth DISPLAY=127.0.0.1:236
: > "$XAUTHORITY"; chmod 600 "$XAUTHORITY"
cookie=$(python -c 'import secrets;print(secrets.token_hex(16))')
xauth -f "$XAUTHORITY" add "$DISPLAY" MIT-MAGIC-COOKIE-1 "$cookie"
sim05-local/tools/xvfb/usr/bin/Xvfb :236 -screen 0 1650x950x24 -listen tcp -nolisten unix -nolisten local -auth "$XAUTHORITY" -noreset > kapitel-qm/01/tests/direct-xvfb.log 2>&1 & pid=$!
trap 'kill "$pid" 2>/dev/null || true' EXIT
sleep 2
python -u kapitel-qm/01/schwarzkoerperstrahlung.py > kapitel-qm/01/tests/direct-app.log 2>&1 & app=$!
trap 'kill "$app" "$pid" 2>/dev/null || true' EXIT
for i in $(seq 1 30); do
  kill -0 "$app" 2>/dev/null || { cat kapitel-qm/01/tests/direct-app.log; exit 1; }
  if xwininfo -root -tree | grep -q 'Hohlraumstrahlung und Planck'; then
    sleep 2
    python -c 'from PIL import ImageGrab;ImageGrab.grab(bbox=(0,0,1280,800)).save("kapitel-qm/01/tests/QM01_Direktstart.png")'
    echo "PASS: Python-Einstiegspunkt gestartet, reales Tk-Fenster vorhanden, Screenshot erfasst." > kapitel-qm/01/tests/direct-start.log
    test ! -s kapitel-qm/01/tests/direct-app.log
    exit 0
  fi
  sleep 1
done
exit 1
