# Testbericht QM10 – Python
- 3.721/3.721 Winkelpaare gegen unabhängige cos²/sin²-Wahrscheinlichkeiten, Normierung und beide lokale Marginalen. 16/16 deterministische lokale CHSH-Antwortkombinationen (Grenze exakt 2), 5/5 reproduzierbare statistische Stichproben à 300.000 Paare (inkl. faire unabhängige Einstellungskombinationen und S≈2√2).
- 25/25 echte Tk-GUI-Prüfgruppen: fünf Modi, drei PC-Fenstergrößen 1000×660/1336×738/1600×900, Zahleneingabe, Slider, neue Stichprobe, Anfang, Start/Pause, Reset, keine Callback-Fehler. Direktstart als .py 6 s ohne Absturz. Screenshots visuell geprüft; geometrische Analyzer-Winkel und CHSH-Achsen/Legende korrigiert, erneut geprüft.
- Lokale Strategie ist eine Beispielstrategie, keine vollständige Simulation sämtlicher lokaler Modelle; mathematisch unabhängige Prüfung aller 16 deterministischen Strategien. Physikalische Messgeräte und Windows nicht verfügbar. Persönliche Freigabe ausstehend.
- Reproduzierbar: `python tests/test_reference.py`, `bash tests/run_gui_tests.sh`; Logs und PNG unter tests/.

## Nach Überarbeitung vom 24.12.2026

- Die unabhängigen Modelltests wurden erneut ausgeführt und bestanden (3.721/3.721 Winkelpaare, 16/16 lokale Strategien und 5/5 große Stichproben).
- 41/41 aktuelle reale Tk-GUI-Prüfgruppen bestanden (neu: Anleitungen aller fünf Modi, Vor-/Zurück, drei Winkel-Schnellwahlen, Bedienelemente im kleinen Fenster). Elf Screenshots, darunter alle fünf Modi bei 1000×660 und drei Winkelzustände, wurden tatsächlich erfasst.
- Visuelle Prüfung: kompakte Fensteransicht, klare Münzbalken und Winkelkurven; zunächst bei kleinem Fenster abgeschnittene Korrelationstitel und Überlappung des Bell-Werts mit Legende korrigiert, erneut getestet. Direktstart ohne Fehler. Windows weiterhin nicht verfügbar. Freigabe offen.
