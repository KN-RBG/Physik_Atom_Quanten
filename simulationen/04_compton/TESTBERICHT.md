# Testbericht QM04 – Python
- 9.231/9.231 unabhängige kinematische Fälle (51 Wellenlängen, 181 Winkel): Wellenlängen- und Energieformel, beide Impulskomponenten, positive kinetische Energie; 2/2 Grenzfälle (Vorwärts-/Rückstreuung).
- 30/30 tatsächliche Tk-GUI-Prüfgruppen: drei PC-Größen 1000×660, 1336×738, 1600×900, Einstellregler, Dezimalkomma, Anfang, Start/Pause, Reset, keine Callback-Fehler. Direktstart als .py 6 s geprüft. Neun Screenshots in drei PC-Größen sowie 0°, 1°, 90°, 180° und 1/1000 pm visuell geprüft; Impulspfeile überarbeitet (keine Beschriftungsüberlappung am Stoßpunkt, lesbarer fester Farbschlüssel, Winkelbogen, Zahlenwerte, angepasste Ausschnitte, sichtbare Pfeilspitzen und Zehnerpotenzschreibweise bei sehr kleinen Energien). Erneuter Test bestanden.
- Physikalische Grenzen: ideale relativistische Zwei-Körper-Kinematik; kein Streuquerschnitt, kein gebundenes Elektron. Windows nicht verfügbar; persönliche Prüfung steht aus.
- Python SHA256 6020a00006d8645371673726fb78504d598ab81f47bf01c4e3ab539b955c7828.
- Reproduzierbar: `python tests/test_reference.py`, `bash tests/run_gui_tests.sh`; Logs und PNG unter tests/.
