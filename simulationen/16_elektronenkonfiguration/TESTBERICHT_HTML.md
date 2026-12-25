# Testbericht QM16 – HTML (25.12.2026)

- Freigegebene Python SHA256: f4228ab9cc1ae2efe8a0277ac01b34f3e6e0c90f56dce86f30a4460db868d0b1
- HTML SHA256: 690dbca603e1a612d3fbfa6db22b856087180f302c70ec952687f48c0639aa1b

## Durchgeführte Modell-, Funktions- und Grafikprüfung

113/113 Prüfgruppen in Chromium bei direkter file://-Öffnung offline. 36 Elektronenkonfigurationen, 288 Orbitalbesetzungen (Hund/Pauli), 3025 Wasserstoff-Übergangskombinationen und 1 ungültige Kombination gegen die freigegebene Python-Version und unabhängige Referenzformeln bzw. tabellierte Besetzungsgrenzen.

Echte Browserinteraktionen in beiden getrennten Modi: Ordnungszahl nur im Elementemodell; Quantenzahlen nur bei H; Cr/Cu; Dezimalkomma; synchronisierte Slider und Direkteingaben; abhängige Grenzen; Anfang/Start/Pause/Reset; Modellwechsel stoppt Animation, getrennte Einstellungen bleiben erhalten; H ausdrücklich Z = 1 auch bei zuvor gewähltem Krypton Z = 36; erlaubte Emission und verbotener Übergang. 

1024×768, 1366×768, 1920×1080 je DPR 1; 1366×768 DPR 2. Zwei Modelle und Sonderfälle jeweils per Screenshot und Layoutprüfung (16 Screenshots); Canvas-Auflösung und Transform geprüft. Zunächst überlappende lange Quantenzahlbeschriftungen bei kleinen Fenstern durch zweizeilige Steuerung behoben, komplett erneut getestet. Keine JavaScript-Fehler, keine externen HTTP(S)-Anfragen.

## Grenzen

Nichtrelativistisches H-Modell, keine Mehrelektronenenergien, Feinstruktur, Hyperfeinstruktur oder Übergangsraten. Native Windows-Prüfung nicht verfügbar. HTML-Freigabe/Veröffentlichung offen.

Reproduzierbar: `CHROMIUM=/pfad/zu/chromium python tests/test_QM16_HTML.py` (Python/NumPy/Matplotlib/Playwright). Prüfprotokoll und Screenshots unter tests/.
