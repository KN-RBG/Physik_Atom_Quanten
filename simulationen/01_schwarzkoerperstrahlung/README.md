# QM01 – Hohlraumstrahlung und Planck

Python 3, NumPy, Matplotlib, Tkinter. Start: `python schwarzkoerperstrahlung.py`. Skript 1.1–1.2: temperaturabhängige Schwarzkörperstrahlung, Wien, Rayleigh-Jeans und Planck.

- T und optional T₂ variieren; Presets Raumtemperatur, glühend, Glühlampe, Sonne.
- Wahl zwischen Wellenlängen- und Frequenzdichte, Rayleigh-Jeans- und Wien-Näherung einblendbar, lineare/logarithmische Achsen. Sichtbarer Bereich 380–780 nm in beiden Koordinaten markiert.
- Markierte Spektralmaxima, separate Kurve der Maximalposition über T und der Gesamtausstrahlung M über T; sichtbarer Energieanteil und Verhältnis M₂/M₁. Startwerte setzt vollständig zurück.
- Die Simulation ist statisch, ohne erfundene zeitliche Temperaturentwicklung.

Modell: Bλ=2hc²/[λ⁵(exp(hc/(λkT))−1)], Bν=2hν³/[c²(exp(hν/(kT))−1)]. Die Dichten erfüllen Bλ=Bν c/λ²; per µm wird Bλ mit 10⁻⁶ multipliziert, per THz wird Bν mit 10¹² multipliziert. Daher sind die Maximumspositionen nicht einfach durch c/λ ineinander überführbar. λmax T=2,89777·10⁻³ m K, νmax/T=2,821439 k/h; M=π∫B dλ=σT⁴ (hemisphärische Ausstrahlung). Rayleigh-Jeans ist der Langwellen-/Niederfrequenzgrenzfall, Wien die kurzwellige/höherfrequente Näherung. Die numerische Berechnung verwendet stabile Exponentialform und Simpson-Quadratur für sichtbaren Energieanteil.

Idealer schwarzer Körper im thermischen Gleichgewicht; reale Emissionsgrade, Atmosphäre und Lampenspektren nicht modelliert. Presets repräsentative Temperaturen, keine realen Gerätewerte. Die Kurve des klassischen Gesetzes kann die lineare Achse verlassen (UV-Katastrophe); logarithmische Achsen veranschaulichen große Unterschiede. Keine Anwendung der Rayleigh-Jeans-Gesamtausstrahlung (divergiert).
