# QM02 – HTML-Testbericht (25.12.2026)

**90/90** tatsächliche Modell-/Chromium-Prüfgruppen bestanden. 210 Konfigurationen (sieben Wellenlängen, fünf Photonenraten, drei Ladungszustände, Glasfilter an/aus), 1.470 JS/Python-Zeit-Zustandsvergleiche (U und N) mit relativer Toleranz 2·10⁻¹², unabhängige Photonenergie und Ladungsbilanz Q=C·U, untere/obere Potentialgrenzen. Offline file://-Direktstarts bei 1024×768, 1366×768, 1920×1080 (DPR 1) und 1366×768 (DPR 1,5), kein externer Request/keine ungefangene JS-Ausnahme. Layout, UV/Glas/sichtbar/neutral/positiv, Zahlen-/Dezimaleingabe und ungültige Werte, Regler, Animation/Pause, Zeitschieber, Anfang, Tempo, automatischer Stopp nach 12 s, Wiederstart, Reset und DPR-Pixelgröße tatsächlich geprüft. Nach Angleichen der Rundung an Python (exakte halbe Schritte zum geraden Wert) vollständig erneut getestet. Zwölf Start-, UV- und Glas-Screenshots bei vier Bildschirmprofilen; visuelle Prüfung kompakt, groß und hoher DPR.

Python SHA256: d95e1dd6ef52d089d2e093074567c727bc3cf2d60e4a719395df93b789903a7b.
HTML SHA256: ce62ed0d8199b8c342ca16b7c95ed641426110751706ca17480331ac4303ed98.

Reproduzierbar: CHROMIUM=/pfad/zu/chromium python tests/test_HTML02.py (Python, NumPy, Matplotlib, Playwright); Logs/Screenshots im tests-Ordner. Native Windows- und tatsächliche GitHub-Pages-Prüfung noch ausstehend; erst persönliche HTML-Freigabe.
