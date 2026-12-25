# QM08 – Mach-Zehnder-Interferometer

**Entwicklungsstand:** Persönlich freigegebene Python-Version.

Skriptbezug: Kapitel 1.6, S. 1-67 bis 1-72. Einphotonen-Interferometer mit zwei idealen 50:50-Strahlteilern. Phasenunterschied einstellen, Strahlteiler T2 entfernen, ideale abstrakte Absorber in Weg 1 und/oder 2 einfügen. Dunkelport-Kalibrierung, Einzelereignisse, 100 Photonen, fortlaufende Serie und Statistik zurücksetzen. Theoretische Wahrscheinlichkeiten und gemessene relative Häufigkeiten separat.

Mit beiden offenen Wegen und Phase 0: A 100 %, B 0 %. Mit genau einem Absorber: 25 % A, 25 % B, 50 % Absorption. Bei ideal kalibriertem Dunkelport beweist ein Klick an B die Anwesenheit des Absorbers ohne Absorption des betreffenden Photons. Kein klassischer vorab festgelegter Weg bei kohärenter Superposition.

Python 3 mit NumPy, Matplotlib, Pillow, Tkinter. Start: [mach_zehnder.py](mach_zehnder.py). [Testbericht](TESTBERICHT.md) · [Dunkelport](tests/QM08_Dunkelport_1320x716.png) · [Absorber](tests/QM08_Absorber_1320x716.png).

Persönliche Veröffentlichungsfreigabe und offizielle Veröffentlichung am 25.12.2026. [HTML im Browser öffnen](https://kn-rbg.github.io/Physik_Atom_Quanten/simulationen/08_mach_zehnder/simulation.html) · [Zentrales Simulationsportal](https://kn-rbg.github.io/Physik_Simulationen/).
