# QM09 HTML – Prüfbericht

SHA256 Python: 94076c7941adff6ecb2ee48bb6d86d831fbbfe6d8e038e7d702dec9fef383fac  
SHA256 HTML: c280d8e68a2669aafa9d056fdaccef8478516b73fece28c850431e055cb763f2

**38/38 tatsächliche Chromium-Prüfgruppen bestanden.** 800 Parameterfälle zu jeweils zehn Modellwerten (beide Wellenfunktionen, Dichten, Gaußmomente und Spaltgrößen); maximale Abweichung gegenüber Python 7,77 · 10⁻¹⁶, unabhängige Dichteformeln 4,86 · 10⁻¹⁷ in den jeweiligen Einheiten. Acht echte 32768-Punkte-FFT-Vergleiche mit NumPy (beide Modelle, extreme Breiten/Phasen): maximale Dichteabweichung 7,16 · 10⁻¹³. Normierung und numerisch integrierte Momente der Gaußverteilung unabhängig geprüft. Kein endliches Δp für den idealen Rechteckspalt behauptet.

Echte Browserinteraktionen: Regler, Eingabe, Komma und ungültige Werte, Moduswechsel, Kombination aus Hauptkurve, FFT, Wellenfunktion und Breitenmarkierungen, Animation/Pause, Parameteränderung stoppt, Reset. 12 Fenster-/DPR-Prüfungen (1024×768, 1366×768, 1920×1080; DPR 1/1,25/1,5/2). Neun Screenshots erstellt und visuell geprüft, vollständiger Retest nach Korrektur kleiner typografischer Details. Keine JavaScript-Fehler, keine externen HTTP-Requests. Linux Chromium; native Windows-Prüfung ausstehend.

Reproduzieren mit Python/Playwright/Numpy: `python tests/test_html.py` (Chromium-Pfad optional per `CHROMIUM_EXECUTABLE`).
