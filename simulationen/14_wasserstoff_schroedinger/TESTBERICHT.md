# QM14 – Testbericht

**Fachmodell:** Zeitunabhängige radiale Schrödinger-Gleichung des nichtrelativistischen wasserstoffähnlichen Ein-Elektron-Systems bei unendlich schwerem Punktkern. Reduzierte Radialfunktion u=rR, in dimensionsloser Koordinate ρ=Zr/a₀ mit entsprechender Amplitudenskalierung normiert:

\[
-u'' + [\\ell(\\ell+1)/\\rho^2 - 2/\\rho]u = \\varepsilon u, \\quad \\varepsilon=E/(R_yZ^2).
\]

Reguläre Lösung u(0)=0, äußerer Dirichlet-Rand u(120)=0 als Näherung des Abklingens für gebundene Zustände. Gleichmäßiges Gitter Δρ=0,025 und zentrale Finite-Differenzen zweiter Ordnung. Eigenwertsuche per Sturm-Zählung und Bisektion des symmetrischen tridiagonalen Operators, anschließend zweiseitiges Matching. Normierter Wronskian der benachbarten Gitterwerte als Anschlussrest. Keine analytischen Eigenfunktionen zur numerischen Konstruktion verwendet. Anerkennung bei Nähe des Suchwerts zu einem der n≤5 numerischen Werte (Toleranz 5 · 10⁻⁸ Ry Z²); Vergleichszustand kann davon abweichen. Nur dann skalierte radiale Verteilung ∫|u|² dρ=1. Rohintegration vom Ursprung über große Abstände numerisch empfindlich; logarithmisches Diagramm ist ausdrücklich keine normierte Wahrscheinlichkeitsdichte. Energiesuchbereich bewusst auf die erfassten n≤5-Zustände begrenzt.

**Tatsächlich geprüft:** 6/6 interne Modelltests. 4/4 unabhängige Referenzgruppen:
- 14 unabhängige tridiagonale Eigenwerte und Eigenvektoren via SciPy (nur Testbibliothek): maximaler Eigenwertfehler 7,9348 · 10⁻¹³ Ry, maximaler normierter Eigenfunktionsfehler 9,2161 · 10⁻¹², maximale Abweichung zum analytischen Spektrum 0,0001562 Ry (Finite-Differenzen-Fehler).
- Analytische reduzierte Radialfunktionen 1s, 2s, 2p bestätigt.
- Gitterverfeinerung von 0,05 auf 0,025: Fehlerverhältnis 3,9963, entsprechend zweiter Ordnung.
- 20 endliche Rateversuche, keine falsche Dichtenormierung.

Tatsächlicher __main__-Direktstart mit sichtbarem Tk-Fenster erfolgreich. 15/15 echte Tk-GUI-Prüfgruppen: Rateversuch, numerischer Eigenwert, Log-Rohintegration, verschiedene l/n, Knoten/Norm, Z²-Skalierung, Bohr-Vergleich, Fein-/Grobwert, Darstellungsregler, ungültiges n, Reset. Sieben echte Screenshots in 1000×645, 1320×716, 1800×950; repräsentativ visuell geprüft. Überlappende Kurvenbeschriftung entfernt, Erkennung anderer Eigenwerte ergänzt, Suchbereich begrenzt; vollständiger Retest durchgeführt. Keine Callback-Ausnahmen.

**Modellgrenzen:** endlicher Radialbereich und Gitterfehler; keine reduzierte Kernmasse, Spin-, Fein-, Hyperfeinstruktur oder Mehr-Elektronen-Wechselwirkung. Numerische Näherung nicht mit exakter analytischer Lösung verwechseln. Keine zeitabhängige Animation, da stationäres Eigenwertproblem. Persönlicher Windows-PC-Test steht aus.

SHA-256 `7bcf6532fc2bfa0fc7bf768ef0888e26070570d2ff54bd1dfa6278728fb51311`. Tests und Logs im Ordner tests/.

**Empfohlener nächster Schritt:** Persönliche Python-Prüfung.
