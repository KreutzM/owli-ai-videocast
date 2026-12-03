# Storyboard · Fachentwurf zur Freigabe A

Alle Zeiten gelten für den 19:00 langen Hauptfilm. Die Szenengrenzen entsprechen `episode.json`. Zeiten innerhalb der Szenen sind Regieanker und werden mit der tatsächlichen Aufnahme an den Wortankern ausgerichtet. Den Schluss der Szenen und die gekennzeichneten Denkpausen bei der Vertonung als echte Zeitfenster einplanen.

## Bild- und Tonregie

Sockel, Gelenkachsen und Werkzeug bleiben bei einem Wechsel vom CAD-Modell zur kinematischen Darstellung in derselben Pose. Geometrievergleiche teilen Projektion und Maßstab. Bewegte Zahlen folgen derselben Szenenuhr wie ihre Geometrie. Formelbezüge werden zusätzlich durch Unterstrich, Linienart und Variablennamen lesbar. Die unteren 16 % sind frei für externe Untertitel.

Hintergrund #081A2A, Roboter #E47B36, x #E36B64, y #42B58B, z #519AE0, aktive Faktoren und Frames #68DCE5, Maße/Winkel #D99239, Referenz #8195A5, Text #F4F8FB. Für längere Rechnungen die Bildfläche von etwa 4 % bis 96 % horizontal und bis 82 % vertikal für die Mathematik öffnen. Nach geometrischen Wechseln das Ergebnis lesbar stehen lassen. Die Regie plant Wechsel auch innerhalb eines Beats, etwa Projektionen nacheinander, einzelne Matrixeinträge oder sukzessiv aufgebaute Verbindungslinien.

## 1 · Motivation

### `intro` · 00:00–00:45

**Lernziel** – Eine Werkzeugpose aus Position und Orientierung lesen und Vorwärtskinematik als Problem formulieren.

- **00:00 „Dieser Industrieroboter“** – Tatsächliches IRB-2400-CAD in Dreiviertelansicht. Basis und Werkzeug vollständig ins Bild. Sanfte Gelenkbewegung zur validierten Pose `q=(0,25; −0,25; 0,48; 0,20; 0,65; −0,30) rad`. Kamera verlangsamt vor dem Anhalten.
- **00:12 „Wo liegt jetzt“** – Werkzeug mit TCP-Markierung und Achsenkreuz. Erst Ursprung markieren, dann drei Spitzen in Achsfarben und mit x/y/z. Die hypothetische alternative Orientierung durch ein zweites Achsenkreuz am selben Punkt zeigen.
- **00:28 „Aus sechs Gelenkwinkeln“** – CAD dezent transparent. Gelenkachsen und Pose bleiben deckungsgleich. Sechs Gelenkwerte erscheinen als Spalte links; die aus denselben Daten berechnete TCP-Pose rechts. Schnitt zum festen Punkt.
- **Sollprüfung** – Keine behauptete zweite ABB-Konfiguration am selben Punkt. Prüfe Modellpose, tatsächliche Gelenkgeschwindigkeiten, gemeinsame CAD-/Matrix-Uhr und freien Sockel.

## 2 · Bezugssysteme und Rotation

### `frames` · 00:45–01:30

**Lernziel** – Zwei Koordinatenbeschreibungen desselben Punkts unterscheiden.

- **00:45 „Der markierte Punkt“** – Feste Kamera mit leichter Elevation. Frames 0 und 1 und ein einziger markierter Punkt p. Den lokalen Ein-Meter-Pfeil zeichnen und die lokale Koordinatenspalte aufbauen.
- **00:57 „Vom Ursprung null“** – Gleicher Bildausschnitt. Eine rechtwinklige Projektionsfolge in Frame 0 bis zum selben Punkt. Koordinatenspalten gleichzeitig anzeigen.
- **01:09 „Ein Bezugssystem“** – Ursprünge und Achsen auf beiden Seiten unterscheiden. Zum Schluss Frame 1 probeweise etwas bewegen, p im Raum fixieren und lokale Zahlen aus der inversen Frame-Pose aktualisieren. Anschließend zur Beispielpose zurück.
- **Sollprüfung** – p⁽¹⁾=(1;0;0) m, p⁽⁰⁾=(1;1;0) m in der Beispielpose; beim Framewechsel durchgehende Koordinatenrechnung und unbewegter Punkt.

