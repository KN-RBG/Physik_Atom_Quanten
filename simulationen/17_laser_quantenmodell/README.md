# QM17 – Laser als Quantensystem (JG1/JG2)

**Persönlich freigegebene Python-Version.**

`python laser_quantenmodell.py` mit NumPy, Matplotlib, Pillow und Tkinter starten. Keine Netzwerkverbindung erforderlich.

Das Programm behandelt lediglich das grundlegende quantenphysikalische Prinzip in Kapitel 1.17: Absorption, spontane Emission, stimulierte Emission und Besetzungsinversion. Es simuliert **kein reales Lasergerät** und gibt keine Auslegung, Leistungsdaten oder Anwendungshinweise.

- Einzelvorgang in der Auswahl wählen. Die Wellenbilder sind qualitative Phasenvergleiche: Absorption ohne neu emittiertes Photon, spontane Emission mit unabhängigen beispielhaften Phasen, stimulierte Emission in denselben Modus mit gleicher Frequenz und Phase. Der einzelne Vorgang ist unabhängig von der gerade vorhandenen Population zur Erklärung auswählbar.
- Pumpe und Stimulus sind dimensionslose Modellgrößen, keine Hardware- oder Feldparameter. Die Niveaubesetzungen und ihre Differenz in Prozent beobachten. Start/Pause, Anfang mit aktuellen Parametern, Startwerte, Pumpe aus. Änderungen der Modellwerte erhalten die Population und Modellzeit; die Kurven laufen weiter.
- Die Populationen stellen normierte Anteile eines abstrakten Ensembles dar. Schnelle Relaxation 2→1 und langsamere spontane Emission 1→0; symmetrische stimulierte Auf-/Abwärtsübergänge zwischen 0 und 1. Besetzungsinversion bedeutet N₁>N₀, nicht automatisch ein reales Laserfeld oder eine bestimmte Leistung.
- Das Wellenbild ist bewusst schematisch und nicht feldstärkekalibriert. Kein Resonator, keine Emissionsleistung, keine reale Zeit-/Energieskala.

Numerisch: lineares, konservatives Drei-Zustands-Übergangsmodell; Positivität und Summenerhaltung durch Uniformisierung der Markov-Übergangsmatrix. Modellzeit ist dimensionslos, Tempo lediglich Wiedergabesteuerung. Keine realen Laserraten.

Tests: `python laser_quantenmodell.py --test` und unabhängiger Referenzvergleich `python tests/test_reference.py` (zusätzlich SciPy).

Persönliche Veröffentlichungsfreigabe und offizielle Veröffentlichung am 25.12.2026. [HTML im Browser öffnen](https://kn-rbg.github.io/Physik_Atom_Quanten/simulationen/17_laser_quantenmodell/simulation.html) · [Zentrales Simulationsportal](https://kn-rbg.github.io/Physik_Simulationen/).
