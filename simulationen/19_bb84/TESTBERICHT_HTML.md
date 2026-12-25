# Testbericht QM19 – HTML (25.12.2026)

- Freigegebene Python SHA256: 2526857193b9ff3477f6ce28a014f9c15816d7161e7b42898a4e4f52ff224f21
- HTML SHA256: 4b33e364c270f96c128fbb73dcc91919868b0b738cef8f5a07197ad7f99cf99a

## Tatsächlich durchgeführt

111/111 Prüfgruppen in Chromium bei direkter file://-Öffnung offline. 8 Born-Projektionen gegen die freigegebene Python-Version und unabhängige Näherungs-/Grenzwerte (gleich deterministisch, verschieden 50 %); 9 erwartete Basisabgleichfälle; vier reproduzierbare Stichproben mit je 200.000 Ereignissen (Eve 0, 25, 50, 100 %, QBER in statistischer Toleranz f/4; ohne Eve Fehlerzahl 0); 8 feste Bit-/Basenkombinationen mit je 10.000 Ereignissen; 100.000 Ereignisse zur unabhängigen Stichprobenprüfung ohne Zurücklegen. 400 identische Python-Modellereignisse und eine gemeinsame Stichprobe weisen in JS/Python gleiche Statistik und QBER auf. Leere Daten korrekt undefiniert.

Echte Browserinteraktionen: feste und zufällige Bit-/Basenwahl, einzelne Photonen und Serien, Basisgleichheit/-verschiedenheit, Stichprobe und Löschung/Zurücksetzung, Änderung von Eve/Bit-/Basenwahl löscht Daten, neue Photonen löschen vorherige Stichprobe, 100 % Eve statistisch, Start/Pause/Tempo, Direkteingaben/Slider, ungültige Werte, Obergrenze 50.000 Ereignisse. Vier Bildschirmkonfigurationen (1024×768, 1366×768, 1920×1080 je DPR 1; 1366×768 DPR 2), 16 Screenshots bei leerem Modell, gleichen/verschiedenen Basen und Eve. Keine abgeschnittenen Steuerfelder/Tabelle; Canvas-Pixelgröße und Transformation geprüft. Wertbeschriftung bei 100 % nach visueller Prüfung von Erwartungslinie abgesetzt; alle Prüfungen erneut durchgeführt. Keine JavaScript-Fehler, keine externen HTTP(S)-Anfragen.

## Grenzen

Nur Unterrichtsmodell, kein realer Schlüsselaustausch oder Sicherheitsversprechen; anderer Zufallszahlengenerator als Python, statistische statt identische Einzelereignisse. Native Windows-Tests nicht verfügbar. HTML-Freigabe/Veröffentlichung offen.

Reproduzierbar: `CHROMIUM=/pfad/zu/chromium python tests/test_QM19_HTML.py` (Python/NumPy/Matplotlib/Playwright). Prüfprotokoll und Screenshots unter tests/.
