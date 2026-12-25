# QM15 – Wasserstofforbitale (HTML-Version)

Einzeldatei `simulation.html` lokal im Browser öffnen; keine externen Bibliotheken. Fachliche Grundlage: persönlich freigegebene Python-Version `wasserstofforbitale.py` (SHA256 21fc8bfe579789927cb0f0ebe6d001d3471500de1aa059d7edc6f72fdf494a9d).

- Quantenzahlen n=1–4, abhängige l und m mit zulässigen Grenzen, reelle oder komplexe Orbitalbasis; Zustandsangaben, Energien, mittlerer Radius und radiale Knoten.
- Drei orthogonale Schnittebenen mit verstellbarem Schnittversatz und Zoom, Dichtebild und vorzeichenbehafteter Realteil. Relative Farbskala mit Legende; Phase ist keine elektrische Ladung.
- Unabhängige Stichproben der 3D-Dichte als Trefferprojektion, 100–5000 Treffer, neue Stichprobe, Radialverteilung mit Histogramm und markiertem Erwartungswert; Reset.
- Normierte analytische Wasserstoffzustände, radiale Laguerre-Polynome und assoziierte Legendre-Funktionen. Radiales Sampling per invertierter numerischer Verteilungsfunktion; Richtung per Ablehnungsverfahren. Kein Pfad eines Elektrons. Zustandsmodell ohne Spin/Feinstruktur.

JavaScript/Canvas statt Tk/Matplotlib: eigene approximierte Viridis- und RdBu-Farbskalen, Browser-Zufallszahlengenerator (deterministisch per Seed, identische Verteilung, keine punktweise NumPy-Zufallsfolge). Fachlicher Modellkern und Bedienung erhalten.

Persönliche Veröffentlichungsfreigabe und offizielle Veröffentlichung am 25.12.2026. [HTML im Browser öffnen](https://kn-rbg.github.io/Physik_Atom_Quanten/simulationen/15_wasserstofforbitale/simulation.html) · [Zentrales Simulationsportal](https://kn-rbg.github.io/Physik_Simulationen/).