### `rotation` · 01:30–02:15

**Lernziel** – Achsenspalten und Bedingungen einer rechtshändigen Rotation erkennen.

- **01:30 „Drehen wir“** – Blick fast entlang z. Gestrichelte Referenztriade, Bewegung 0→90°, fortlaufende Projektion des lokalen x auf die Basis. Eigenständiges z-Label auch in Draufsicht.
- **01:42 „Die Projektionen“** – Die drei projizierten Komponenten erscheinen in der ersten Matrixspalte. Die übrigen Spalten übernehmen y und z. Positive Drehrichtung am Bogen kennzeichnen.
- **01:54 „Bei Drehungen um x oder y“** – Zwei feste Vergleichsbilder mit räumlich geeigneten Blickwinkeln und analytisch gedrehten Triaden. Jeweils die bei der Drehung feste Achse hervorheben und Rₓ/Rᵧ mit Drehsinn zeigen.
- **02:03 „Die Spalten sind orthonormal“** – Paar aus Achsen und Skalarprodukt markieren. RᵀR=I und det R=+1 bis zum Schnitt stehen lassen.
- **Sollprüfung** – R_z(90°) hat Spalten (0,1,0)ᵀ, (−1,0,0)ᵀ, (0,0,1)ᵀ; Rₓ und Rᵧ behalten die jeweilige Achse.

## 3 · Homogene Transformationen

### `homogeneous` · 02:15–03:20

**Lernziel** – Die 4×4-Blockstruktur aus Rotation und Translation herleiten.

- **02:15 „Für die Punktkoordinaten“** – Rotierte Komponenten am lokalen Ursprung und der Ursprungsvektor t vom Basissystem her. Im Board p⁽⁰⁾=Rp⁽¹⁾+t aufbauen, erst R, dann t markieren.
- **02:35 „Mit einer zusätzlichen Koordinate“** – Zum großen Board. Punktvektor bekommt die Eins; Matrix wächst spaltenweise aus R und t. Unterste Zeile als eigener Schritt. Im Kleinbild bleibt die Geometrie nachvollziehbar.
- **03:00 „Wir lesen T null eins“** – Richtung als Beschriftung „1 → 0“. Geometrie zur konkreten Vierteldrehung und Verschiebung. Die vollständige Matrix für T₀,₁=Tx(1 m) Rz(90°) mindestens bis 03:20 stehen lassen.
- **Sollprüfung** – t=(1;0;0) m; Zeilen von T lauten [0,−1,0,1], [1,0,0,0], [0,0,1,0], [0,0,0,1]. Punkt und Translation behalten p und t.

### `point-direction` · 03:20–04:20

**Lernziel** – Punkt und freie Richtung anhand des homogenen Produkts berechnen.

- **03:20 „Setzen wir für den lokalen Punkt“** – T · Punktspalte = Ergebnisspalte. Vier Zeilen nacheinander hervorheben. Zeile 1 zeigt explizit 0·1−1·0+0·0+1·1. Zeilen 2 bis 4 analog mit sichtbaren Produkten. Daneben die tatsächlich transformierte Position.
- **03:42 „Für eine freie Richtung“** – Unterschied w=0, jetzt t·0. Gleich skaliert Richtungspfeil drehen; der Pfeil darf zur Orientierung an einem gemeinsamen Ursprung angesetzt werden. Lernwerte im selben Board an derselben Stelle.
- **04:02 „Beim Koordinatenwechsel“** – Zweigeteilter Vergleich. In der passiven Hälfte derselbe Punkt, zwei Koordinatensätze. In der aktiven Hälfte dieselbe Basis, tatsächlich bewegter Punkt. Dezente Überschriften.
- **Sollprüfung** – T·(1,0,0,1)ᵀ=(1,1,0,1)ᵀ und T·(1,0,0,0)ᵀ=(0,1,0,0)ᵀ. Der feste Punkt wandert in der passiven Hälfte nicht.

## 4 · Verkettung und Inverse

### `order` · 04:20–05:25

**Lernziel** – Zwei Matrixprodukte vergleichen und die unterschiedliche Leserichtung verstehen.

