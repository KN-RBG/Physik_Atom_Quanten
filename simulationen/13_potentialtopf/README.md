# QM13 – Unendlich hoher Potentialtopf

Python 3, NumPy, Matplotlib, Tkinter; Start: `python potentialtopf.py`. Skript 1.13: lineares Potentialtopfmodell, Eigenfunktionen und diskrete Energien.

- Topfbreite L und Zustand n₁ wählen. Im Modus Superposition zweiten Zustand n₂, dessen Wahrscheinlichkeitsgewicht p und relative Phase einstellen. Verschiedene n sind sichergestellt.
- Real- und Imaginärteil der normierten Wellenfunktion sowie Ortswahrscheinlichkeitsdichte. Eine schattierte Fläche entspricht der Messwahrscheinlichkeit im frei einstellbaren Intervall (Grenzen in Prozent von L). Energieeigenwerte und Energie-Messwahrscheinlichkeiten bzw. Erwartungswert separat.
- Zeitfortschritt und Tempo, Start/Pause, Anfang und Startwerte. Bei Eigenzustand entspricht 100 % einer globalen Phasenperiode h/Eₙ; Dichte bleibt konstant. Bei Superposition ist 100 % die Schwebungs-/relative Phasenperiode h/|E₂−E₁|; Dichte wiederholt sich, Real-/Imaginärteil müssen nicht wieder gleich sein. Tempo 1 bedeutet ca. 4 s pro dargestellter Periode, nicht tatsächliche physikalische Sekunden. Änderungen von L, n, Gewicht oder Anfangsphase setzen die Zeit zurück.

Eigenfunktionen ψₙ(x)=√(2/L) sin(nπx/L), 0<x<L, sonst null. L und x in nm; ψ in nm⁻¹/², |ψ|² in nm⁻¹. Eₙ=h²n²/(8mₑL²). Normierte Superposition √(1−p)ψₙ₁ exp(−iE₁t/ħ)+√p exp(iφ)ψₙ₂ exp(−iE₂t/ħ). Energie-Messwahrscheinlichkeiten 1−p und p, Erwartungswert (1−p)E₁+pE₂. Das Intervallintegral der Dichte wird analytisch aus Sinusüberlappungen berechnet. Normierung exakt 1. Keine klassische Bahn, kein beobachteter Teilchenort zwischen Messungen, keine willkürliche Energiewertänderung durch Ortswahrscheinlichkeit.

Grenzen: eindimensionaler unendlich hoher Kasten, ausschließlich Elektron, n=1…8, ohne Spin/Wechselwirkungen oder reale Atomspektren; kein Modell endlicher Barrieren oder Tunneleffekt.
