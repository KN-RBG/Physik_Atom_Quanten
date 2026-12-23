#!/bin/bash
set -e
cd "$(dirname "$0")/../../.."
mkdir -p /tmp/qm12-x /tmp/qm12-cache /tmp/qm12-mpl /tmp/qm12-fontcache
export XDG_CACHE_HOME=/tmp/qm12-cache MPLCONFIGDIR=/tmp/qm12-mpl PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
cat >/tmp/qm12-fonts.conf <<'XML'
<?xml version="1.0"?>
<!DOCTYPE fontconfig SYSTEM "fonts.dtd">
<fontconfig>
<dir>/usr/share/fonts/truetype/dejavu</dir>
<dir>/usr/share/fonts/truetype/liberation2</dir>
<cachedir>/tmp/qm12-fontcache</cachedir>
<alias><family>Arial</family><prefer><family>Liberation Sans</family><family>DejaVu Sans</family></prefer></alias>
<alias><family>sans-serif</family><prefer><family>DejaVu Sans</family></prefer></alias>
</fontconfig>
XML
export FONTCONFIG_FILE=/tmp/qm12-fonts.conf
export XAUTHORITY=/tmp/qm12-x/Xauthority
export QM12_DISPLAY=${QM12_DISPLAY:-190}
export DISPLAY=127.0.0.1:$QM12_DISPLAY
: > "$XAUTHORITY"; chmod 600 "$XAUTHORITY"
cookie=$(python -c 'import secrets;print(secrets.token_hex(16))')
xauth -f "$XAUTHORITY" add "$DISPLAY" MIT-MAGIC-COOKIE-1 "$cookie"
sim05-local/tools/xvfb/usr/bin/Xvfb :$QM12_DISPLAY -screen 0 1920x1080x24 -listen tcp -nolisten unix -nolisten local -auth "$XAUTHORITY" -noreset > kapitel-qm/12/tests/xvfb.log 2>&1 & pid=$!
trap 'kill "$pid" 2>/dev/null || true' EXIT
sleep 2
set +e
timeout 5s python -u kapitel-qm/12/franck_hertz.py > kapitel-qm/12/tests/direct-start.log 2>&1
rc=$?
set -e
if [ "$rc" != "124" ]; then echo "FAIL direct start: $rc" >> kapitel-qm/12/tests/direct-start.log; exit 1; fi
echo "PASS direct start remained open for 5 s" >> kapitel-qm/12/tests/direct-start.log
python -u kapitel-qm/12/tests/test_gui.py > kapitel-qm/12/tests/gui-tests.log 2>&1
