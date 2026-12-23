# QM05 – Testbericht

SHA-256: d522ce7d10320a0ea327f7a8ccb753e8a25edd97884287935e2611b59462d2ef

- 5/5 analytische Modelltests, 198/198 unabhängige Parameterfälle (396 Einzelringe): max Radiusabweichung 1,43·10⁻¹⁴ mm, max rückgerechnete Wellenlänge 6,47·10⁻²⁷ m. Unabhängige relativistische Energie-Impuls-Beziehung und Vektorprojektion; Grenzfall der Kugelprojektion und Relation der Graphit-Abstände zu hexagonaler Geometrie.
- 23/23 tatsächliche Tk-GUI-Prüfungen: sämtliche Slider/Eingaben, ungültige Werte, beide Impulsmodelle, beide Schirmmodelle, Ringwahl, Radius/Durchmesser, Modellring übernehmen, echter Messklick und Spannungsklick, Reset, ungültige Kugelprojektion, kompakte/breite Ansicht.
- Direkter Start der Python-Datei erfolgreich. Vier echte Screenshots visuell geprüft; gekürzter Schirmtitel nach erster Sichtprüfung im kompakten Fenster, vollständiger Retest.
- Modellgrenzen: statische interaktive virtuelle Messung (keine zusätzliche Animation nötig), idealisierter flacher bzw. kugelförmig projizierter Schirm, zwei Graphit-Spacings, erste Ordnung; keine reale Hardware, Intensitäten, Mehrfachstreuung oder Apparateanleitungen. Windows-Tk/HiDPI und persönliche Prüfung ausstehend; reale Tk-Fenster unter Linux/Xvfb getestet.

**Empfohlener nächster Schritt:** persönliche Python-Freigabe zur HTML-Umsetzung.
