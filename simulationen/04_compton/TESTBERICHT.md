# Testbericht QM04 – Python
- 9.231/9.231 unabhängige kinematische Fälle (51 Wellenlängen, 181 Winkel): Wellenlängen- und Energieformel, beide Impulskomponenten, positive kinetische Energie; 2/2 Grenzfälle (Vorwärts-/Rückstreuung).
- 14/14 tatsächliche Tk-GUI-Prüfgruppen: drei PC-Größen 1000×660, 1336×738, 1600×900, Einstellregler, Dezimalkomma, Anfang, Start/Pause, Reset, keine Callback-Fehler. Direktstart als .py 6 s geprüft. Vier Screenshots visuell geprüft; anfängliches Abschneiden bei kleiner Größe und kategoriale Achse korrigiert, erneuter Test bestanden.
- Physikalische Grenzen: ideale relativistische Zwei-Körper-Kinematik; kein Streuquerschnitt, kein gebundenes Elektron. Windows nicht verfügbar; persönliche Prüfung steht aus.
- Reproduzierbar: `python tests/test_reference.py`, `bash tests/run_gui_tests.sh`; Logs und PNG unter tests/.
