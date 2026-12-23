# QM08 – Testbericht

**Fachmodell:** Zwei komplexe Amplituden, ideal symmetrischer verlustfreier Strahlteiler B = [[1,i],[i,1]]/√2, zweiter B† (Phasenkonvention inklusive Spiegel), freie relative Phase. Absorber als Projektion auf die verbleibenden Amplituden; fehlende Norm als Absorptionswahrscheinlichkeit. Die Born-Regel liefert A/B bzw. Absorption, Summe 1. Bei beiden offenen Wegen P_A=cos²(φ/2), P_B=sin²(φ/2). Ohne T2 getrennte Ausgänge. Genau ein Absorber bei T2: 25/25/50 %. Wechselwirkungsfreier Nachweis am kalibrierten Dunkelport nur unter idealen Bedingungen; bei allgemeiner Phase ist B nicht von sich aus ein Absorberzeuge. Keine vorbestimmte klassische Trajektorie und keine reale Explosivstoff-/Versuchsaufbau-Anleitung; ausschließlich abstrakter idealer Absorber.

**Tatsächlich geprüft:** 6/6 interne Modelltests. 2/2 unabhängige Referenzgruppen: 2888 skalare Wahrscheinlichkeitsfälle, maximale Abweichung 2,2204 · 10⁻¹⁶; 100000 Zufallsereignisse mit 25/25/50 %-Referenz. Tatsächlicher __main__-Direktstart mit sichtbarem Tk-Fenster erfolgreich. 20/20 echte GUI-Prüfgruppen: Phase, Kalibrierung, Einzel-/100-/Serienereignisse und Pause, Absorber in beiden Wegen einzeln oder zusammen, T2 entfernt, Statistik löschen, Rate, ungültige Werte, Reset. Sechs echte Screenshots in 1000×645, 1320×716, 1800×950; repräsentativ visuell geprüft. Keine Callback-Ausnahmen.

**Modellgrenzen:** ideale Strahlteiler/Spiegel und Absorber, keine realen Phasenschwankungen, Verluste oder Effizienz. Zustand/Amplitude vor Messung, Zufallsereignis danach; keine Klassik-Trajektorie. Windows-PC-Test steht aus.

SHA-256 `3fb77a3e75c134be45cabb77965de25e7f642fde3da4667aa8bb9533d4dcd892`. Tests und Logs im Ordner tests/.

**Empfohlener nächster Schritt:** Persönliche Python-Prüfung.
