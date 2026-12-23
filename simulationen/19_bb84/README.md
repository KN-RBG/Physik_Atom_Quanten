# QM19 – BB84-Quantenkryptografie

Rein didaktisches, lokales Modell. Python 3, NumPy, Matplotlib, Tkinter; Start: `python bb84.py`. Bezug: Skript 1.18, Grundprinzip BB84.

- Alice wählt das Bit und die Basis Z (+)/X (×) oder lässt beide zufällig wählen. Z: Bit 0/1 bei 0°/90°, X: Bit 0/1 bei 45°/135°. Bob wählt unabhängig seine Messbasis (oder fest).
- Ein Photon, +100/+1000 oder Start/Pause erzeugen unabhängige virtuelle Durchgänge. Das Bild zeigt die Polarisationen des letzten Durchgangs; die Tabelle zeigt die letzten zwölf und welche Basen übereinstimmen.
- Eve fängt optional frei wählbaren Anteil ab, wählt eine zufällige Basis, misst projektiv und sendet den gemessenen Zustand neu (idealisiertes Intercept-Resend). Kein Abfangen ist der fehlerfreie Grenzfall.
- Basisabgleich: nur gleiche Basen behalten, verschiedene verwerfen. Balken zeigen Anteil gleicher Basen, wahre Modell-QBER (dem Modellbeobachter bekannt) und QBER der offen gelegten Zufallsstichprobe. Gestrichelte Linien sind theoretische Erwartungen.
- „Stichprobe offenlegen“ wählt zufällig ohne Zurücklegen aus den übereinstimmenden Basen; offengelegte Bits werden nicht behalten. Neue Photonen machen die bisherige Stichprobe ungültig. Änderung von Eve/Basis/Bit startet neue Kohorte, unveränderte Eingabewerte löschen nichts. Daten löschen und Startwerte erlauben Neustart. Bis zu 50000 Ereignisse.

Born-Regel p=cos²(Δα). Gleiche Basis ergibt sicher das gesendete Bit, verschiedene Basis ergibt gleichverteilte Bits. Bei unabhängigen zufälligen Basen stimmen im Erwartungswert 50 % überein. Ohne Eve ist die QBER in den übereinstimmenden Basen 0 %. Eve trifft im Erwartungswert in 50 % der abgefangenen Durchgänge die falsche Basis, dann hat Bob in der ursprünglichen Basis zu 50 % das falsche Bit. Also idealisierte QBER = f_Eve/4, bei vollständigem Abfangen 25 %. Zufallsstichproben schwanken; leere Stichproben haben keine definierte Fehlerquote. Feste gegensätzliche Basen führen zu keinem behaltenen Bit.

Keine echte Schlüsselgenerierung für reale Kryptografie, kein Netzwerk oder Hardware, keine Authentisierung, Fehlerkorrektur, Privacy Amplification, Sicherheitseinschätzung oder andere Angriffsmodelle. Modellbeobachter sieht alle simulierten Werte, nicht so in einem echten Protokoll. Kein Einsatz für reale Kommunikation; NumPy-Zufallszahlen dienen nur der Statistik im Unterricht.