- **04:20 „Vergleichen wir beide Produkte“** – Gleich skalierte Draufsichten. Links Rz·Tx, rechts Tx·Rz. Beide beginnen am Ursprung. Aktionsfolge mit durchgezogener Bewegungsbahn und gestrichelter Referenz. Jeweils rechter Faktor zuerst markiert.
- **04:43 „Die Rotation ist gleich“** – Endtriaden einblenden. Gleiche Drehung und unterschiedliche Ursprünge im direkten Vergleich, etwa sieben Sekunden halten.
- **04:51 „Beim Anwenden des Produkts“** – Rechte Faktoren im Vektorprodukt markieren. Danach gleiche T-Notation als Kette `0 ← 1 ← 2` mit relativen Frames und passenden Indizes. Bei „rechts ergänzen“ erscheint Frame 2 am bereits aufgebauten Frame 1.
- **Sollprüfung** – (0;1;0) m gegen (1;0;0) m. Bei T₀,₂=T₀,₁T₁,₂ mit T₁,₂=Tx(1 m) liegt Ursprung 2 bei (1;1;0) m.

### `inverse` · 05:25–06:30

**Lernziel** – Die Umkehrrechnung und ihre Matrix aus den Vorwärtsblöcken herleiten.

- **05:25 „Für den Rückweg“** – Kameragleicher Rückweg im Beispiel, t als Vektor abziehen. Anschließend Koordinatengitter in das lokale System überführen und die Achsen in beiden Frames sichtbar lassen.
- **05:46 „Durch Ausmultiplizieren“** – Die Gleichung p⁽¹⁾=Rᵀ(p⁽⁰⁾−t) visuell aufklappen. Rᵀ und −Rᵀt in die inverse Matrix übernehmen; kurze visuelle Gegenprobe für bloßes −t.
- **06:09 „Im Beispiel bleibt“** – (0;1;0) als Zwischenwert, (1;0;0) als Ergebnis, T·T⁻¹=I als Kontrollzeile. Vom selben Ursprung ausgehend vorwärts und rückwärts deuten. Reserviere fünf Sekunden zum Lesen.
- **Sollprüfung** – −Rᵀt=(0;1;0) m; Punkt-Rundlauf und Identitätsprodukt.

## 5 · Klassische DH-Frames

### `dh-frames` · 06:30–07:40

**Lernziel** – Die gemeinsame Normale konstruieren und eine komplette gerichtete DH-Zeile ablesen.

- **06:30 „Für die klassische“** – Zwei gerichtete Achslinien aus einer vereinfachten Gelenkgeometrie herauslösen. Beschriftung zᵢ₋₁ und zᵢ, Gelenk i am ersteren Pfeil. Dreiviertelansicht mit Tiefenreferenzlinien.
- **06:49 „Im Beispiel zeigt“** – Die Verbindung von verschiebbaren Suchpunkten auf beiden Geraden bis zu gemeinsam senkrechter Lage bewegen. Pᵢ und Oᵢ markieren und beide rechten Winkel zeigen. Danach xᵢ entlang der Normalen und yᵢ=zᵢ×xᵢ etablieren.
- **07:11 „Beide x-Richtungen“** – d am alten z, a am gerichteten neuen x, θ zwischen den x-Achsen und α zwischen den z-Achsen zeigen. Für α vom positiven x-Achsenende auf den Ursprung blicken. Vier Tabellenzellen der Nullstellung nacheinander füllen. Bis zum Schnitt als vollständige Zeile halten.
- **Sollprüfung** – zᵢ₋₁=(0,0,1), zᵢ=(0,−√3/2,1/2), Pᵢ=(0;0;0,38) m, Oᵢ=(0,65;0;0,38) m. Zeile θ=0°, d=0,38 m, a=0,65 m, α=+60°.

### `dh-cases` · 07:40–08:50

**Lernziel** – Lage der Normalen, Abstand und Freiheit der Frame-Wahl begründen.

