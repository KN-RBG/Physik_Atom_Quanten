# QM11 – Wasserstoffspektrum und Bohrs Atommodell (JG1/JG2)

**Persönlich freigegebene Python-Version.**

`python wasserstoffspektrum.py` mit NumPy, Matplotlib, Pillow und Tkinter starten. Keine Netzwerkverbindung erforderlich.

## Bedienung in drei Schritten

1. Oben ein **Beispiel** wählen (Hα, Hβ, Lyman-α, passendes/unpassendes Photon, Stoß mit/ohne Überschussenergie). Alternativ Vorgang und beide Niveaus einstellen. Links stehen die Start-/Zielzustände; das Energieniveauschema und das historische Bohr-Bild zeigen die Auswahl. „Start“ animiert den Übergang, „Pause“/„Weiter“ unterbricht, „Erneut“ wiederholt, „Anfang“ setzt nur die Animation zurück.
2. Spektrallinie im Diagramm anklicken oder Serie wählen: So lassen sich beispielsweise die Übergänge der Balmer-Serie vergleichen. Zoom vergrößert den Energiebereich ab n=2.
3. Die Energiebilanz und der kontextabhängige Hinweis erklären, was das Atom bzw. Photon oder Stoßelektron tut. Bei Emission ist keine Energiezufuhr notwendig; bei Absorption muss die Resonanzenergie getroffen werden; beim Stoß darf Energie übrig bleiben.

Wähle unteres und oberes Energieniveau (1≤n_unten<n_oben≤10), Emission, Photonenabsorption oder Stoßanregung. Der Übergang zeigt den diskreten Wechsel des atomaren Zustands; Start/Pause, Anfang und Startwerte. Bei Absorption wird die passende Photonenenergie über die Schaltfläche exakt gesetzt. Eingaben innerhalb der Rundung auf vier Dezimalstellen (±0,00005 eV) werden auf die exakte Energie zurückgeführt, keine reale Linienbreite. Ein nichtresonantes Photon lässt den gewählten Zustand unverändert. Stoßanregung ist im ausgewählten gebundenen Übergang bei hinreichender Energie möglich, die verbleibende Energie wird angegeben; Ionisation und konkurrierende Übergänge werden nicht simuliert.

Serien Lyman, Balmer, Paschen, Brackett, Pfund, Humphreys oder alle gebundenen Übergänge bis n=10 anzeigen. Der breite Spektralbereich verwendet eine logarithmische Wellenlängenachse, daneben der sichtbare Bereich; UV/IR-Farben sind symbolisch. Klick ins Spektrum wählt die nächstgelegene angezeigte Linie. Die Niveaudarstellung kann ab n=2 vergrößert werden, wenn beide ausgewählten Niveaus dort liegen.

Modell: Wasserstoff-Rydbergkonstante mit reduzierter Masse R_H = R∞/(1+m_e/m_p); E_n = −hcR_H/n², ΔE=hf=hc/λ₀. Vakuumwellenlängen unterscheiden sich geringfügig von Tabellenwerten in Luft (z. B. Hα 656,47 statt rund 656,28 nm). Historische Bohr-Radien proportional n², keine echten Elektronenbahnen oder kontinuierliche Zwischenenergien; Grenzen: nur Niveaudifferenzen, keine Übergangswahrscheinlichkeiten, Linienintensität, Auswahlregeln einzelner Unterniveaus, Fein-/Hyperfeinstruktur oder Ionisation.

Persönliche Veröffentlichungsfreigabe und offizielle Veröffentlichung am 25.12.2026. [HTML im Browser öffnen](https://kn-rbg.github.io/Physik_Atom_Quanten/simulationen/11_wasserstoffspektrum/simulation.html) · [Zentrales Simulationsportal](https://kn-rbg.github.io/Physik_Simulationen/).
