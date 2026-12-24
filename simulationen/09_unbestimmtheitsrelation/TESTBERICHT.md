# Prüfbericht QM09 – überarbeitete Python-Version

30/30 unabhängig geprüfte Parametergruppen: Gauß-Normierung, Orts-/Impulsvarianz, Faltungsphase, FFT-Vergleich (erweitertes räumliches Gitter 32768 Punkte), ideal rechteckiger Einzelspalt mit Nullstellen und divergierender abgeschnittener Varianz. Die numerische Modellphysik blieb unverändert. 

20/20 tatsächliche Tk-GUI-Gruppen, 1/1 direkter Start. Screenshots 1000×660, 1366×768, 1920×1080; insbesondere Rechteckspalt bei 0,15 und 0,3 nm, sichtbare Blenden, Öffnungsbreite, herausgearbeitete abrupte Kanten, verständliche Erläuterung der divergierenden Impulsstandardabweichung. Nach visueller Prüfung kompakten Spaltmodus vergrößert, abgeschnittene Textzeile gekürzt, Achsenpräzision um eine Stelle erhöht und Diagrammabstände angepasst; vollständiger GUI-Retest bestanden. Testprogramme und Logs unter tests/. Keine Windows- oder HTML-Prüfung. Das Modell besitzt ideale Zustände; die FFT des ideal rechteckigen Spalts ist durch endliches numerisches Gitter abgeschnitten.

Python SHA256: 94076c7941adff6ecb2ee48bb6d86d831fbbfe6d8e038e7d702dec9fef383fac.