- **07:40 „Bei parallelen Achsen“** – Zwei gleichgerichtete Achsen, Normale entlang beider verschieben. Wahl durch Oᵢ₋₁ zeigen. Danach Pfeilrichtung der zweiten Achse wechseln; a unverändert, α von 0° auf 180°. Schnitt zwischen klar bezeichneten Fällen statt einer Zwischenpose, die weiterhin als parallel ausgegeben würde.
- **08:03 „Schneiden sich die Achsen“** – Schnitt markieren, beide Fußpunkte zum gemeinsamen Label zusammenfassen. Kreuzprodukt als normaler Pfeil. Wechsel zu den windschiefen Linien aus der vorherigen Szene, kürzeste Verbindung freistellen.
- **08:27 „Bei koaxialen Achsen“** – Eine gestrichelte und eine dünnere überlagerte Gerade mit gemeinsamem Label und Pfeilen. Gemeinsamen Fußpunkt verschieben; senkrechte x-Wahl am gleichen Fuß um z variieren. Gewählte Frame-Nullen halten.
- **Sollprüfung** – Falltitel, Abstand, Normalenfußpunkte, Orthogonalität und Richtung numerisch prüfen. Paralleler und koaxialer Fall dürfen keine eindeutige Ursprungslage suggerieren.

## 6 · Klassische DH-Matrix

### `dh-factors` · 08:50–10:30

**Lernziel** – Jeden Faktor geometrisch und im Teilprodukt zuordnen.

- **08:50 „Jetzt bauen wir“** – Rz: schräge Draufsicht mit lesbarem 35°-Bogen. Neue Triade bewegt sich analytisch, gestrichelte alte Triade bleibt. Teilprodukt zeigt laufende θ-Berechnung.
- **09:08 „Nun verschieben wir“** – Tz: Seitenblick, Maßpfeil vom Ursprungsniveau zum ersten Fußpunkt. Teilprodukt zeigt 0→0,38 m in der z-Zelle, unveränderter Rotationsblock.
- **09:24 „Dann gehen wir“** – Tx: Perspektive, die gerichtete neue x-Achse und beide Basisprojektionen zeigt. Maß 0,65 m, Einträge a cos θ und a sin θ.
- **09:43 „Zum Schluss drehen wir“** – Rx: Blick vom positiven neuen x-Achsenende auf den Ursprung, räumlicher Schnitt für α=65°. Markiere die feste x-Achse und den festen Ursprung. y/z schwenken mit analytischem Winkel.
- **10:09 „Jede Operation hängt rechts“** – Vier Faktoren und Teilprodukte als kurze Aufbaureprise; Endmatrix hält bis zur nächsten Szene. Faktor per Unterstrich und Akzent.
- **Sollprüfung** – θ=35°, d=0,38 m, a=0,65 m, α=65°. Bewegung und Teilprodukt an derselben Uhr. Vergleich gegen vier Python-Faktoren, einschließlich Zwischenzuständen.

### `dh-matrix` · 10:30–11:30

**Lernziel** – Die geschlossene Matrix lesen sowie variable Dreh- und Wegparameter unterscheiden.

- **10:30 „Aus der Multiplikation“** – Vollbreiten-Board mit klassischen Faktoren darüber. Erst feste erste Rotationsspalte, dann y-/z-Blöcke mit cα und sα, anschließend Translationsspalte hervorheben. Legende cθ=cos θ usw.; letzter Blick von mindestens fünf Sekunden auf die komplette Matrix.
- **10:53 „Beim Drehgelenk“** – Drehzeichen, Pfeil und Formel θ=q+Offset. 20°−90°=−70°. Wechsel zu einem explizit als Schubgelenk beschrifteten Schnittbild mit parallelen Führungen und Wegmaß, 0,10+0,28=0,38 m.
- **11:20 „Die Implementierung“** – Einheiten in beiden Tabellenzeilen. Kurzer Übergang zu den zwei Drehgelenken.
- **Sollprüfung** – Vollständige geschlossene Matrix aus `dh_matrix`, symbolische Vorzeichen und feste/variable Freiheitsgrade getrennt.

## 7 · 2R-Arm

### `planar-table` · 11:30–12:35

**Lernziel** – Zwei DH-Zeilen aus Gelenkachsen, Gliedlängen und der Werkzeugwahl ableiten.

- **11:30 „Am ebenen Zweigelenkarm“** – Orthografische Draufsicht und leicht gekippte Übergangsansicht, um die parallel aus der Ebene zeigenden z-Achsen zu etablieren. TCP-Frame und z-Wahl sichtbar.
- **11:53 „Die Gliedlängen“** – Orientierte Normalen und Maßpfeile entlang beider Glieder, Tabellenzeilen nacheinander. Glied 1 erreicht 30°, Glied 2 dreht relativ dazu um 60°. Danach Basiswinkel 90° am zweiten Glied anzeigen.
- **12:24 „Welche Komponenten“** – 6 s Denkzeit bis zum Schnitt. Kein Ergebnis vorwegnehmen; beide Projektionsrichtungen zeigen.
- **Sollprüfung** – L₁=1 m, L₂=0,7 m; je d=α=0; θ₁=30°, θ₂=60° und positives z. Winkelbögen am jeweils richtigen Drehpunkt.

