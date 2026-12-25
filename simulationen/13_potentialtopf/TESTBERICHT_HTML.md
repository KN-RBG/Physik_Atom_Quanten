# Testbericht QM13 – HTML (25.12.2026)

- Freigegebene Python SHA256: bf5d9e73ec34c14fa2149ebc0752963b92bc608ef529dd9d06aa09f6eb61805b
- HTML SHA256: edc38667b6468f2b78b6785b47158e6713797b14654305b57f4c3205c314fcf2

## Tatsächlich durchgeführt

99/99 Prüfgruppen in Chromium bei direkter file://-Öffnung offline. 32 Energie-Sollwerte gegen freigegebene Python-Funktion und unabhängige Formel; 486 Intervallwahrscheinlichkeiten gegen Python und unabhängige numerische Integration (4.001 Stützstellen); 864 komplexe Wellenfunktionsfälle inklusive Randwerte, Eigenzustand und Superposition gegen die freigegebene Python-Version.

Echte Browserinteraktionen: synchronisierte Eingabe/Slider, Dezimalkomma, ungültige und außerhalb liegende Werte, verschiedene diskrete Zustände, Eigenwertlauf/Neustart/Pause/Anfang, Zeitverlaufsoption/Imaginärteil, Superposition, Intervallbegrenzung, Zeitentwicklung und Reset. Vier Bildschirmkonfigurationen (1024×768, 1366×768, 1920×1080 je DPR 1; 1366×768 DPR 2), keine abgeschnittenen Steuerfelder, Canvas-Pixelgröße und Transformation geprüft. 12 Screenshots. Nach visueller Achsenabstandskorrektur vollständig erneut getestet. Keine JavaScript-Fehler, keine externen HTTP(S)-Anfragen.

## Grenzen

Keine native Windows-Prüfung; persönliche HTML-Freigabe offen. Unendlich hoher idealer eindimensionaler Potentialtopf; kein endlich hoher Topf und keine klassische Teilchenbahn. Eigenwertlauf ist didaktische Sequenz und kein realer Übergang.

Reproduzierbar: `CHROMIUM=/pfad/zu/chromium python tests/test_QM13_HTML.py` (Python/NumPy/Matplotlib/Playwright). Prüfprotokoll und Screenshots unter tests/.
