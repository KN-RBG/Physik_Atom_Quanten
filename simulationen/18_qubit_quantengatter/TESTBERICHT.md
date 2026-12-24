# QM18 – Python-Testbericht

**928/928 unabhängige Modellprüfungen** bestanden: 100 Winkelkombinationen mit Norm/Spur, unabhängiger analytischer Bloch-Formel, Born-Z-/X-Projektion, invarianten globalen Phasen, klassischem Gemisch und vier Gatter-Sollwerten; CNOT-Wahrheitstabelle, Zielqubits, Bell-Zustand und klassisch korrelierter Gegenfall, lokale Reduktion bei global reinem Zustand, deterministisches Ergebnis nach Projektionsmessung.

**38/38 reale Tk-GUI-Prüfungen** bestanden: Winkel, Phase und Rate per Direkteingabe, Komma, NaN-Abweisung, Slider, Präparation/Gemisch, X/Z/H/S/CNOT, Zielqubit, alle drei Modi, Bell/klassisch korrelierter Zustand, Z-/X-Basis, +1/+100, Start/Pause, stabiler Pausenzähler, Zähler null, Projektion, vollständige Startwerte. Direktstart `python qubit_quantengatter.py` blieb mindestens fünf Sekunden geöffnet, keine Startfehler. Zehn echte Screenshots: alle drei Modi bei 1000×690, 1326×722 und 1600×900, plus klassisches korreliertes Paar. Alle einzeln visuell geprüft. Anfänglich im Kompaktfenster zu lange Titel gekürzt, globale Phaseninvarianz zusätzlich in der UI erläutert; vollständige Tests erneut erfolgreich.

Fachlich überprüft: normierte komplexe Zustände statt zweier gleichzeitig klassischer Bits, rein vs. gemischt, globale vs. relative Phase, unitäre Gatter, Born-Regel, lokale Reduktion und projektive Messung. Katzenbeispiel rein symbolisch. Keine native Windows-/Schul-PC-Prüfung, keine Tests realer Quantenhardware, keine HTML-Prüfung oder Veröffentlichung.

**Nächster Schritt:** Persönliche Prüfung und Python-Freigabe.

## Nach Überarbeitung vom 24.12.2026

- 928/928 unabhängige Modellprüfungen erneut bestanden (Modellkern unverändert).
- 59/59 aktuelle reale Tk-GUI-Prüfgruppen bestanden: sieben geführte Lernbeispiele, zusätzlich freie Erkundung; unabhängige Überprüfung der Sollwerte zu Z-/X-Messung, Gemisch, H², Z-Phasenwechsel, Verschränkung und klassischer Korrelation.
- Screenshots in drei PC-Fenstergrößen, zusätzlich unterschiedliche Lernbeispiele. Visuelle Nachkorrekturen: Hinweise unmittelbar oben statt am unteren Rand, kompakte Schaltflächen, separate Wahrscheinlichkeitsvorhersage und Messstatistik, eindeutige Bloch-Pole und lokale Reduktion. Nativer Windows-Test weiterhin offen.
