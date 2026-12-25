# QM09 – Orts-Impuls-Unbestimmtheit (HTML-Version)

Einzeldatei `simulation.html` lokal im Browser öffnen; keine externen Bibliotheken. Grundlage: persönlich freigegebene Python-Version `unbestimmtheitsrelation.py`, SHA256 94076c7941adff6ecb2ee48bb6d86d831fbbfe6d8e038e7d702dec9fef383fac.

- Gaußpaket und ideal rechteckiger Einzelspalt, einstellbare Ortsbreite/Spaltbreite, mittlerer Impuls und quadratische Phase (nur Gaußpaket). Regler und direkte Zahleneingabe. Ortswellenfunktion (Re/Im und Betrag), Orts- und Impulswahrscheinlichkeitsdichten.
- Breitenmarkierungen, analytische Kurven und tatsächlich berechnete radix-2-FFT (32768 Punkte, x-Schritt 0,002 nm) zuschaltbar. Breitenvariation als Animation der Präparation, nicht der Zeitentwicklung. Vollständiger Reset.
- Gauß: ΔxΔp = ℏ√(1+χ²)/2. Ideal rechteckiger Spalt: abrupt abgeschnittene Wellenfunktion, Δx=b/√12, erste Nullstellen p₀ ± 2πℏ/b sind **keine** Standardabweichung; Δp divergiert. Markierte Spaltweite, abgedeckte Blendenbereiche und Erklärung.

JavaScript/Canvas statt Tk/Matplotlib; browserübliche Grafikdarstellung. FFT-Betragsquadrate stimmen bis zu Rundungsfehlern mit NumPy überein. Kein funktionaler Modellunterschied.

Persönliche Veröffentlichungsfreigabe und offizielle Veröffentlichung am 25.12.2026. [HTML im Browser öffnen](https://kn-rbg.github.io/Physik_Atom_Quanten/simulationen/09_unbestimmtheitsrelation/simulation.html) · [Zentrales Simulationsportal](https://kn-rbg.github.io/Physik_Simulationen/).
