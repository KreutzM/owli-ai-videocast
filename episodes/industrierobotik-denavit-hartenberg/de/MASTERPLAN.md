# MASTERPLAN · Denavit-Hartenberg verstehen

Epic #44 · #45–#52 · Fachfreigabe A und Demonstratorfreigabe B liegen vor. Vertonte Vorschau zur Abnahme C. [Draft-PR #55](https://github.com/KreutzM/owli-ai-videocast/pull/55)

- [Sprechertext](sprechertext.md) mit 1.970 Wörtern und [Regie für alle 18 Szenen](storyboard.md). Die 19:00-Zeitachse bleibt gültig.
- [Fachprüfung](fachpruefung.md), [lokale Rendernachweise](phase-a-review.md) und [Regie des 75-s-Demonstrators](demonstrator.md).
- Phase A bearbeitet #45 und liefert Nachweise für #46, #48–#51. Der 75-Sekunden-Demonstrator ist für #47 freigegeben. Die vollständige Vorschau hat Freigabe C erhalten. Die drei Restkorrekturen und die dokumentierte Full-HD-Abnahme betreffen #47–#52. Kein Issue durch diesen Entwurf abgeschlossen.

## Zielgruppe und Ergebnis
BSc Ingenieur-Informatik an der THM; Teil II der Reihe, aber mit kurzer eigenständiger Wiederholung. 19:00 Hauptfilm (15–20 min); freigegebenes Branding separat. Google Charon als Vorschlag, Full HD 30 fps, separate SRT. Ziel sind selbstständige Frame-Zuordnung, Tabellenableitung und überprüfbare FK, nicht Auswendiglernen.

| Zeit (Hauptfilm) | Kapitel | Lernziel |
|---|---|---|
| 00:00–00:45 | Motivation | Gelenkvektor → TCP-Pose |
| 00:45–02:15 | Bezugssysteme und R | Spalten als lokale Achsen im Referenzframe |
| 02:15–04:20 | Homogene Koordinaten | Punkt w=1, Richtung w=0, Blockmatrix |
| 04:20–06:30 | Komposition und Inverse | Richtige Reihenfolge und Rücktransformation |
| 06:30–08:50 | Klassische DH-Frames | Gemeinsame Normale und Sonderfälle |
| 08:50–11:30 | DH-Matrix | Vier Operationen, R/P, geschlossenes Produkt |
| 11:30–14:00 | 2R-Beispiel | Tabelle → A1 A2 → analytische Kontrolle |
| 14:00–17:25 | ABB IRB 2400 | Tabelle, Winkeloffset, Tool/TCP, unabhängige URDF-Prüfung |
| 17:25–18:35 | Fehler und Quiz | Eigenständige Plausibilitätskontrolle |
| 18:35–19:00 | Zusammenfassung | Vom Gelenk zur Pose |

## Verbindliche Konvention
Spaltenvektoren, rechtshändig, Meter/Radiant intern. T_ab überführt Koordinaten aus b nach a. Eine Frame-Konstruktion durch Rechtsmultiplikation relativer Transformationen ist von der Wirkung eines fertigen Produktes auf einen Spaltenvektor (rechter Faktor zuerst) zu unterscheiden. R-Spalten sind Achsen von b in a. Klassisch: z_(i−1) Gelenkachse i, x_i gemeinsame Normale; O_i auf z_i. Bei parallelen/koaxialen Achsen ist die Frame-Wahl nicht eindeutig, bei schneidenden Achsen a_i=0. Bei getrennten Achsen x_i vom alten zum neuen Fußpunkt wählen, sofern diese Orientierung zur dokumentierten Tabelle passt. Bei Schnitt x_i senkrecht zu beiden z-Achsen wählen. y_i=z_i×x_i; Vorzeichen jeweils auf die gewählten Achsen beziehen. Letzten Frame und Werkzeug separat festlegen. Drehgelenk theta variabel, Schubgelenk d variabel. Keine Vermischung mit modifizierter DH.

## Beispiele und Daten
- T_01 = Tx(1) Rz(90°), Punkt (1,0,0) → (1,1,0), Richtung → (0,1,0). Rz Tx vs. Tx Rz, Inverse.
- DH generisch: theta=35°, d=0,38 m, a=0,65 m, alpha=65°, wie Teil I; alle Zwischenframes aus den vier Faktoren.
- 2R: L=(1,0,7) m, q=(30°,60°), p=(sqrt(3)/2,1,2,0) m, Orientierung 90°. Geometrie und Rechnung gemeinsam darstellen.
- ABB: importiere IRB2400_DH aus robotics.py; theta=q+Offset. T_6,TCP=Rz(pi) Tz(0,12 m). Nullpose, A1=90° und nichttrivialer gültiger Gelenkvektor. Vergleich vollständiger Pose mit unabhängiger URDF-Rechnung. Keine reale Messgenauigkeit oder Sicherheitsprüfung behaupten.

## Design und Freigabe
Große mathematische Boards, Achsen x rot/y grün/z blau mit Textkennzeichnung, aktiver Faktor cyan, Maße amber, alter Frame gestrichelt. Vorher/Nachher gleichzeitig, Kamera an mathematischer Frage ausrichten. Reservierte untere 16 % für externe SRT. Inhaltlich motivierte Beats, Denkpausen; keine winzigen Matrizen. 75-s-Referenz vor Vollproduktion. Die produzierte Vorschau animiert analytische Frames und Matrizen, zeigt Rechenschritte auf Basis des gemeinsamen Lehrdatensatzes und nutzt das vorhandene ABB-CAD-Modell mit Framing- und Keyframe-Prüfung. Die gleiche Szenenuhr verbindet die Visualisierung mit den WhisperX-Wortankern. Keine Änderung der freigegebenen Teil-I-Medien.

## Quellen
- Lynch/Park, Modern Robotics (2017), Kapitel 3–4: https://modernrobotics.northwestern.edu/chapters/chapter3/
- Denavit/Hartenberg (1955), Journal of Applied Mechanics 22, 215–221: https://doi.org/10.1115/1.4011045
- Versioniertes ROS-Industrial-Modell: assets/models/abb-irb2400/README.md (Apache 2.0).

Fachtext, Timing und Storyboard aus Phase A wurden am 2. Dezember 2026 im Produktionschat freigegeben. Der Demonstrator (B) und die Generierung mit Google Charon sind freigegeben. Die vollständige vertonte Vorschau (C) ist mit drei gezielten Nacharbeiten freigegeben. Der Full-HD-Hauptfilm und die separate SRT erhalten am 3. Dezember 2026 Freigabe D. Das bytegleiche Master-Paar liegt im lokalen Master-Verzeichnis. Branding, Förderzuordnung und Publikation werden separat bestätigt. [Produktionsprüfung](produktion-review.md) · [Visuelle Endprüfung](final-visual-review.md)
