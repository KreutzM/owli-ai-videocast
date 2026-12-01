# Zeitcodierte Regie · Freigabeentwurf

Gesamtlänge 19:30 einschließlich integrierter Titel- und Abschlusskarte. Die Regieplanung unten verwendet die freigegebene redaktionelle Achse. Angaben wie `+0:16` beziehen sich auf den jeweiligen Szenenbeginn. Die gleichnamigen Abschnitte im [Sprechertext](sprechertext.md) enthalten den vollständigen Einsprechtext. Die Abweichungen und Wortanker der Charon-Vorschau stehen am Ende.

## Bildsprache und Lesbarkeit

- Dunkle Werkzelle mit orangefarbenem ABB-Modell, hellen Werkzeugflächen und klaren Anzeigen. Schematisches Werkstück und Stationen bilden eine zusammenhängende Lehrszene. Perspektive und Material unterstützen die räumliche Lesbarkeit.
- Lehrtext in den reservierten Kopf- und Fußbändern. Symbole, Einheiten, Achsenbuchstaben und Layout tragen die Unterscheidung gemeinsam mit Farben. Projektionen und Diagramme verwenden gleiche Maßstäbe, wenn Größen verglichen werden.
- Bewegte Kamera zur Orientierung im Raum, ruhige Perspektive zum Ablesen. Wechsel zwischen Totaler, detailorientierter Kameraposition und schematischer Ansicht. Gleiche Blickrichtung oder eingeblendeter Bezugspunkt beim Übergang. Keine Pflicht zur durchgehenden Kamerafahrt.
- Farben der Raumachsen bleiben konsistent und werden mit X, Y und Z beschriftet. Symbole der Gelenke A1–A6 und Winkel q₁–q₆ stehen für unterschiedliche Dinge. PTP, LIN und CIRC sind durch ausgeschriebene Beschriftungen und ihre tatsächliche Form unterscheidbar.
- Die Referenzproduktion verdichtet fünf Motive. Ihre Szenenzeiten gelten nur für diese stumme Fassung. Modellwerte, Gelenkgrenzen und Skalen gelten auch dort unverändert.

## 1 · Pick-and-Place als Ausgangsfrage

| Zeit und Szene | Lernziel und Sprecherbezug | Regie, Einblendung, Übergang | Fachprüfung |
| --- | --- | --- | --- |
| 00:00–00:45 · `intro` · 45 s | Die Studierenden benennen Zielpunkt, Ausrichtung und die notwendige Koordination mehrerer Achsen. Sprechertext eröffnet mit linker Station, Hub und gedrehter Ablage. | +0:00 Dreivierteltotale mit Sockel und beiden Stationen. +0:06 Greifen mit Phasenlabel. +0:13 Transfer, Werkzeug und Werkstück gemeinsam verfolgen. +0:25 Zielpose und Gelenkwinkel als Leitfrage einblenden. +0:39 Bewegung halten und zur Achsübersicht schneiden. | Gezeigte Stationen und Drehrichtung aus dem Export prüfen. Greif- und Ablagezustand, geometrische Abstände und TCP-Lage anhand der verwendeten Modelle ausweisen. |

## 2 · Mechanik der sechs Drehachsen

| Zeit und Szene | Lernziel und Sprecherbezug | Regie, Einblendung, Übergang | Fachprüfung |
| --- | --- | --- | --- |
| 00:45–02:10 · `axes` · 85 s | A1 bis A6 am Modell finden und relative Gelenkdrehung erklären. Der Text führt von Basis und Schulter bis Flansch. | +0:00 A1 in der Totalen, danach A2 und A3 in Seitenperspektive. Ab +0:36 Stück für Stück näher zum Handgelenk. Jeweils Drehachse, Gelenkname, Winkel und Drehrichtung synchron zur Demonstration markieren. +1:13 Sechs Werte zum Vektor q gruppieren. | Je Bewegung genau ein veränderter Winkel. Drehachse und Vorzeichen aus der URDF, Winkel in Grad und intern in Radiant. Prüfung an den tatsächlichen GLB-Zeiten. |
| 02:10–03:00 · `chain` · 50 s | Glied und Drehgelenk unterscheiden und nachfolgende Bewegung vorhersagen. | +0:00 Ruhender ABB in ähnlicher Perspektive. +0:09 CAD-Material abblenden, Gelenkorte und Verbindungen halten. +0:22 A3-bezogenen Teilbaum bewegen. +0:40 Basis, Gelenke und Werkzeug als Anschluss an die Frames markieren. | Skelettknoten aus URDF-Pivots, konstante relative Winkel der jeweils übrigen Gelenke. Abstraktion zeigt keine erfundenen Innenbauteile. |

## 3 · Frames, Pose und TCP

