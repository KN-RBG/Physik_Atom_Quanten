"""Start the actual user entrypoint under X11; verify the mapped window."""
from pathlib import Path
import subprocess,sys,time
from PIL import ImageGrab
here=Path(__file__).parent
child=subprocess.Popen([sys.executable,str(here.parent/'unbestimmtheitsrelation.py')])
try:
    for _ in range(50):
        assert child.poll() is None, 'Application exited before showing window.'
        result=subprocess.run(['xwininfo','-root','-tree'],check=True,text=True,capture_output=True).stdout
        if '09 – Orts-Impuls-Unbestimmtheit' in result and '1366x768' in result:
            time.sleep(.8)
            ImageGrab.grab(bbox=(0,0,1366,768)).save(here/'QM09_Direktstart_1366x768.png')
            print('OK direkter Programmstart über unbestimmtheitsrelation.py, Titel und 1366×768 Fenster',flush=True)
            break
        time.sleep(.25)
    else:raise AssertionError('Visible application window not found.')
finally:
    child.terminate();child.wait(timeout=10)
