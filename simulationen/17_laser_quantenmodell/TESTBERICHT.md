# QM17 – Testbericht

SHA-256: 2548e1774258633e75f014d3190df85619e5d894ea131cc1605146f1fcfc0000

- 5/5 analytische Modelltests: normierte Populationen, Positivität, kein Pumpen, spontane Relaxation, symmetrische stimulierte Übergänge und qualitative Phasenbilder.
- 376/376 unabhängige Matrixexponential-Vergleichsfälle mit SciPy (Grenzwerte, Zufallsfälle, unterschiedliche Ausgangszustände), max absolute normierte Populationsabweichung 3,00·10⁻¹⁵; Inversion und anschließender Zerfall bestätigt.
- 20/20 tatsächliche Tk-GUI-Prüfungen: sämtliche Slider/Eingaben, ungültige Werte, Absorption, spontane/stimulierte Emission und Phasengleichheit, echter Start/Pause, konservierte Population, tatsächliche Inversion, Pumpe aus, Anfang, Reset, kompakte und breite Anzeige. Keine Tk-Callback-Ausnahmen.
- Direkter Start der Python-Datei erfolgreich. Sechs echte Tk-Screenshots visuell geprüft (Standard, Absorption, spontan, Inversion, kompakt, breit).
- Modellgrenzen: rein dimensionsloses, konzeptionelles Drei-Niveau-Lehrmodell; keine realen Laserdaten, Resonator, Leistungs- oder Expositionsauslegung, Hardware oder Anwendung. Die Wellenbilder sind qualitative Modus-/Phasenbeispiele, keine tatsächlichen elektromagnetischen Feldstärken. Einzelvorgang unabhängig von der Population. Windows-Tk/HiDPI und persönliche Prüfung ausstehend; reale Tk-Fenster unter Linux/Xvfb geprüft.

**Empfohlener nächster Schritt:** persönliche Python-Freigabe zur HTML-Umsetzung.