| Zeit und Szene | Lernziel und Sprecherbezug | Regie, Einblendung, Übergang | Fachprüfung |
| --- | --- | --- | --- |
| 03:00–04:05 · `frames` · 65 s | Für eine Position das Bezugssystem nennen und den Unterschied zwischen Welt, Basis, Gelenk und Werkzeug erklären. | +0:00 Statische Weltbasis im Plan der Zelle. +0:12 Basis und Welt in übereinanderliegender Darstellung, später illustrative Versetzung nur im Vergleich. +0:26 Selektiv eingeblendete X-/Y-/Z-Triaden an Gelenk und Werkzeug. +0:46 Derselbe Punkt in zwei beschrifteten Systemen. | Rechtshändigkeit und Reihenfolge der Transformation. Versetzung und geänderte Koordinaten müssen aus derselben Rechnung stammen. |
| 04:05–05:00 · `tcp` · 55 s | Position und Orientierung getrennt beschreiben, anschließend als Pose zusammenführen. | +0:00 Nahansicht von tool0 und TCP; Offset entlang lokaler Z-Achse bemaßen. +0:13 Flanschrichtungen und rotierende TCP-Triade bei festem Punkt. +0:29 Matrix in Rotationsblock, Positionsspalte und untere Zeile gliedern. +0:47 Auf mögliche TCP-Orte überleiten. | TCP-Position an sämtlichen berechneten Stichproben prüfen. Rotations- und Translationsdaten mit derselben gezeigten Pose belegen. |

## 4 · Freiheitsgrad, Grenzen und Arbeitsraum

| Zeit und Szene | Lernziel und Sprecherbezug | Regie, Einblendung, Übergang | Fachprüfung |
| --- | --- | --- | --- |
| 05:00–06:15 · `workspace` · 75 s | Eine Punktwolke als Stichprobe von TCP-Positionen lesen. | +0:00 Einzelne Gelenkkonfiguration führt zu einem Punkt. +0:12 Stichprobe schrittweise einblenden. +0:31 Seitenansicht für die Tiefenwahrnehmung. +0:51 Stationen als Ortsbezug markieren. Titelband nennt Anzahl und Werkzeugoffset. | Seed 2400, 3.500 gültige Gelenkvektoren und 3.500 TCP-Punkte. Lücken ohne Unerreichbarkeitsaussage, Dichte ohne Genauigkeitsaussage. |
| 06:15–07:00 · `limits` · 45 s | Zwischen Gelenkvariablen, Positions-Erreichbarkeit und Orientierungsanforderung unterscheiden. | +0:00 Ausschlag einer Achse mit gekennzeichnetem Modellgrenzwinkel zeigen. +0:14 Stationspunkt und Annäherungsrichtung getrennt hervorheben. +0:32 Aus der räumlichen Beispielszene in das ebene Modell wechseln. | Konkrete Grenzwerte aus der URDF. Einen Punkt mit abweichender Orientierungsanforderung erst dann als unzulässig markieren, wenn ein eigenständiger Nachweis vorliegt. |

## 5 · Vorwärtskinematik in der Ebene und im Raum

| Zeit und Szene | Lernziel und Sprecherbezug | Regie, Einblendung, Übergang | Fachprüfung |
| --- | --- | --- | --- |
| 07:00–08:25 · `fk2r` · 85 s | Relative Winkel und absolute Gliedrichtungen unterscheiden. Endpunkt aus zwei Komponentenpaaren bilden. | +0:00 Frontale diagrammatische 2R-Ansicht. +0:13 Winkelbögen für q₁ und q₂ relativ einblenden. +0:29 Projektionen beider Glieder und Summenformeln aufbauen. +0:51 Kontrollbeispiel 35° + 55° und Projektionen halten. +1:12 Bewegung oder Rücksprung zu den sechs Achsen. | L₁ = 1,00 m und L₂ = 0,70 m. Beim Kontrollbeispiel stehen der zweite Arm senkrecht und sein x-Beitrag bei null. |
| 08:25–10:00 · `fk6r` · 95 s | Richtung und Reihenfolge eines Transformationsprodukts erklären. | +0:00 ABB-Skelett mit Basis und Werkzeug in ähnlicher Bildachse. +0:16 Stationen der Kette mit dem Faktorband koppeln. +0:36 kurze Vektor-Einblendung zu Rotation/Translation in vertauschter Reihenfolge. +1:03 feste Werkzeugtransformation hinzufügen und Pose lesen. +1:22 Zielpose stehen lassen. | Konsequent `T_{a,b}` von b nach a, Spaltenvektoren rechts, sechs Gelenkfaktoren und ein fester Werkzeugfaktor. Gezeigte Pose gegen URDF-FK. |

## 6 · Inverse Kinematik und Singularitäten

