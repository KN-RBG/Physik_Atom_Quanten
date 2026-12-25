# QM03 – Photoeffekt: Gegenspannung und Haltepotential (HTML-Testversion)

Einzeldatei `simulation.html` lokal im Browser öffnen; keine externen Bibliotheken. Fachliche Grundlage: persönlich freigegebene Python-Version `photoeffekt.py` (SHA256 5fef238842d5a8e2923d75048bf4daa25bc7bf3d59e195ea1fa1ccd6512240be). Noch keine offizielle Veröffentlichung.

- Filterlicht bzw. feste LED-Wellenlängen, vier Modellmetalle, Licht ein/aus, Wellenlänge, Intensität und Blendenöffnung, Gegenfeldspannung mit Regler und Eingabe.
- Fotozelle mit schematischen Photonen und Elektronen, Kennlinie der Gegenfeldmethode inkl. Nullstromgrenze, Aufbau des Haltepotentials (modellierter 1-nF-Kondensator) und Start, Pause, Anfang.
- Ideale gerundete Messwerte erfassen, bei gleicher Frequenz ersetzen, Materialwechsel löscht Messreihe, lineare Ausgleichsgerade, Plancksches Wirkungsquantum und Austrittsarbeit anzeigen; Reset.
- Modell folgt der Python-Version mit ideal konstanter Quantenausbeute, linearer Energieverteilung der Photoelektronen und idealisierter Haltepotentialdynamik. Keine genaue LED-Umkehrmessung oder realen Gerätekonstruktion. Die Elektronenpunkte sind schematisch, keine maßstäbliche Bahn.

JavaScript/Canvas statt Tk/Matplotlib; browserübliche Grafikdarstellung und scrollbare Steuerung in kleinen Fenstern. Kein funktionaler Modellunterschied.
