# QM10 – Korrelation, Verschränkung und Bell
Persönlich freigegebene Python-Version, Skript 1.9. `python quantenkorrelation.py` (Tkinter/NumPy/Matplotlib/Pillow). Fünf Modi: unabhängige und vorab gleich korrelierte Münzen, verschränkter Zustand |Φ+⟩ mit frei wählbaren linearen Analysatoren, CHSH mit lokaler deterministischer Beispielstrategie (gemeinsames zufälliges Vorzeichen) und Quantenmodell. Die Zufallsstichprobe kann neu erzeugt und progressiv abgespielt werden. Korrelationskoeffizient E=cos(2(α−β)), lokale Marginalen 1/2. CHSH-Konvention S=E00−E01+E10+E11, α0=0°, α1=45°, β0=22,5°, β1=67,5°. Lokale Grenze 2, Quanten-Sollwert 2√2. Beide Analysatoreinstellungen werden pro Ereignis unabhängig und gleichverteilt gezogen; Kombinationen ohne Treffer ergeben keinen CHSH-Messwert. Die gemeinsamen Quantenwahrscheinlichkeiten werden als Verteilung simuliert, nicht als klassische versteckte Bahnen. Keine reale Bell-Messung, Detektoren ideal, keine Verluste/Schlupflöcher; kein schneller-als-Licht-Signal.

## Lernweg (überarbeitet nach persönlicher Rückmeldung)

1. **Unabhängige Münzen:** alle vier Paare gleich häufig, E ≈ 0.
2. **Vorab gleich festgelegte Münzen:** beide Seiten einzeln zufällig, aber die Ergebnisse gleich (E = 1). Ein gemeinsames klassisches Merkmal genügt dazu.
3. **Verschränkte Photonen:** über die Schnellwahl 0°/45°/90° die Analysatoren A/B einstellen. Die Korrelation durchläuft +1, 0, −1. Die gestrichelte Vergleichskurve zeigt das klassische Münzmodell aus Schritt 2; jeweils 50 % lokaler Anteil + bleibt unverändert. Dieses eine klassische Modell ist noch kein allgemeiner Bell-Beweis.
4. **Lokales Bell-Beispiel:** dieselbe vorab festgelegte Antwort bei allen vier unabhängig gewählten Einstellungen liefert |S| = 2.
5. **Quantenmodell:** dieselben Einstellungen führen für verschränkte Photonen im Mittel zu |S| = 2√2. Die vier E-Werte und der aktuelle Betrag |S| sind im Diagramm ablesbar; lokale Statistik allein ist zufällig, kein Nachrichtentransport.

Die nummerierten Schritte sind per Auswahlliste und Vor-/Zurück-Schaltflächen erreichbar; klare Hinweise, Vergleichsdiagramme und Winkel-Schnellwahltasten sind direkt im Fenster enthalten. Bei Münzen ist die Korrelation selbst als Balken dargestellt (Winkel haben keine Bedeutung). Physikalischer Modellkern unverändert.

Persönliche Veröffentlichungsfreigabe und offizielle Veröffentlichung am 25.12.2026. [HTML im Browser öffnen](https://kn-rbg.github.io/Physik_Atom_Quanten/simulationen/10_quantenkorrelation/simulation.html) · [Zentrales Simulationsportal](https://kn-rbg.github.io/Physik_Simulationen/).