| Zeit und Szene | Lernziel und Sprecherbezug | Regie, Einblendung, Übergang | Fachprüfung |
| --- | --- | --- | --- |
| 10:00–11:10 · `ik2r` · 70 s | Mehrere Lösungen derselben Position und die geometrischen Grenzen erklären. | +0:00 Zielpunkt fixieren. +0:15 Ellbogenlagen einzeln und gemeinsam zeigen, Orientierungen mit Pfeilen unterscheiden. +0:34 Kreisring mit 0,30 m und 1,70 m zeigen; Ziel außerhalb platzieren. +0:56 gestreckte Grenzstellung halten. | Beide Lösungen über 2R-FK bis zum gleichen Zielpunkt prüfen. Grenzen über Dreiecksungleichung und Gliedlängen begründen. |
| 11:10–12:15 · `ik6r` · 65 s | Verschiedene Gelenkvektoren bei identischer vollständiger TCP-Pose erkennen. Den lokalen Solver einordnen. | +0:00 Nahansicht des Handgelenks. +0:08 Zweite validierte Konfiguration zunächst separat, dann transparent überlagert. +0:25 Position und Orientierung vergleichen. +0:39 Schleife Startwert → FK → Fehler → Schritt als Vektorgrafik. +0:55 Rückprüfung und Grenzfall. | Beide Winkelvektoren gültig, volle TCP-Matrix stimmt überein. Ein abgebrochener Solverlauf bleibt ein Ergebnis für den gewählten Startwert. |
| 12:15–13:00 · `singularity` · 45 s | Rangverlust als Verlust unabhängiger Bewegungsrichtungen erklären. | +0:00 A4 und A6 aus seitlicher Sicht hervorheben. +0:14 q₅ in Richtung null bewegen und Gegenüberstellung der beiden normiert gezeichneten Raumachsen zeigen. +0:26 Endpose, gemeinsame Achslinie und gleiche Jacobi-Spalten markieren. +0:38 Übergang zu Framezuordnung. | q₅ = 0, gleiche Geraden und gleiche modellbezogene Jacobi-Spalten 4 und 6. Falls ein Singularwert gezeigt wird, Skalierung und Einheiten angeben. |

## 7 · Klassische Denavit-Hartenberg-Konvention

| Zeit und Szene | Lernziel und Sprecherbezug | Regie, Einblendung, Übergang | Fachprüfung |
| --- | --- | --- | --- |
| 13:00–14:45 · `dh` · 105 s | Vier klassische DH-Parameter der richtigen Achse und Operation zuordnen. | +0:00 Isolierte Triaden und Referenzursprung. +0:21 erster Übergang θ, +0:42 d, +1:03 a, +1:24 α beziehungsweise Produkt. In der Endfassung kurze Einstiege und Haltezeiten exakt nach Narration setzen. Bei jeder Operation zugehörigen Faktor selektiv markieren und Basisframe stehen lassen. | Drehung um vorheriges z, Translation entlang dieses z, Translation entlang neuem x, Drehung um dieses x. Abstände beziehen sich auf ein ausdrücklich generisches Beispiel. |
| 14:45–15:30 · `dhchain` · 45 s | Unterscheiden, was an Frames konventionell ist und was als physische Pose gleich bleibt. | +0:00 Zwei Bezugssysteme entlang desselben ABB. +0:15 Beispiel einer Tabellenzeile und der dafür gewählten Achsen. +0:28 Überlagerung der TCP-Triaden, anschließend Umstieg auf die Zielpose des Bahnvergleichs. | Parameter aus der validierten Tabelle, feste Transforms zwischen DH-Frame 6, tool0 und TCP. Beide FK-Matrizen im gleichen Basisframe vergleichen. |

## 8 · PTP, LIN, CIRC und die Zeitachse

