# QM16 – Elektronenkonfiguration und Übergangsregeln

Persönlich freigegebene Python-Version, Skript 1.15. Start: `python elektronenkonfiguration.py` (Tkinter/NumPy/Matplotlib/Pillow).

## Getrennte Modellwahl

- **Elemente (Z = 1–36):** Ordnungszahl des neutralen Atoms im Grundzustand wählen. Angezeigt werden ausschließlich Orbital- und Schalenbesetzung. Orbitalboxen mit geometrisch gezeichneten Spinpfeilen; vereinfachte Aufbaufolge von unten nach oben (1s unten, 4p oben; 4s vor 3d); Pfeil kennzeichnet die Reihenfolge, rechts steht die Zielbesetzung. Die Reihenfolge ist keine maßstäbliche Energieachse. Pauli, Hund und die bekannten Cr/Cu-Ausnahmen bleiben erhalten. Die Animation blendet die Elektronenbesetzung bis zur Zielkonfiguration ein; Schalenbalken zeigen die Zielbesetzung. Dies ist keine zeitliche physikalische Elektronenbewegung.
- **H-Atom: Übergänge (Z = 1):** Ausschließlich das Wasserstoffatom, unabhängig von der zuvor gewählten Ordnungszahl des Elementemodells. Anfangs- und Endzustand n,l,m_l (zulässige Bereiche werden automatisch angepasst), ideale Wasserstoffenergien E_n = −13,605693 eV/n², E1-Regeln Δl = ±1, Δm_l = 0, ±1, Spin unverändert. Verbotene E1-Übergänge zeigen nur die Energiedifferenz, keinen Emissions-/Absorptionspfeil; entartete Zustände keine endliche Photonenergie. Der animierte Pfeil ist ein schematischer Übergang zwischen Energieniveaus, keine Elektronenbahn. Kein Ionisationsübergang und keine Mehrelektronen-Energien nach Wasserstoffformel. E1-Regeln allein sind keine vollständige Übergangsratenrechnung.

Beim Umschalten bleiben die jeweiligen Eingaben getrennt erhalten; die laufende Animation wird gestoppt. **Startwerte** stellt die Anfangseinstellungen wieder her, ohne das gewählte Modell zu wechseln. Die nicht zum Modell gehörenden Bedienelemente und Diagramme werden ausgeblendet.

Persönliche Veröffentlichungsfreigabe und offizielle Veröffentlichung am 25.12.2026. [HTML im Browser öffnen](https://kn-rbg.github.io/Physik_Atom_Quanten/simulationen/16_elektronenkonfiguration/simulation.html) · [Zentrales Simulationsportal](https://kn-rbg.github.io/Physik_Simulationen/).
