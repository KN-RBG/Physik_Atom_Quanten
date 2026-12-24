# QM18 – Qubit, Schrödingers Katze und Quantengatter

Kursstufe, JG1/JG2. Skript §1.8 (S. 1-78, symbolische Deutung von Superposition) sowie §1.18, Arbeitsblatt „Grundlagen Quantencomputer“, S. 1-134 ff. Eigenständiges didaktisches Modell ohne Quantencomputer-Hardware. Schrödingers Katze ausschließlich als symbolische Zustandsbezeichnungen A und B, ohne reale Versuchsvorrichtung oder Schädigungsmechanismus.

Start: `python qubit_quantengatter.py` (Python 3, NumPy, Matplotlib, Tkinter, Pillow). Offline. Auswahl 1 Qubit/Katze (Symbol)/2 Qubits. Parameter θ, φ, γ über Regler oder Zahleneingabe. θ und φ definieren Bloch-Kugelwinkel, γ die globale Phase. Änderungen an Präparationsparametern (einschließlich Gemisch-Checkbox) stellen den Ausgangszustand erneut her und löschen den bisherigen Gatterverlauf/Messzähler. „Präparieren“ wiederholt diese Einstellung. Gatter werden jeweils sofort in Reihenfolge auf den aktuellen Zustand angewandt. Bei 2 Qubits ist für Einzelgatter das Zielqubit wählbar.

- X vertauscht |0⟩ und |1⟩; Z ändert das Vorzeichen von |1⟩; H (Hadamard) bildet Z- auf X-Eigenzustände ab bzw. umgekehrt; S multipliziert |1⟩ mit i (relative Phase π/2). CNOT: erstes Qubit ist Kontrolle, zweites Ziel; Basisfolge 00, 01, 10, 11.
- „Bell-Zustand“ präpariert |00⟩, wendet H auf Qubit 1 an und danach CNOT. „Klass. Paar“ erzeugt dagegen ein statistisches 00/11-Gemisch. Beide haben gleiche Z-Verteilung; X zeigt die unterschiedliche Kohärenz. In der 2-Qubit-Ansicht wird die **reduzierte** Blochkugel von Qubit 1 dargestellt; ein lokaler Vektor der Länge null bei Bell bedeutet nicht globales Gemisch.
- Z-/X-Basis wählen; „1 Messung“/„100 Mess.“ und Start/Pause erzeugen unabhängige Messungen aus jeweils gleicher **neu präparierter** und mit derselben Gatterfolge verarbeiteter Zustandsverteilung (keine Wiederholung an demselben bereits kollabierten Qubit). Rot markiert zuletzt beobachtetes Ergebnis. Tempo als Messungen/s; Zähler null leert nur die Messstatistik. „Kollaps“ dagegen führt eine einzelne idealisierte projektive Messung aus und verwendet anschließend den kollabierten Ergebniszustand; der Zähler wird zurückgesetzt. Bei zwei Qubits werden beide in der ausgewählten gemeinsamen Basis gemessen. Startwerte setzen sämtliche Einstellungen zurück.
- Die Präparationsfelder zeigen die gewählte Ausgangspräparation, nicht automatisch rückberechnete Winkel nach angewandten Gattern. Der aktuelle Zustand erscheint im Zustandsblock bzw. in der Blochkugel; bei Gemischen keine gemeinsamen komplexen α/β.

## Modell

Reiner Zustand |ψ⟩ = exp(iγ)[cos(θ/2)|0⟩ + exp(iφ) sin(θ/2)|1⟩]. Norm |α|²+|β|²=1 (Skript-S. 1-134, |α+β|² ist als Normierungsformel nicht korrekt). Die globale Phase beeinflusst die Dichtematrix ρ=|ψ⟩⟨ψ| und alle Messwahrscheinlichkeiten nicht, die relative Phase dagegen kann die X-Verteilung verändern. Das statistische Gemisch wird durch Entfernen der off-diagonalen Einträge der Präparationsmatrix erzeugt. Ein Qubit ist kein gleichzeitiges Vorhandensein zweier klassischer Bits; Messung liefert einen der Basiswerte gemäß Born-Regel. Bei 2 Qubits Ausgangspräparation |ψ⟩⊗|0⟩ (oder entsprechendes Gemisch). Ideale Gatter wirken durch UρU† (und U|ψ⟩). Z-Messung: Diagonale von ρ; X-Messung: Diagonale HρH†, bei zwei Qubits H⊗H. Bloch-Vektor r=(Tr(ρX),Tr(ρY),Tr(ρZ)); Orthogonalprojektion einer Kugel mit fester Ansicht. Reinheit Tr(ρ²). Keine reale Dekohärenzzeit, Hardwarefehler oder Katzenmechanik.

Prüfung: `python tests/test_model.py`, unter Linux im Workspace `bash tests/run_gui_tests.sh`. Bericht siehe TESTBERICHT.md.

## Lernweg (überarbeitet nach persönlicher Rückmeldung)

Die Auswahlliste oberhalb der Bedienfelder lädt sieben didaktische Beispiele mit jeweils passenden Startbedingungen. Die Hinweise direkt über den Diagrammen nennen die nächsten Schritte und den Erkenntnisgewinn.

1. **Superposition:** |+⟩ in Z messen (0/1 zufällig), dann in X (sicher +).
2. **Klassisches Gemisch:** dieselben Z-Häufigkeiten, aber X bleibt 50:50.
3. **Hadamard zweimal:** aus |0⟩ entsteht durch H ein |+⟩; ein zweites H führt nach |0⟩ zurück.
4. **Relative Phase:** Z verwandelt |+⟩ in |−⟩; in X ändert sich das Ergebnis. Globale Phase bleibt unbeobachtbar.
5. **Verschränktes Paar:** nur 00/11 in Z und ++/−− in X.
6. **Klassisch korreliertes Paar:** nur 00/11 in Z, alle vier Ergebnisse in X.
7. **Katze:** symbolischer Vergleich mit zwei Alternativen A/B, ohne reales Tierexperiment.

Die freie Erkundung erlaubt weiterhin alle bisherigen Präparationen, Gatter und Messungen. Die Blochkugel zeigt die Eigenzustände 0/1 sowie +/− an den entsprechenden Polen; im Paarmodus ausdrücklich den lokalen Zustand von Qubit 1. Die Vorhersage für beide Basen und die Statistik der ausgewählten Basis werden getrennt dargestellt. Gatter und Projektionsmessung werden in der Anleitung erläutert. Bereits vorhandener physikalischer Modellkern unverändert.
