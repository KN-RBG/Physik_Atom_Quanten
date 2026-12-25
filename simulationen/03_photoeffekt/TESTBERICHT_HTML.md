# QM03 HTML – Prüfbericht

SHA256 Python: 5fef238842d5a8e2923d75048bf4daa25bc7bf3d59e195ea1fa1ccd6512240be  
SHA256 HTML: fe3ca04b2a5e415206861b98a3b746f8ceeac5e439a09dbe5486d4f5765be17e

**38/38 tatsächliche Chromium-Prüfgruppen bestanden.** 800 Parameterfälle (4 Modellmetalle, Ein/Aus, zehn Wellenlängen einschließlich photoelektrischer Schwelle, unabhängige Intensitäts-/Blendeneingaben, Spannungen und Zeitpunkte): sieben Modellwerte je Fall; maximale Abweichung gegenüber Python 0, unabhängige physikalische Vergleichsrechnung 6,94 · 10⁻¹⁶ in den jeweiligen Einheiten. Fitwerte gegen Python geprüft. Regler und Eingabe (Komma/ungültige Werte), LED-Schalter, Materialwechsel, Licht aus, Schwellenfall, Messreihe, Haltepotentialanimation, Pause, Rücksetzen.

12 reale Fenster-/DPR-Prüfungen (1024×768, 1366×768, 1920×1080; DPR 1/1,25/1,5/2); Canvas-Rastermaße, sichtbare Diagramme und keine horizontale Überbreite. Zehn Screenshots erstellt und visuell geprüft. Unterstriche in Canvas-Achsenbeschriftungen durch gerenderte kleinere Indizes ersetzt und vollständiger Test wiederholt. Keine JavaScript-Fehler, keine externen Requests im Offline-Kontext. Linux Chromium; native Windows-Prüfung ausstehend.

Reproduzieren mit Python/Playwright/Numpy: `python tests/test_html.py` (Chromium-Pfad optional per `CHROMIUM_EXECUTABLE`). 
