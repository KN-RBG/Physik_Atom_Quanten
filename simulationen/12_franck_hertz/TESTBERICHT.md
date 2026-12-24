# QM12 – Python-Testbericht, Überarbeitung der Kennlinie

SHA-256: c1b5aef3e64e542dbe94596fc0b491fcdf99d8ea7702c6d9735c3d7476d655af

**Physikalische Korrektur:** Ein Stoß findet nun nicht mehr sofort an der Anregungsschwelle statt. Bei ausreichender kinetischer Energie tritt er nach einer zufälligen freien Wegstrecke auf; jeder Anregungsstoß überträgt exakt 4,9 eV. Unterschiedliche Startenergien und Stoßorte erklären den verbleibenden Auffängerstrom in den Minima. Bei den Startparametern ergeben sich die vier Minima der Modellkennlinie bei ca. 5,85 / 10,80 / 15,70 / 20,60 V mit 0,28 / 1,02 / 1,64 / 2,10 µA. Das sind **Modellwerte, keine Messdaten**. Die Emissionshülle und die Weg-/Energieverteilungen sind bewusst didaktische Annahmen.

**2524/2524 Modellprüfungen** bestanden: Vergleich der Durchlassquote mit unabhängiger kontinuierlicher Monte-Carlo-Stoßweg-Simulation (160.000 Elektronen je Fall; maximale absolute Abweichung 0,004535), Gitterverfeinerung von 160 auf 640 Wegzellen (maximale Abweichung 0,001275), Stromgrenzen, Energieerhaltung, korrekte Anregungsschwelle, Gegenfeld-/Endenergiegrenzfälle, monotone Vakuumkennlinie, Abstand und Nichtnulligkeit der vier Hg-Minima. Simulation einzelner Elektronen verwendet kontinuierliche freie Stoßwege, die Kennlinie einen wahrscheinlichkeitserhaltenden diskreten Transport in Wegzellen. Der Anfangsenergiebereich ist glatt beta(2,2)-verteilt, die Integration an der Gegenfeldschwelle geteilt. Mit w=0 ergibt sich eine einzelne Startenergie; der Vakuumfall ist analytisch.

**27/27 echte Tk-GUI-Prüfungen**: Zahleneingaben mit Komma, NaN-Abweisung, Schieberegler, Hg/Vakuum, beide Kennlinien, virtuelle Messpunkte, Neuziehung, Start/Pause, stabiler Pausenzustand, Anfang, Spannungsscan, Reset, expliziter reflektierter Gegenfeldfall und keine Callback-Ausnahmen. Direktstart blieb 5 s ohne Startfehler geöffnet. Sieben tatsächliche Screenshots (Hg/Vakuum, 1000×690, 1326×722, 1600×900, plus Gegenfeldfall) visuell geprüft.

Keine reale Messkurve, keine kalibrierte Röhrenphysik (keine energieabhängigen Querschnitte, elastische Streuung, Raumladung oder Abhängigkeit von Temperatur/Druck), keine reale Gerätekonstruktion. Native Windows-/Schul-PC-Prüfung, HTML und offizielle Veröffentlichung ausstehend.

**Nächster Schritt:** Persönliche Prüfung und Python-Freigabe.
