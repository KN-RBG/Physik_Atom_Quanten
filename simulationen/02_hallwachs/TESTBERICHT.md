# QM02 – Testbericht

**Fachmodell:** E_Ph=hc/λ, E_kin,max=max(0,E_Ph−W_A), exemplarisch W_A=4,3 eV (Zn; reale Oberflächen variieren, siehe [historische Messung](https://journals.aps.org/pr/abstract/10.1103/PhysRev.50.481)). Oberhalb der Austrittsgrenze und bei transparentem Filter ist die Ausgangsrate proportional zum relativen Photonenfluss. Die Entladung folgt einem bewusst vereinfachten Ladungsmodell: U(0)=−5/0/+5 V, C=20 pF, Fluchtstrom proportional zum Photonenfluss bei negativem Potential; bei positivem Potential linear abgestufte Fluchtwahrscheinlichkeit bis zur Sperrspannung E_kin,max/e. Analytisch stückweise berechnet; Q=CU und N=C[U(t)−U(0)]/e. Idealisierter Glasfilter sperrt λ<400 nm; das ist keine allgemeine Materialkennlinie. Keine konkrete UV-Geräteanleitung oder reale Entladungszeit.

**Tatsächlich geprüft:** 8/8 interne Modelltests. 1/1 unabhängige ODE-Referenzgruppe, 108 Fälle ×101 Zeitpunkte, maximale Abweichung 3,4347 · 10⁻¹⁰ V; Ladungsmonotonie und Zahl entwichener Elektronen. Tatsächlicher __main__-Direktstart mit sichtbarem Tk-Fenster erfolgreich. 18/18 echte Tk-GUI-Prüfgruppen: sämtliche Anfangsladungen, Glas, UV und sichtbares Licht, direkte Werte und Regler, Nulllicht, Animation/Pause/Scrub/Ende/Reset, ungültige Werte. Sieben echte Screenshots, 1000×645,1320×716,1800×950 und repräsentative Zustände visuell geprüft. Keine Callback-Ausnahmen.

**Modellgrenzen:** relative Photonenrate, keine absolute Quantenausbeute; keine Mehrphotonenprozesse, reale Oberflächen, spektrale Filterkennlinien oder genaue Elektroskopmechanik. Persönlicher Windows-PC-Test steht aus.

SHA-256 `d95e1dd6ef52d089d2e093074567c727bc3cf2d60e4a719395df93b789903a7b`. Prüfprogramme und Logs unter tests/.

**Empfohlener nächster Schritt:** Persönliche Python-Prüfung.
