# Testbericht QM16 – Python

Stand 25.12.2026: Die Nutzer-Rückmeldung zur Verwechslung von Ordnungszahl und H-Atom wurde durch eine explizite Modellwahl umgesetzt. Beide Modelle besitzen eigene Bedienfelder und jeweils zwei passende Diagramme. Die Wahl der Ordnungszahl wirkt niemals auf Wasserstoff-Übergänge (Z = 1). Die Parameter beider Modelle bleiben beim Umschalten getrennt erhalten; eine laufende Animation wird dabei gestoppt. Startwerte setzt Parameter zurück, ohne das gewählte Modell zu wechseln. Die bestehende Aufbaufolge von unten nach oben und Cr/Cu-Ausnahmen blieben unverändert.

## Durchgeführte Tests

- **36/36 Elemente, 288/288 Unterschalen, 3025/3025 Zustandskombinationen; 1/1 ungültige Kombination:** unabhängiger tabellarischer Vergleich der Elektronenkonfigurationen, Pauli/Hund/Cr/Cu, unabhängiger Vergleich von Wasserstoff-Energiedifferenzen und E1-Auswahlregeln für n ≤ 5.
- **61/61 tatsächliche Tk-GUI-Prüfgruppen** in Linux/Xvfb: beide Modellwahlschalter, ausschließlich zur aktiven Modellwahl passende Bedienelemente/Plots, drei PC-Fenstergrößen pro Modell (1000×660, 1336×738, 1600×900), Aufbaufolge und Animation von unten nach oben, Cr/Cu, Slider und Dezimalkomma, Modellwechsel während Animation, getrennte Modellparameter, H-Energieniveaus explizit Z=1 auch bei Elementwahl Z=36, Emission, verbotener E1-Übergang ohne Pfeil, Begrenzung abhängiger Quantenzahlen, Anfang, Start/Pause, Startwerte und keine Callback-Fehler.
- **1/1 tatsächlicher Direktstart** als .py: Prozess mit GUI nach 6 Sekunden noch lauffähig.
- **9 verschiedene Screenshots** (beide Modelle in drei Größen, Chrom, Kupfer und verbotener Übergang) visuell geprüft. Kurze Überschrift „Grundzustand des Atoms“ beseitigt das zunächst beobachtete Abschneiden im 1000-Pixel-Fenster; nach Korrektur kompletter Testlauf wiederholt. Keine abgeschnittenen Steuerfelder/Titel oder überlappenden Legenden in den geprüften Ansichten. Die bisherigen drei allgemeinen PNG-Dateinamen enthalten die neue Elemente-Ansicht und entsprechen den drei Elements-Screenshots.
- Python SHA256: f4228ab9cc1ae2efe8a0277ac01b34f3e6e0c90f56dce86f30a4460db868d0b1.
- Reproduzierbar: `python tests/test_reference.py`, unter Linux `bash tests/run_gui_tests.sh`; Logs und PNG unter tests/.

## Modellgrenzen und offene Tests

Neutrale Atome Z ≤ 36, idealisierte Grundzustandsbesetzung, keine realen Energien der Mehrelektronenatome; Wasserstoff nichtrelativistisch, Feinstruktur, Hyperfeinstruktur, Übergangsraten und Ionisationsspektrum nicht enthalten. Die Niveaudarstellung ist ein Modell, der Pfeil keine Elektronenbahn. Native Windows-Tests nicht verfügbar. HTML-Umsetzung und Veröffentlichung noch nicht erfolgt; persönliche Python-Freigabe offen.
