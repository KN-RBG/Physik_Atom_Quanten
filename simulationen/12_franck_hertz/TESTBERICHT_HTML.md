# QM12 – HTML-Prüfung

Python-SHA256: `34f79a3912ec0b0987e6273118cb784424a6337093e53a07a9d4f4397325483f`.
HTML-SHA256: `a65de3c6ac0233ee9299cb8caea25e4cb6d3254c43da50576827d0d469422e4f`.

**1043/1043 tatsächliche Prüfgruppen** in Offline-Chromium bestanden. 324 JS/Python-Kombinationen für Durchlassquote und Strom (maximale absolute Durchlassabweichung 6,67 · 10⁻¹⁶), 324 unabhängige Monte-Carlo-Vergleiche mit 30.000 Elektronen je Fall, 360 unabhängige Stoß-/Energiebilanz-/Gegenfeld-Grenzfallprüfungen, 561 Stützstellen der vollständigen Standardkennlinie. Fünf Maxima bei 4,30/9,20/14,10/19,00/23,90 V, alle vier Abstände 4,90 V; positive steigende Minima, zunehmende absolute Wellenhöhe (etwa 2,06 bis 12,20 nA) und erneuter Anstieg nach fünftem Minimum auf 57,68 nA bei 28 V verifiziert.

Reale Browserbedienungsprüfungen: Zahleneingaben mit Komma, NaN-Abweisung, Schieberegler, Hg/Vakuum, beide Kennlinien, virtuelle Messpunkte, Neuziehung, Start/Pause, stabiler Pausenzustand, Anfang, Spannungsscan, Reset, Spannungsabstandsmarkierungen ein/aus, nA-Achse und 28-V-Grenze. 1024×768, 1366×768 bei DPR 1/1,25/1,5/2, 1920×1080; acht echte Screenshots, Layout/Canvasauflösung geprüft; kompakte Ansicht und Vergleich visuell kontrolliert. Echte Indizes in den Canvasachsen nach visueller Prüfung ergänzt und vollständige Testreihe wiederholt. Keine JS-Ausnahmen/externen Anfragen.

Grenze: keine native Windows-Messung, keine reale Apparatur oder kalibrierte Messdaten; Zufallsgeneratoren nicht bitgleich, dieselbe Modellphysik.

Tests: `CHROMIUM_PATH=/pfad/zu/chromium python tests/test_HTML.py`; Protokoll und strukturierte Ergebnisse unter tests/.
