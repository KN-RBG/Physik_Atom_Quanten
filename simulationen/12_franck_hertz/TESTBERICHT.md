# QM12 – Python-Testbericht, zweite Überarbeitung der Kennlinie (25.12.2026)

SHA-256: 34f79a3912ec0b0987e6273118cb784424a6337093e53a07a9d4f4397325483f

**Rückmeldung umgesetzt:** Die Modellkennlinie besitzt im dargestellten Spannungsbereich nun eine wachsende, raumladungsähnliche Emissionshülle ∝ U_eff^(3/2), statt bei größeren Spannungen künstlich nahe einem konstanten Strom zu sättigen. Die Stromwerte sind in nA dargestellt; 50 nA bei 25 V effektiver Beschleunigung ist eine rein illustrative Modellnormierung. Die bisherige physikalische Modellierung endlicher, zufälliger Stoßwege bleibt erhalten: Jeder Anregungsstoß überträgt exakt 4,9 eV. Unterschiedliche Startenergien und Stoßorte erklären den verbleibenden Auffängerstrom. Der geglättete Standardwert der Breite der Startenergieverteilung ist 1,5 eV. Über 0–28 V sind fünf Maxima, positive Minima und der letzte erneute Anstieg erkennbar. Der Hg-Dampf-Modus startet mit alleiniger Hg-Kennlinie, die Vergleichskurve im Vakuum bleibt zuschaltbar. Optional werden die tatsächlichen Spannungsabstände lokaler Maxima angezeigt (ΔU in V, nicht in eV).

Numerisch aus der Modellkennlinie bei Startwerten (nicht gemessen, Raster 0,05 V):

| Maximum U / V | I / nA | nachfolgendes Minimum U / V | I / nA | absolute Stromdifferenz / nA |
|---:|---:|---:|---:|---:|
| 4,30 | 2,79 | 5,50 | 0,73 | 2,06 |
| 9,20 | 9,95 | 10,45 | 4,47 | 5,48 |
| 14,10 | 19,65 | 15,40 | 11,23 | 8,42 |
| 19,00 | 31,35 | 20,30 | 20,66 | 10,69 |
| 23,90 | 44,75 | 25,20 | 32,55 | 12,20 |

Die vier Maxima-Abstände sind jeweils 4,90 V; bei 28 V steigt der Strom wieder auf 57,68 nA. Damit sind die qualitativ in der Unterrichtsvorlage geforderten wachsenden Maxima und Minima sowie größere absolute Oszillationshöhen erreicht. Die Vorlage wurde ausdrücklich nicht als kalibrierte Messkurve nachgefittet.

**2630/2630 Modellprüfungen** bestanden: Vergleich der Durchlassquote mit unabhängiger kontinuierlicher Monte-Carlo-Stoßweg-Simulation (160.000 Elektronen je Fall; maximale absolute Abweichung 0,004535), Gitterverfeinerung von 160 auf 640 Wegzellen (maximale Abweichung 0,001275), Stromgrenzen einschließlich 28 V, Energieerhaltung, korrekte Anregungsschwelle, Gegenfeld-/Endenergiegrenzfälle, monotone Vakuumkennlinie, Abstand und Nichtnulligkeit der fünf Hg-Minima, fünffache Maxima mit 4,9 V Abstand, wachsende Peak- und Talströme sowie wachsende absolute Differenzen, erneuter Anstieg, keine Maxima ohne Gegenfeld, Normierung der wachsenden Emissionshülle. Die Kennlinie verwendet wahrscheinlichkeitserhaltenden diskreten Transport in Wegzellen sowie eine an den Gegenfeldgrenzen geteilte Quadratur der beta(2,2)-Startenergiedichte. Die animierten Elektronen verwenden kontinuierliche freie Stoßwege. Bei w=0 ergibt sich eine einzelne Startenergie; der Vakuumfall ist analytisch.

**33/33 echte Tk-GUI-Prüfungen**: Zahleneingaben mit Komma, NaN-Abweisung, Schieberegler, Hg/Vakuum, beide Kennlinien, virtuelle Messpunkte, Neuziehung, Start/Pause, stabiler Pausenzustand, Anfang, Spannungsscan, Reset, Spannungsabstandsmarkierungen ein/aus, nA-Achse und 28 V-Grenze, expliziter reflektierter Gegenfeldfall und keine Callback-Ausnahmen. Direktstart blieb 5 s ohne Startfehler geöffnet. Acht tatsächliche Screenshots (Hg/Vakuum, 1000×690, 1326×722, 1600×900, plus Gegenfeld- und Vergleichsfall) visuell geprüft. Im kompakten Fenster war zunächst der Messpunktzähler abgeschnitten; nach Umbruchkorrektur vollständig sichtbare Auswertung und wiederholter vollständiger GUI-Test bestanden.

Keine reale Messkurve, keine kalibrierte Röhrenphysik (keine energieabhängigen Querschnitte, elastische Streuung, selbstkonsistente Raumladung oder Abhängigkeit von Temperatur/Druck), keine reale Gerätekonstruktion. Native Windows-/Schul-PC-Prüfung, HTML und offizielle Veröffentlichung ausstehend.

**Nächster Schritt:** Persönliche Prüfung und Python-Freigabe.
