# QM14 – Radiale Schrödinger-Gleichung

**Entwicklungsstand:** Persönlich freigegebene Python-Version.

Skriptbezug: Kapitel 1.14, S. 1-108 bis 1-113 (numerisches Raten der Energie bei wasserstoffähnlichen Ein-Elektron-Systemen).

- Kernladungszahl Z=1–3, Bahndrehimpuls ℓ=0–3, Vergleichszustand n=ℓ+1…5. Energie in eV als Grobwert und Feinabweichung direkt eingeben oder einstellen. Darstellungsbereich der dimensionslosen radialen Koordinate ρ=Zr/a₀.
- Zwei numerische Lösungen der reduzierten radialen Gleichung u=rR: vom Ursprung (regulär) und vom fernen Rand (abklingend). Matching-Rest zeigt die Abweichung im Anschluss der beiden Zweige.
- Rateversuche werden nicht als Wahrscheinlichkeitsdichten normiert. Die empfindliche Auswärtsintegration zeigt den wachsenden Anteil logarithmisch.
- Numerischen Eigenwert übernehmen oder analytischen Bohr-Wert einsetzen. Bei einem numerischen Eigenwert: normierte radiale Verteilung |u|² in ρ und Knotenanzahl. Erkennung auch bei einem anderen Eigenwert als dem ausgewählten Vergleichszustand.
- Vergleich mit −Ry Z²/n² und effektivem Coulomb-/Zentrifugalpotential. Statisches Eigenwertproblem, keine zeitabhängige Elektronenbahn.

Python 3 mit NumPy, Matplotlib, Pillow, Tkinter; keine SciPy-Laufzeitabhängigkeit. Start: [wasserstoff_schroedinger.py](wasserstoff_schroedinger.py). [Testbericht](TESTBERICHT.md) · [Rateversuch](tests/QM14_Rateversuch_1320x716.png) · [1s](tests/QM14_1s_1320x716.png) · [2s](tests/QM14_2s_1320x716.png) · [2p](tests/QM14_2p_1320x716.png).

Persönliche Veröffentlichungsfreigabe und offizielle Veröffentlichung am 25.12.2026. [HTML im Browser öffnen](https://kn-rbg.github.io/Physik_Atom_Quanten/simulationen/14_wasserstoff_schroedinger/simulation.html) · [Zentrales Simulationsportal](https://kn-rbg.github.io/Physik_Simulationen/).
