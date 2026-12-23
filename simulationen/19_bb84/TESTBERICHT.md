# QM19 – Python-Prüfbericht

6/6 unabhängige Modelltestgruppen bestanden: 8 Born-/Basis-Kombinationen gegen Vektorprojektion; 150000 Ereignisse ohne Eve (keine Fehler in gleichen Basen); vier Abfanganteile mit je 200000 Ereignissen (QBER f/4, Abfangrate); acht feste Basis-/Bit-Kombinationen mit je 10000 Ereignissen (gleiche Basis fehlerfrei, ungleiche verworfen); 100000-Ereignis-Stichprobe ohne Zurücklegen, ausschließlich passende Basen, erwartete QBER; neun Sollwerte für Basenabgleich und exakte QBER-Herleitung. Festes Test-Seed zur Reproduzierbarkeit.

49/49 tatsächliche Tk-GUI-Prüfungen bei 1000×690/1336×738/1600×900, inklusive feste Bit-/Basisauswahl, einzelnes deterministisches Photon, ungleiche Basis, 100/1000 Ereignisse, Dezimalkomma, ungültige Eingabe und Begrenzung, synchronisierter Regler, Offenlegung passender Stichprobe, Ungültigmachen bei neuen Photonen, Start/Pause, Daten löschen, Startwerte; keine Tk-Callbackfehler. 1/1 separater Direktstart ohne Fehler. 10 echte Screenshots visuell geprüft. Erste Prüfrunde zeigte ungewolltes Löschen der Daten beim Fokuswechsel eines unveränderten Eve-Werts; behoben, Stichprobenprüfung verschärft, Tabellenlayout/Knöpfe korrigiert, gesamte Suite wiederholt.

Python SHA256 2526857193b9ff3477f6ce28a014f9c15816d7161e7b42898a4e4f52ff224f21. Prüfprogramme und Protokolle tests/. Ausschließlich didaktisches lokales Modell, keine reale Sicherheits- oder Hardwareprüfung und keine HTML-/Windows-Prüfung. Modellgrenzen siehe README.

Empfohlener nächster Schritt: persönliche Python-Prüfung.