### `planar-product` · 12:35–14:00

**Lernziel** – Einzelmatrizen aufbauen, ein Produktfeld berechnen und unabhängig projizieren.

- **12:35 „Setzen wir die Tabellenzeilen“** – Zwei große 4×4-Matrizen. a₁ und a₂ tauchen zuerst als Tabellenwerte auf, anschließend als Projektionen in den jeweiligen Translationsspalten. Zeige beide vollständig. Mit cⱼ=cos qⱼ und sⱼ=sin qⱼ steht in Aⱼ oben links Rz(qⱼ), in der letzten Spalte (Lⱼcⱼ, Lⱼsⱼ, 0, 1)ᵀ.
- **12:54 „Für die y-Koordinate“** – Zeile 2 aus A₁ und Spalte 4 aus A₂ gleichzeitig betonen. Vier Zellenpaare von links nach rechts verbinden; ihre berechneten Summanden 0,175 + 0,525 + 0 + 0,500 ins Zielfeld überführen. Aktive Paare unterstreichen und durch Position zuordnen.
- **13:22 „Die Rotationsblöcke“** – Vollständiges symbolisches Produkt zeigen. Mit c₁₂=cos(q₁+q₂) und s₁₂=sin(q₁+q₂) hat es Rz(q₁+q₂) im Rotationsblock und (L₁c₁+L₂c₁₂, L₁s₁+L₂s₁₂, 0, 1)ᵀ als letzte Spalte. Daneben das vollständige Zahlenergebnis.
- **13:40 „Als unabhängige Probe“** – Großes Diagramm analog Teil I, gleiche Längen und Winkel. Projektionen beider Glieder paarweise addieren; Endwert mindestens fünf Sekunden halten.
- **Sollprüfung** – x=√3/2 m≈0,866025 m; y=1,2 m; z=0; Rz(+90°). Skalarprodukt auf ungerundeten Eingangswerten.

## 8 · ABB IRB 2400

### `abb-table` · 14:00–15:25

**Lernziel** – Zwei reale Modellzeilen aus Achsen, gemeinsamen Normalen und Nullstellungen erklären.

- **14:00 „Am ABB-Modell“** – Vollständige Nullpose, dann Kameranähe zur Basis und Schulter. Zwei gerichtete Gelenkachsen (A1 und A2). Sichtbare Fußpunkte, x₁ entlang +x, Maße 0,615 m und 0,100 m. Die Gehäuse dürfen bei Details durchscheinen.
- **14:29 „Das nächste Achsenpaar“** – Kamera entlang der seitlichen Achsen. Schulter und Ellbogen mit gleichgerichtetem z. Normale und Maß 0,705 m, Nullrichtungswinkel um +y. Fokussierte erste und zweite Tabellenzeile, anschließend volle Tabelle.
- **15:03 „Das Robotermodell“** – Referenzsymbole für URDF-Frames gestrichelt, DH-Frames durchgezogen und direkt beschriftet. Die gemeinsame physische Achslinie bleibt sichtbar. Einblendungen gliedweise, keine gleichzeitig überlagerten Pflichtlabels.
- **Sollprüfung** – Nullpose Zeile 1 (0°, 0,615 m, 0,100 m, −90°), Zeile 2 (−90°, 0 m, 0,705 m, 0°). URDF- und DH-Achsen kollinear und gleichgerichtet.

### `abb-chain` · 15:25–16:35

**Lernziel** – Sechs relative Transformationen und zwei Werkzeugfaktoren korrekt verketten.

