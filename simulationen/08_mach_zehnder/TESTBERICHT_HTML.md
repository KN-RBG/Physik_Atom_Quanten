# QM08 – HTML-Testbericht (25.12.2026)

**103/103** tatsächliche Modell-/Chromium-Prüfgruppen bestanden. 2.888 unabhängige Parameterfälle (361 Winkel, 2×2 Absorber, 2 Strahlteilerzustände) mit JS/Python-Komplexamplituden/Wahrscheinlichkeiten verglichen (Toleranz 2·10⁻¹⁴); analytische unabhängige Wahrscheinlichkeitsformeln und Summe 1, alle Dunkelportbedingungen. Deterministische unabhängige 100.000-Sample-Prüfung der kategorialen Auswahl (Sollanteile 1/4, 1/4, 1/2, Toleranz 0,008). Offline file://-Direktstarts bei 1024×768, 1366×768, 1920×1080 (DPR 1) und 1366×768 (DPR 1,5), kein externer Request/keine ungefangene JS-Ausnahme. Layout, Kalibrierung/Einzelereignis, 100er-Serie, φ=180°, ungültige Eingaben, beide Absorber einzeln/zusammen und zweiter Strahlteiler, Statistiklöschen, kontinuierliche Serie/Pause, Änderung der Rate ohne Statistikreset, Winkelregler, Reset und DPR-Pixelgröße tatsächlich geprüft. Nach visuell erkannter T₂-Labelüberlagerung und Meldungsrücksetzung vollständig erneut getestet. 16 Bildschirmaufnahmen der Start-, Einzelabsorber-, Doppelabsorber- und offenen Zustände bei vier Bildschirmprofilen; kompakte, große und hohe DPR Ansichten visuell geprüft.

Python SHA256: 3fb77a3e75c134be45cabb77965de25e7f642fde3da4667aa8bb9533d4dcd892.
HTML SHA256: a756a8a53adc52728057582bb6df5415cc0a353b1ac6c4b6ee8b11c24ae79555.

Reproduzierbar: CHROMIUM=/pfad/zu/chromium python tests/test_HTML08.py (Python, NumPy, Matplotlib, Playwright); Logs/Screenshots im tests-Ordner. Native Windows- und tatsächliche GitHub-Pages-Prüfung noch ausstehend; erst persönliche HTML-Freigabe.
