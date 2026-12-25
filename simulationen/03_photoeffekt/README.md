# 03 – Photoeffekt: Gegenspannung und Haltepotential

Persönlich freigegebene Python-Version. Start: `python photoeffekt.py`; NumPy, Matplotlib, Tkinter erforderlich.

Wellenlänge frei (Filter) oder fünf LED-Farben; Material, Lichtintensität, Blendenöffnung, Lichtschalter und Gegenspannung. Start/Pause, Anfang und Standardwerte. Die Gegenspannung ist positiv im bremsenden Sinn. Virtuelle Messwerte mit 0,01-V-Rundung erfassen und löschen; linearer Fit von E_kin,max gegen f bestimmt h und Austrittsarbeit.

Idealisiertes Modell: E_kin,max=max(hf−E_A, 0); oberhalb der Schwelle Strom proportional Photonenzahl und Blendenfläche (konstante Quantenausbeute). Gleichverteilte Elektronenenergie ergibt lineare Gegenfeld-Kennlinie, nicht die reale Kennlinie einer konkreten Fotozelle. Haltepotential: didaktisches Kapazitätsmodell C=1 nF, U(t)=U_H[1−exp(−I_sat t/(CU_H))], Parameterwechsel beginnt neuen Versuch. Elektronenbewegung schematisch; nicht als tatsächliche Flugbahnberechnung verstehen. LED als Lichtquelle, nicht als exakte Umkehrmessung; separate Simulation IF11 für Röntgenspektrum. Materialwerte sind beispielhafte Modellwerte.

Persönliche Veröffentlichungsfreigabe und offizielle Veröffentlichung am 25.12.2026. [HTML im Browser öffnen](https://kn-rbg.github.io/Physik_Atom_Quanten/simulationen/03_photoeffekt/simulation.html) · [Zentrales Simulationsportal](https://kn-rbg.github.io/Physik_Simulationen/).
