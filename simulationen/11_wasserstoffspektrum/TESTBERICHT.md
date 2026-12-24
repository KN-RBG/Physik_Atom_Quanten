# QM11 – Testbericht

SHA-256: 00782774f85d5f9e782f8769c7facef44ad22fbdd6aaeea0f75620235be88955

- 5/5 analytische Modelltests.
- 675/675 unabhängige Übergangs-/Energiebilanzfälle für alle 45 Energiepaare (max Wellenlängenabweichung 1,82·10⁻¹¹ nm gegen direkte Rydberg-Frequenzformel), sechs ausgewählte Serienreferenzen. Emission, resonante/nichtresonante Absorption sowie Stoßanregung mit Energieüberschuss und Untergrenze.
- 30/30 tatsächliche Tk-GUI-Prüfungen: Start, sieben geführte Beispiele mit Modellzustand und Hinweisen, Eingabefelder/Slider, ungültige Niveauordnung, Serien, Spektralklick, Energiezoom, nichtresonanter Fall, exakte Resonanz, Animation/Start/Pause/Anfang und diskreter Endzustand, Stoßanregung, Reset und Layout. Kein Callback-Fehler.
- Standalone-Start erfolgreich. Sechs echte aktualisierte Screenshots bei 1000×690 bis 1880×1020 visuell geprüft. Bei der Nacharbeit wurden überlange Modus- und Hinweisbeschriftungen im Kompaktfenster verkürzt, das am linken Rand abgeschnittene n-Label durch erweiterte x-Achse behoben und alle Tests wiederholt.
- Modellgrenzen: idealisierte Wasserstoffniveaus mit reduzierter Masse und Vakuumwellenlänge; keine absoluten Spektralintensitäten, Ionisation oder Linienbreite, keine realen Elektronenbahnen. Windows-/DPI-Praxistest und persönliche Prüfung ausstehend; reale Tk-Fenster unter Linux/Xvfb geprüft.

**Empfohlener nächster Schritt:** persönliche Python-Freigabe zur HTML-Umsetzung.
