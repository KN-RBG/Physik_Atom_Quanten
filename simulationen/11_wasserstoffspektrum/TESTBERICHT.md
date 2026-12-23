# QM11 – Testbericht

SHA-256: df7749db37bd08823dd1d27efbdf4e2c4b3d1bf1e6dc1334393231b04345900e

- 5/5 analytische Modelltests.
- 675/675 unabhängige Übergangs-/Energiebilanzfälle für alle 45 Energiepaare (max Wellenlängenabweichung 1,82·10⁻¹¹ nm gegen direkte Rydberg-Frequenzformel), sechs ausgewählte Serienreferenzen. Emission, resonante/nichtresonante Absorption sowie Stoßanregung mit Energieüberschuss und Untergrenze.
- 23/23 tatsächliche Tk-GUI-Prüfungen: Start, Eingabefelder/Slider, ungültige Niveauordnung, Serien, Spektralklick, Energiezoom, nichtresonanter Fall, exakte Resonanz, Animation/Start/Pause/Anfang und diskreter Endzustand, Stoßanregung, Reset und Layout. Kein Callback-Fehler.
- Standalone-Start erfolgreich. Sechs echte Screenshots visuell geprüft. Überlappende Niveaulabel und Bohr-Labels bei erster Sichtprüfung korrigiert, kompakter Titel gekürzt und Energieanzeige zwischen möglichem und abgeschlossenem Ereignis unterschieden; vollständiger Retest.
- Modellgrenzen: idealisierte Wasserstoffniveaus mit reduzierter Masse und Vakuumwellenlänge; keine absoluten Spektralintensitäten, Ionisation oder Linienbreite, keine realen Elektronenbahnen. Windows-/DPI-Praxistest und persönliche Prüfung ausstehend; reale Tk-Fenster unter Linux/Xvfb geprüft.

**Empfohlener nächster Schritt:** persönliche Python-Freigabe zur HTML-Umsetzung.
