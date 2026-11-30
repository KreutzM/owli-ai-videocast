# Bildprotokoll · Millimeter war gestern

## Quellen

- Michael Kreutzer, *Entwurf, Simulation und Optimierung mehrkamerabasierter 6D-Pose-Messsysteme zur Verringerung der Positionsunsicherheit in der robotergestützten Koordinatenmesstechnik* (2016). Lokales PDF aus dem bereitgestellten Material. Gedruckte Seitenangaben sind in den Motiven aufgeführt.
- ABB IRB 2400. Lokales URDF mit sieben COLLADA-Sichtnetzen aus ROS-Industrial. Die Begleitdatei nennt Apache 2.0 und den Commit `d14aa23e51ed6e57066b027c2422c6ea14c6c745`. Für die lokale Vorschau wurden Gelenktransformationen aus dem URDF übernommen, Oberflächen für den Render angepasst und Flanschträger, Scanner, Werkstück sowie Zielmarkenhalter ergänzt. [Paket im Quellrepository](https://github.com/ros-industrial/abb/tree/d14aa23e51ed6e57066b027c2422c6ea14c6c745/abb_irb2400_support)

## Motive aus dem Modell, der Dissertation und der Vektorgrafik

- **3D-01 · Messzelle und Scannerfahrt** (Three.js). ABB IRB 2400 aus ROS-Industrial. Schematische Messzelle mit Werkstück und Lichtschnittscanner nach Abb. 2 und 12 der Dissertation. Gelenktransformationen aus der URDF, Bewegung für die Illustration erstellt.
- **3D-02 · Werkzeugflansch, Kamerakopf und ortsfeste Zielmarken** (Three.js). Drei seitwärts gerichtete Kameras auf einer Trägerplatte und ein davon unterscheidbarer Lichtschnittscanner. Angelehnt an Abb. 10, 12 und 14. Der vollständige Kopf in der Roboterzelle ist eine schematische Rekonstruktion.
- **3D-03 · Projektion und Beobachtbarkeit** (Three.js). Animationsszenen mit ortsfester Zielmarke, Bildebene und alternativen Kameraposen nach Abb. 7, 61, 71 und 75–78. Sichtachse als Richtungspfeil. Keine Lichtstrahlen aus den Kameras.
- **3D-04 · Draufsicht der planaren 120°-Anordnung** (Three.js). Maßtreue 120°-Winkel zwischen optischen Achsen. Positions-/Drehachsen und Vergleiche mit kartesischer Anordnung auf Basis von Tabelle 16 und 17, Abb. 80, 81 und 84. Im Entwurfsbild stehen drei Marken beispielhaft für die Blickrichtungen.
- **3D-05 · Kalibrierung im Raum** (Three.js). Wiederverwendete räumliche Zelle. Bekannte Referenzzielmarken und die zweite Methode mit Referenzmesssystem nach Abb. 86, 88 und 89.
- **V-01 · Soll-/Istbahn und Größenordnung** (Vektor). Eigene Grafik nach Abb. 1, 6 und 12. Durchgezogen, gestrichelt und mit Textlabels für die beiden Bahnen. Vergrößerte Abweichung ausdrücklich kennzeichnen.
- **V-02 · Unabhängige Pose und Registrierung** (Vektor). Ablauf von Zielmarkenbeobachtung und zeitgestempelter Zuordnung nach Abb. 10, 12 und 13. Robotersteuerung als zweiter Informationspfad.
- **V-03 · Pixelraster, Grauwert und Gradient** (Vektor). Eigene Grafik in Anlehnung an Kap. 5.2 und Abb. 11/62. Pixelachse und geschätzte Kantenlage mit erklärenden Textlabels.
- **V-04 · Kameramodell und Reprojektion** (Vektor). Rasterverzeichnung, Lochkameramodell und Reprojektionsvektoren nach Abb. 25, 60, 61, 64 und 69.
- **V-05 · Beleuchtung und Belichtungsdauer** (Vektor). Messfenster, Helligkeitsprofil und Zeitbalken nach Kap. 5.4/5.5 sowie Abb. 53/57–59. Originalausschnitte bei gleichem Maßstab und vergleichbaren Legenden zeigen.
- **V-06 · Beobachtbarkeit und Winkel** (Vektor). Symbolische Gegenüberstellung von Bewegung und Bildänderung, 120°-Winkel und sechs Freiheitsgrade nach Kap. 7.3–7.5. Zahlenwerte aus Tabelle 17 nur für die definierten Vergleichsbedingungen.
- **V-07 · Ergebnisgrafik mit Referenzplatten** (Vektor). Daten aus Tabelle 19. Richtigkeit und Präzision sowie Position in µm und Orientierung in µrad stehen getrennt. Die Grafik bezeichnet die Beispielkonfiguration als Simulation.
- **V-08 · Referenzen und Kalibrierung** (Vektor). Zwei Prinzipdarstellungen nach Abb. 88. Als Referenz entweder Zielmarken mit bekannter Lage oder die benötigte externe 6D-Referenzpose zeigen.
- **V-09 · Rechenzeit, Ausblick und Quellen** (Vektor). Zeitleiste und Ausblick auf GPU-Parallelisierung nach Kap. 8.2.1/8.3.2. Quellen am Ende lesbar stehen lassen.
- **PDF-01 · Dissertation und Vergleich der Größenordnungen** (Original). Titelseite typografisch nachsetzen. Ausschnitt aus Abb. 1 als Quellenbeleg mit Achsen und Einheiten.
- **PDF-02 · Drei-Kamera-Testkopf und XYZ-Lineartisch** (Original). Abb. 14, S. 40. Beide Fotos zusammen und bei Bedarf zusätzlich als Detailcrop. Kennzeichnung „Versuchsaufbau der Dissertation“.
- **PDF-03 · Zielmarke, Beleuchtungsfehler und Kalibrierung** (Original). Abb. 11 (S. 37), Abb. 53 (S. 127), Abb. 88 (S. 199). Nur Bildausschnitt, visueller Fokus und deutsche Erläuterung werden ergänzt.

## Freigegebene KI-Illustrationen

Die vier Bilder wurden mit dem integrierten ImageGen-Werkzeug erzeugt und für die Produktion unter `assets/approved/kreutzer-dissertation/` abgelegt. Alle haben 1672 × 941 Pixel. Die Kennzeichnung „KI-Illustration“ wird in der Prüfseite und im Video als eigene Textebene gesetzt.

Die vier Grundprompts wurden mit `Use case: photorealistic-natural` und dem Einsatzzweck „Einzelnes Standbild in einem deutschsprachigen wissenschaftlichen Erklärvideo“ eingeleitet. Jeder Auftrag endete mit „Erzeuge genau ein breites Einzelbild ohne Rahmen oder Kollage. Priorisiere ein Bildformat von 16:9 und die beschriebene Platzierung.“

### KI-01 · Durch die Einhausung auf die Messzelle

Einstieg bei 00:00, Rückkehr bei 07:10 und 19:45. Dreiviertelblick durch eine leicht reflektierende Sicherheitsscheibe. Arm und Werkstück rechts, links Platz für den Titel. Die Komposition führt mit der gleichen Silhouette in die 3D-Zelle.

> Fotorealistische redaktionelle Illustration im Querformat 16:9. Blick von schräg vorn durch klares Sicherheitsglas in eine eingehauste industrielle Messzelle. Rechts ein orange lackierter industrieller Roboterarm, auf zwei Dritteln der Bildbreite mit der Silhouette eines klassischen Sechsachsarms als grobem visuellen Anhaltspunkt, daneben im Hintergrund ein dunkler Messtisch mit einem bearbeiteten Aluminiumgehäuse. Dunkelblauer Stahl, ruhige räumliche Staffelung, natürliches diffuses Hallenlicht, leichte Reflexe an Glas und Metall. Linkes Bilddrittel ruhig und etwas dunkler mit Platz für den Titel. Die Werkzeugschnittstelle im Halbschatten halten. Keine Personen, Markenlogos, Schriften, Datenanzeigen, Lichtstrahlen oder Wasserzeichen.

### KI-02 · Werkstückkante bei seitlichem Hallenlicht

Detail bei 07:10–07:37. Fokus auf der bearbeiteten Kante und der Schattenlinie als Übergang zur Beleuchtung der Zielmarke. Die tatsächliche Bildmessung erscheint im nächsten Motiv als Vektor.

> Fotorealistische Makroaufnahme im Querformat 16:9 für ein Wissenschaftsvideo. Ein eingespanntes CNC-gefrästes Aluminiumgehäuse mit klarer bearbeiteter Kante, sichtbaren feinen Frässpuren und kontrolliertem diffusem Hallenlicht. Kamera knapp oberhalb der Werkstückebene, flache Perspektive, diagonale Schattenlinie einer außerhalb des Bilds liegenden Strebe. Kante im rechten mittleren Bilddrittel scharf halten und links ruhigen dunkelblauen Hintergrund lassen. Dieselbe industrielle Umgebung wie beim Überblick, keine sichtbare Laserprojektion, keine bewegten Teile im Vordergrund, keine Messwerte, Logos oder Schrift.

### KI-03 · Strebe wirft Schatten auf eine Markentafel

Bei 07:37 führt die reale Lichtsituation in die Maßgrafik. Das Schachbrett und seine konkreten Messpunkte werden aus Abb. 11 bzw. als Vektor eingefügt.

> Fotorealistische Nahaufnahme im Querformat 16:9 einer matten, flachen, neutral elfenbeinfarbenen rechteckigen Zieltafel in einem Aluminiumrahmen innerhalb einer dunklen industriellen Messzelle. Eine senkrechte Strebe links vorn, ihr weicher diagonaler Schatten fällt deutlich über die Tafel. Tafel fast frontal und im rechten mittleren Bilddrittel, Ecken sichtbar; Vorder- und Hintergrund weich gestaffelt. Dezente Farbpalette aus Stahlblau, Elfenbein und orangefarbenen Reflexen. Die Tafel bleibt leer für den späteren Einbau einer geometrisch korrekten Vektormarke. Keine Symbole, Zahlen, Schriften oder Logos.

### KI-04 · Einordnung in eine Fertigungslinie

Bei 14:26 und als Ausblick ab 19:19. Der Blick zeigt, an welcher Stelle im Produktionsfluss das Messsystem denkbar wäre. Im Bild steht „Mögliches Einsatzszenario“.

> Fotorealistische redaktionelle Illustration, Querformat 16:9. Seitlicher Blick entlang einer realistisch beleuchteten Fertigungslinie in einer modernen, sachlichen Industriehalle. Im Vordergrund ein einzelnes bearbeitetes Aluminiumgehäuse auf einer verriegelten Werkstückvorrichtung in einem modularen Transfersystem. Im Mittelgrund eine abgesicherte, transparente Messzelle mit orangefarbenem Roboterarm, nur als klar erkennbare Silhouette. Dahinter glaubwürdige Tiefe und ruhige Hallenleuchten. Stahlblau, neutrales Metall und zurückhaltende warme Akzente, konsistent mit der Messzelle im Titelmotiv. Keine Personen, Marken, Zahlenfelder, Messzertifikate oder Schrift.

## Freigaben

- Transkript und Zeitmarken im Chat freigegeben.
- Storyboard und Motivvorschläge im Chat freigegeben.
- Die vier erzeugten Motive sind im Chat zur Produktion freigegeben.
- Die bewegte Vorschau ist im Chat für den vollständigen Export freigegeben.

## Auswahl und Bearbeitung

| Motiv | Freigegebene Datei | Bildprüfung und Bearbeitung |
|---|---|---|
| KI-01 | `01-messzelle.png` | Bildbearbeitung mit ImageGen am vorhandenen Fotoentwurf. Dunkles Sensormodul am vorhandenen Flansch ergänzt. Titelbereich links geprüft. Die genaue Anordnung der Kameras zeigt die 3D-Sequenz. |
| KI-02 | `02-werkstueckkante.png` | Originalausgabe von ImageGen. Bearbeitete Kante und Frässpuren leiten in die Beleuchtungspassage über. |
| KI-03 | `03-markentafel.png` | Originalausgabe von ImageGen. Der weiche Schatten bleibt sichtbar. Das Vektormuster liegt auf der Prüfseite und im Film als separate Bildebene über der Tafel. |
| KI-04 | `04-fertigungslinie.png` | Originalausgabe von ImageGen. Als mögliches Einsatzszenario gekennzeichnet. |

### Bearbeitungsprompt für KI-01

> Use case: precise-object-edit
> Asset type: Fotorealistische Titelillustration für ein wissenschaftliches Video.
> Referenzbild ist das zu bearbeitende Titelmotiv. Ändere ausschließlich den kleinen Bereich am sichtbaren schwarzen Werkzeugflansch, in der Lücke zwischen dem vordersten orangefarbenen Gelenk und dem eingespannten Metallgehäuse. Montiere direkt am bestehenden kreisförmigen Flansch einen kompakten, dunkelblaugrauen, schematisch angedeuteten industriellen Sensorkopf: flacher dunkler zylindrischer Adapter, darunter ein kleines quaderförmiges anthrazitfarbenes Modul mit unscheinbarem dunklen optischen Fenster nach unten. Mechanisch plausibel und im Schatten, mit sichtbarem Abstand zum Werkstück; keine frei schwebenden Teile. Sensor nur als unauffällige Silhouette, keine einzeln zählbaren Objektive, keine Lichtstrahlen. Belasse Bildformat und Kameraposition, den orangefarbenen Roboter und seine Pose, das Glas, die Beleuchtung, den Hintergrund, Tisch und Werkstück sowie die dunkle Freifläche links. Querformat 16:9. Keine Schrift, Logos, Personen oder Wasserzeichen.

## Bearbeitung für die vollständige Folge

- Die freigegebenen vier PNGs wurden unter `assets/approved/kreutzer-dissertation/` übernommen. Der Subpixel-Vergleich, die Verzeichnungsraster und die Ergebnisgrafiken setzen erklärende Geometrie und Werte als Vektor um.
- Für die Markentafel erzeugt `grafiken.py` eine SVG-Komposition aus dem freigegebenen PNG und einem geometrisch regelmäßigen 4 × 4-Schachbrett. Die dunklen Felder werden mit dem vorhandenen Schatten multipliziert. Die Aufnahme trägt im Film „KI-Illustration“.
- Die Originalabbildungen 1, 11, 14, 53, 84 und 88 wurden aus dem bereitgestellten PDF ausgeschnitten. Achsen, Legenden und Maßstäbe der übernommenen Diagramme bleiben sichtbar. Bildunterschriften im Film geben die Herkunft an.
- Die Three.js-Szenen verwenden das IRB-2400-Modell für die Roboterzelle. Die Animationen für Kameraprojektion, Sichtachsen und Kalibrierung sind schematische Modelle. Die Projektionspunkte der bewegten Lochkamera werden aus dem jeweiligen Abstand und der Position des Projektionszentrums berechnet.
