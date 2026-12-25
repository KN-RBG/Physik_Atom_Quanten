# QM15 HTML – Prüfbericht

SHA256 Python: 21fc8bfe579789927cb0f0ebe6d001d3471500de1aa059d7edc6f72fdf494a9d  
SHA256 HTML: b035dde393373db5846edefdd60cf0c0cb95509512d81f104197b59e94b9960c

**100/100 tatsächliche Chromium-Prüfgruppen bestanden.** 1200 Parameter-/Ortsfälle (alle 60 reellen/komplexen Zustände, je 20 Orte), je fünf Vergleichswerte (Radialfunktion, Real-/Imaginärteil der Winkel- und Gesamtwellenfunktion). Maximale Abweichung gegenüber Python 6,38 · 10⁻¹⁵, gegenüber unabhängiger SciPy-Referenz 7,22 · 10⁻¹⁵. Zehn unabhängige numerische Normierungs- und Radiusmomentprüfungen, 60 × 5000 tatsächlich im Browser berechnete Trefferstichproben: Geometrie, radialer Erwartungswert (6 % Toleranz) und unabhängiges Dichtemoment der Winkelverteilung (8 % Toleranz); drei bekannte Zustandswerte/Knoten.

Alle Modus-/Basis-/Ebenenwechsel und abhängigen Quantenzahlen, Grenzwerte, direkte Eingaben, Slider und Reset, Schnittversatz/Zoom, neue Stichprobe und stabile Projektion der Stichprobe geprüft. 12 reale Browserfenster-/DPR-Prüfungen (1024×768, 1366×768, 1920×1080; DPR 1/1,25/1,5/2). Zehn Screenshots geprüft; keine abgeschnittenen Diagramme im getesteten Zustand. Keine JavaScript-Fehler, keine externen HTTP-Requests. Rohdaten und Verteilungen stimmen, Samplingfolge nicht punktgleich zu NumPy. Linux Chromium; native Windows-Prüfung ausstehend.

Reproduzieren mit Python/Playwright/Numpy/SciPy: `python tests/test_html.py` (Chromium-Pfad optional per `CHROMIUM_EXECUTABLE`).