- **15:25 „Wir setzen in jeder Zeile“** – Blick auf ganze Nullpose. Sechs Faktoren nacheinander aktivieren, am Gehäuse jeweils Gelenk bzw. DH-Frame markieren; dazu den gerade erreichten kumulierten Transformationsblock. Bei gleichen Ursprüngen ein kombiniertes Label.
- **15:55 „Hinter dem sechsten DH-Frame“** – Werkzeugnahaufnahme. Übergang T₆,tool0=Rz(π) bei gemeinsamem Ursprung und gleichgerichtetem z. Dann T_tool0,TCP=Tz(0,12 m) entlang Werkzeug-z. Bogen und Maßschritte separat.
- **16:22 „Die beim Werkzeug“** – Das vollständige T₀,TCP-Produkt bis zum Schnitt halten: A₁…A₆ · T₆,tool0 · T_tool0,TCP. Achsen am TCP mit den drei Rotationsspalten verbinden.
- **Sollprüfung** – 6→tool0 und tool0→TCP unabhängig prüfen. Auflösung in Bild und Tabelle zeigt, welcher Werkzeugfaktor gerade aktiv ist.

### `abb-check` · 16:35–17:25

**Lernziel** – Vollständige DH- und URDF-TCP-Matrizen für identische Gelenkwerte vergleichen.

- **16:35 „Bei sechs Nullwinkeln“** – CAD im gemeinsamen Betrachtungswinkel und Position (1,060;0;1,455) m. Die Orientierung in der Matrix vollständig anzeigen.
- **16:46 „Dreht nur Achse eins“** – Analytische Drehung um +90°. Horizontale Projektion und konstante Höhe. Matrix entwickelt sich mit dem CAD-Clip, Zielposition (0;1,060;1,455) m.
- **17:04 „In der dritten Pose“** – Gültige koordinierte Bewegung zum eingeführten Gelenkvektor. Die dritte Pose fixieren, beide vollständigen Matrizen seitenweise vergleichen; für alle drei Fälle Messbereich und unge­rundete Modellabweichung als Tabellenzeile abschließen.
- **Sollprüfung** – Dritte Position ≈(0,790983;0,227409;1,101812) m. Jede Pose und jeder sichtbare Zwischenzustand innerhalb der Limits der GLB-Zeitspur. Abweichung aller 16 Einträge separat prüfen. Reiner Modellvergleich.

## 9 · Selbstkontrolle

### `quiz` · 17:25–18:35

**Lernziel** – Eine inverse Transformation und eine gerichtete DH-Zeile selbst rechnen.

- **17:25 „Erste Frage“** – Nur T₀,₁, Eingangspunkt und Fragestellung auf großer Tafel. Geplante Stille 17:34–17:42. Danach Rückweg mit −t und Rᵀ aufdecken. Eingangs- und Zielindex jeweils sichtbar.
- **17:51 „Zweite Frage“** – Eigenständiges Diagramm zweier paralleler Achsen mit vorhandenen Maßen. Parameterzellen leer lassen. Geplante Stille 18:06–18:14. Dann θ=α=0°, d=+0,38 m, a=+0,65 m aufdecken; umgekehrten z-Pfeil und α=180° kurz gegenüberstellen.
- **18:26 „Prüfen Sie“** – Kompakte Prüfliste mit Nebenbedingungen. Indizes, Faktorfolge, z-Zuordnung und Vorzeichen, Offsets, Grad/Radiant, Werkzeug und klassische statt modifizierter Konvention. Zur Lesbarkeit zwei Gruppen nacheinander.
- **Sollprüfung** – Aufgabenstellung bleibt vor der Auflösung sichtbar. Erste Antwort p⁽¹⁾=(1;0;0) m. Zweite Antwort mit gerichteten Größen und expliziter Frame-Wahl.

## 10 · Zusammenfassung

### `outro` · 18:35–19:00

**Lernziel** – Den vollständigen Rechenweg selbstständig wiederholen.

- **18:35 „Gehen Sie von der Robotergeometrie aus“** – ABB in der Eingangspose. Die berechneten Frames erscheinen am Modell, wandern als DH-Zeilen in Aᵢ und enden in der TCP-Pose.
- **18:50 „Prüfen Sie das Ergebnis“** – Geometrie-/URDF-Gegenprobe kurz visualisieren, anschließend Hinweis auf Formelsammlung, Übungen und Python-Beispiel sowie ABB-Modellquelle und Lizenz. Ruhiges Schlussbild.
- **Sollprüfung** – Gleiches Modell und gleiche Eingangspose. Lehrmaterialien und Lizenzhinweis bleiben bis zum Ende sichtbar.
