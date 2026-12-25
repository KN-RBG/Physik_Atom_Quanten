# QM06 – HTML-Prüfung

Python-SHA256: `34779be0cbf9a5492d571d57997911ed1dfdb295b5ffe4f8d0b5b6e0a98187c4`.
HTML-SHA256: `3253fa2b45271eb84782f18b4a2e6587d14d27bcf89053935c498ef11f0a0edb`.

**349/349 Prüfgruppen** in Offline-Chromium bestanden. 144 JS/Python-Paritätsvergleiche (je 12.001 bzw. 6.001 Stützstellen; maximale absolute Dichteabweichung 3,12 · 10⁻¹⁴) und 144 unabhängige Dichtenormierungsprüfungen (komplexe Amplituden bzw. analytische Gaußprofile), Inverse-CDF-Grenzprüfungen, reale Browser-Eingaben/Slider, Moduswahl, Spaltwahl, Wegmarkierung, getrennte Kurven, Einzelereignisse, Start/Pause, vollständiger Reset und Resize. Keine externen Anfragen und keine JS-Ausnahmen. 1024×768, 1366×768 bei DPR 1/1,25/1,5/2, 1920×1080; acht echte Screenshots, Layout/Canvasauflösung geprüft; kompakte und große Ansichten visuell kontrolliert.

Grenze: keine native Windows-Messung, keine reale Apparatur; unterschiedliche Zufallsgeneratoren bei Python/JS (Modellverteilungen identisch).

Tests: `CHROMIUM_PATH=/pfad/zu/chromium python tests/test_HTML.py`; Protokoll und strukturierte Ergebnisse unter tests/.