| Zeit und Szene | Lernziel und Sprecherbezug | Regie, Einblendung, Übergang | Fachprüfung |
| --- | --- | --- | --- |
| 15:30–16:25 · `ptp` · 55 s | Gelenkinterpolation und resultierende TCP-Bahn unterscheiden. | +0:00 gemeinsame Start- und Zielpose. +0:09 in Dreiviertelansicht interpolieren. +0:24 wirkliche Draufsicht mit LIN-Segment als Referenz sowie einem bewegten Fortschrittsmarker. +0:44 Übergang auf die nächste Bahn bei gleichen Endpunkten. | Geradliniger Verlauf im Gelenkraum mit gleichem Fortschrittsparameter je Achse. TCP-Abweichung aus FK-Stützpunkten. |
| 16:25–17:20 · `lin` · 55 s | Von kartesischen Zwischenzielen auf den Gelenkverlauf schließen. | +0:00 gleiche Startansicht, gepunktete Zielgerade. +0:10 Zwischenpunkte und konstant ausgerichtete TCP-Triade. +0:28 ausgewählten Gelenkwinkel auf Zeitdiagramm verfolgen. +0:45 Analogie zur Hubrichtung an der Station. | Orientierungsfehler und Gerade anhand FK-Rückrechnung prüfen. Kurvenwerte stammen aus GLB-Keyframe-Zeiten und ihren Gelenkwinkeln. |
| 17:20–18:15 · `circ` · 55 s | Rolle des dritten Punkts und der Kreisebene erklären. | +0:00 gleiche Endpunkte, dann Zwischenpunkt und Mittelpunkt. +0:16 Bogen mit beschriftetem Radius unter dem 3D-Modell. +0:31 Bahnbewegung aus gleicher Referenzperspektive. +0:47 drei Formen zum Vergleich zusammenstellen. | Radius 0,30 m, gemeinsame XY-Ebene, gleiche Endposen, Orientierung konstant. Zwischenpunkt liegt auf dargestelltem Bogen. |
| 18:15–18:30 · `trajectory` · 15 s | Bahn und Trajektorie anhand derselben Bewegung unterscheiden. | +0:00 parallel laufende Roboter und drei maßstabsgleiche XY-Plots. +0:07 ein kompaktes Winkel- und Geschwindigkeitsdiagramm mit laufendem Zeitmarker als eigener Bildausschnitt. Unterbrechung für sichere Lesbarkeit an Narrationsprobe prüfen. | Diagramme verwenden reale Winkel/Keyframe-Zeit aus dem Modell. Geschwindigkeiten als Abschnittswerte aus Δq/Δt kennzeichnen. |

## 9 · Zusammenführung und Abschluss

| Zeit und Szene | Lernziel und Sprecherbezug | Regie, Einblendung, Übergang | Fachprüfung |
| --- | --- | --- | --- |
| 18:30–19:15 · `finale` · 45 s | Zielpose, Bahn, Zeitparametrisierung, IK und Achsregelung in sinnvoller Reihenfolge verbinden. | +0:00 Szene aus dem Intro wiedererkennen. +0:10 Hub und Drehung, Marker pro Phase. +0:24 während der Ablage die Steuerungskette in den Textbereich setzen. +0:36 Abschlussbild mit ruhender Zelle und sichtbar abgelegtem Werkstück. | Objekt folgt TCP nur zwischen den Greifzuständen. Modellgrenzen für Kontakt, Kollision, Dynamik und Sicherheit ausdrücklich nennen. |
| 19:15–19:30 · `outro` · 15 s | Leitfragen auf eine neue Roboteraufgabe übertragen. | Statische, gut lesbare Quellen- und Abschlusskarte im dunklen Stil. Integrierter Abspann innerhalb der 19:30. | Herkunft des Modells nennen, institutionelle Wort-/Bildmarke erst nach redaktioneller Prüfung einsetzen. |

## Wortanker der Charon-Vorschau

Die Charon-Vorschau belegt dieselben 20 Szenen. Der Wechsel von DH zu DH/URDF liegt nach dem Einsprechen bei **14:42,820**. Alle anderen Szenengrenzen der redaktionellen Achse bleiben erhalten. Die folgende Auswahl zeigt auf Millisekunden aufgelöste Wortanker aus WhisperX. Bildwechsel greifen sie am nächsten verfügbaren Videobild auf.

| Zeit in der Vorschau | Visueller Einsatz |
| --- | --- |
| 00:59,860 · 01:03,845 · 01:06,788 · 01:23,280 · 01:26,564 · 01:29,027 | A1 bis A6 einzeln hervorheben und zugehörige aktuelle Winkelwerte zeigen |
| 02:12,652 | Kinematische Kette über dem abgeblendeten CAD-Modell sichtbar machen |
| 04:43,501 | Homogene Matrix zu Position und Orientierung aufbauen |
| 07:30,071 | Komponenten des ebenen 2R-Arms zur Berechnung des Endpunkts hervorheben |
| 11:14,435–11:29,575 | Alternative Handgelenkstellung in der linken Vergleichsansicht transparent überlagern. Beide Ansichten zeigen dieselbe validierte TCP-Pose. |
| 12:23,441 | Gemeinsame Gerade von A4 und A6 in der Endpose hervorheben |
| 13:31,010 · 13:36,035 · 13:40,379 · 13:47,325 | Vier aufeinanderfolgende klassische DH-Operationen darstellen |
| 18:22,542 | Vom Vergleich der XY-Bahnen zu den Gelenkwinkel- und Geschwindigkeitsdiagrammen wechseln |
| 18:50,310 | Schritte von der Zielpose bis zur Achsregelung mit der abschließenden Greifbewegung zusammenführen |
