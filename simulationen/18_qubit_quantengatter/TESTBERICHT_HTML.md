# QM18 – HTML-Prüfung

Python-SHA256: `57fba75b09b63f056866acfef769821d7a66337e9b3850850e48fbff839a752a`.
HTML-SHA256: `f1f4295c140f52b37b7610612bb8ece33185022fd069a3588ee269c47ee175b0`.

**1387/1387 tatsächliche Prüfgruppen** in Offline-Chromium bestanden. 400 JS/Python-Präparationsvergleiche (komplexe Zustände/Dichteoperatoren, Born-Wahrscheinlichkeiten beider Messbasen und Blochvektoren; maximale absolute Dichteoperator-Abweichung 4,88 · 10⁻¹⁶), 400 unabhängige analytische Norm-/Spur-/Bloch-/Born-/Reinheitsprüfungen, 520 Gatter-Zielvergleiche mit Python für reine/gemischte ein- und zweiqubitige Zustände, beide Zielqubits, CNOT sowie zwölf deterministische Projektionen aller Basiszustände beider Dimensionen und Basen. Eine unabhängige Born-Stichprobe von 60.000 Ereignissen stimmt innerhalb der statistischen Toleranz mit den theoretischen Wahrscheinlichkeiten überein.

Reale Browserprüfungen: sämtliche sieben Lernbeispiele plus freie Auswahl, Winkel-/Ratenregler und Zahleneingabe, NaN-Abweisung, klassisches Gemisch, Gatter und Zielqubit, Bell- und klassisch korreliertes Paar, H zweimal, Z in X-Basis, symbolische Katze, sichere 100+1 Messungen, Kollaps, Animation/Pause, Zähler und vollständiger Reset. 1024×768, 1366×768 bei DPR 1/1,25/1,5/2, 1920×1080; 13 echte Screenshots, Layout/Canvasauflösung geprüft, kompakte Bell-Ansicht und Standard-Lernbeispiel visuell kontrolliert. Keine JS-Ausnahmen/externen Anfragen.

Grenze: keine native Windows-Prüfung, keine echte Quantenhardware, unterschiedliche Zufallsgeneratoren (identische physikalische Verteilungen).

Tests: `CHROMIUM_PATH=/pfad/zu/chromium python tests/test_HTML.py`; Protokoll und strukturierte Ergebnisse unter tests/.
