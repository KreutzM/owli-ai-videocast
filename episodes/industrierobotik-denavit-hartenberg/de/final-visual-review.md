# Visuelle Endprüfung · Industrierobotik II

## Freigabestand

Die unabhängige Prüfung der 19-Minuten-Vorschau bewertete sie mit 8,5/10. Die darauf erteilte Freigabe C umfasst das didaktische Konzept, die drei Korrekturen und den Full-HD-Export. Der Auftraggeber hat die zuvor verlinkte Full-HD-MP4 und ihre separate SRT am 3. Dezember 2026 mit „freigabe“ zur Schlussabnahme D bestätigt. [Prüfung der 720p-Ausgangsfassung](produktion-review.md)

Die vorgelegte Vorschau, die bereits freigegebenen Referenzen, der Sprechertext, die 18 Szenengrenzen und die 48 Charon-Passagen bleiben erhalten. Die technischen Ausgangsprüfungen bestätigen den WAV-Master und die korrigierte Wortzeitachse; die 201 SRT-Segmente werden bytegleich übernommen. Die Bildbeats behalten die Bildzeitachse der abgenommenen Vorschau. Die fünf ABB-GLBs und ihr Produktionsplan wurden neu erzeugt und stimmen bytegenau mit der Vorschau überein.

## Restkorrekturen

Implementiert in `0437e09`. Die sechs Korrekturclips entstanden unmittelbar vor dem Commit. Ihre Provenienz enthält den damaligen HEAD und die inzwischen eingecheckten Quellhashes. Alle Hashes wurden rückgeprüft. Der Vorher-Nachher-Kontaktbogen verwendet die tatsächlich betrachtete 720p-MP4 und sechs neu gerenderte Full-HD-Clips. Die Darstellung bei 720p wurde zusätzlich anhand herunterskalierter PNGs der korrigierten Frames geprüft. Bewegung, Labels und Schrittstand wurden in sechs Bildfolgen mit Einzelbildern im Abstand von 0,5 s geprüft.

| Auftrag | Umsetzung und Dateien | Prüfung und Sichtbeleg |
| --- | --- | --- |
| DH-FQ-01 | `production.py`, `video/src/math-board.tsx`, `video/src/board-motion-math.ts`, Schema und Validierung. Aktuelle Winkel, Geometrie und Matrix verwenden denselben Transformationszustand. Die Winkelsumme kommt aus dem aktuellen Rotationsblock. Das Ziel wird anhand des Bewegungsparameters als solches angezeigt. Bei Rundung auf das Ziel bekommt der Zwischenwert ein Näherungszeichen. Die übrigen Bewegungsdetails einschließlich R/P-Offsets und der DH-Teilschritte wurden auf vorweggenommene Endwerte geprüft. | Bei 11:40,200 zeigt die Bewegung 19,88° und ein Ziel von 30°. Bei 12:02,467 zeigt sie 0,263° und eine Winkelsumme von 30,263°. Nach dem Stillstand stehen dort 60° und 90°. Analytischer Abgleich über 1.219 Frames einschließlich Zielzustände. Clips `Winkel-q1.mp4`, `Winkel-q2.mp4`, `Ziel-q1.mp4`, `Ziel-q2.mp4`. |
| DH-FQ-02 | `production.py`, `video/src/board-motion.tsx`, `video/src/board-motion-math.ts`. Die gestrichelte Kandidatenstrecke und ihr Fußtext markieren die laufende Konstruktion. Am geprüften nichtdegenerierten Endzustand erscheinen die beiden räumlichen Rechtwinkelmarkierungen, die Skalarprodukte und die Länge. Kamera und Fußpunktbeschriftungen machen beide Achsenrichtungen erkennbar. | Zu 07:00 kennzeichnet der Fußtext die Variation. Ab dem ersten 30-fps-Bild nach 07:14,925 sind beide Bedingungen im Endzustand belegt. Die Gegenprobe prüft 1.088 Konstruktionsframes, die Fußpunkte auf den Achsen und die beiden Skalarprodukte. Bei Schnitt und Koaxialität gilt a=0, und die Richtungswahl ist separat erklärt. Clips `Normalen-Konstruktion.mp4`, `Normalen-Loesung.mp4`. |
| DH-FQ-03 | `production.py`, `video/src/board-motion.tsx`, `video/src/board-motion-math.ts`. Dynamische Pflichtlabels belegen einen festen Randbereich. Eine gestrichelte Bezugslinie verfolgt ihren jeweiligen Gelenk- oder TCP-Punkt. Die Darstellung nutzt die vorhandene Projektionsfunktion und ihre Szenenuhr. | 1.219 projizierte 2R-Bewegungsframes auf Abstand zu Gliedern, Achsen und Winkelbögen geprüft. „Gelenk 2“ und „TCP“ bleiben während der Bewegung stabil. Bildprüfung in beiden Auflösungen. CAD-Overlay und GLBs unverändert, drei ABB-CAD-Renderproben im Smoke-Test. |

Der JavaScript-Prüfer vergleicht alle 25 analytisch bewegten Views auf den gemeinsamen Zeitpunkten bei 15 und 30 fps. Die Gleichheit umfasst bei starren Transformationen die komplette Matrix. Für die neu erzeugten GLBs ergibt die Prüfung der tatsächlichen Keyframe-Zeiten eine maximale Rundungsabweichung unter 0,00181 ms. Die höchste geprüfte Gelenkgeschwindigkeit beträgt 10,422°/s. Der Vergleich der exportierten Quaternionen bei 8.250 CAD-Framezeiten und ihren 4.125 gemeinsamen 15-fps-Zeitpunkten bestätigt den unveränderten Gelenktakt. Die Abweichung zwischen A1-Matrixuhr und GLB-Uhr innerhalb der Drehung ist kleiner als 5,0 × 10⁻⁸ rad. Der ABB-Vergleich betrifft die Kinematik des versionierten Lehrmodells.

## Eigenständige Lehrmaterialien

Formelsammlung, Übungsblatt, Musterlösungen und ausführbares Python-Beispiel sind vollständig. Die Mustermatrix für die windschiefen Achsen wurde aus den zwei Fußpunkten und den gerichteten Achsen unabhängig neu aufgebaut. Punkt-/Richtungstransformation, die 2R-Kette und alle drei ABB-Modellposen wurden unabhängig nachgerechnet. Das ausführbare Beispiel lief in der gesperrten Projektumgebung. Die druckfähigen, getaggten A4-PDFs stehen separat in `data/renders/industrierobotik-denavit-hartenberg/lehrmaterial-final/` mit zwei, einer und zwei Seiten. Das Prüfprotokoll der Rechnungen liegt in `Lehrmaterial-Nachrechnung.txt`.

## Arbeitspakete #45–#52

| Issue | Nachweis |
| --- | --- |
| #45 | Freigaben A und C dokumentiert. Die 19:00-Zeitachse und der geprüfte Sprechertext sind erhalten. |
| #46 | Unabhängige Geometrie- und Matrixnachrechnung, inklusive Degenerationen und gerichteter Winkel. |
| #47 | Freigegebener 75-s-Demonstrator, vollständig produzierte Motion Graphics und erneute Sichtproben in 720p und Full HD. |
| #48 | Homogene Beispiele, Produkte und Inverse von Wortankern bis zu Matrix und Geometrie geprüft. |
| #49 | Vier Achslagen, Normalenfußpunkte und klassische Faktorisierung geprüft. |
| #50 | Analytische 2R-Gegenprobe, fünf identische ABB-GLBs und Tool-/TCP-Abgleich dokumentiert. |
| #51 | Vollständige Lehrmaterialien und Varianten der Selbstkontrolle geprüft und als PDF gesetzt. |
| #52 | Charon, WhisperX und 201 SRT-Segmente liegen vor. Schlussabnahme D erteilt. Branding und Publishing folgen separat. |

## Medienproduktion

Der Full-HD-Render unter ANGLE/EGL mit Renderparallelität 2 lief am Produktionsstand `0437e09` in 40:32,88 min. GNU time meldete maximal 1.315.724 KiB RSS und null Swaps für den gemessenen Aufruf. Der Roh-Export hatte bei exakt 1.140 s Bildlänge 11 ms AAC-Füllzeit. Der abschließende Mux übernimmt die H.264-Bildpakete bitgenau und kodiert AAC direkt aus dem vorhandenen WAV-Master. Dadurch endet die Audio-Timeline am selben Zeitpunkt wie die Video-Timeline. Die Originaldaten für Narration, Alignment und SRT wurden anhand der Prüfsummen abgesichert.

## Prüfung der fertigen Datei

| Merkmal | Ergebnis |
| --- | --- |
| Video und Audio | 1.920 × 1.080 bei 30 fps. 34.200 Frames mit lückenloser konstanter Präsentationszeit. Eine H.264-Spur und eine AAC-Spur mit je exakt 1.140,000 s. Vollständige fehlerfreie Dekodierung. |
| Synchronität | Audiovergleich mit dem Charon-Master bei 8 kHz über alle 9.120.000 Sollsamples. Normierte Korrelation 0,999621 und RMS-Abweichung 0,001905. Null Samples Versatz in 18 Tonfenstern, jeweils mindestens 0,999415 Korrelation. Der Abgleich von freigegebener Bildregie und korrigiertem Alignment ergibt höchstens 20 ms Abweichung über 41 Wortanker. |
| Schnitt und Inhalt | Alle 18 Szenen und beide Seiten aller 17 Übergänge anhand der gerenderten Bilder geprüft. 95 Rasterbilder im 12-s-Abstand und 150 Full-HD-Detailbilder aus dem fertigen Video ergänzt. Die Lesbarkeit der Matrizen, die 2R-Werte und die Pflichtlabels der Korrekturszenen und des ABB-Kapitels wurden an den tatsächlichen Bildern geprüft. |
| Bildstabilität | Vollständiger Scan auf isolierte Bildsprünge. Höchster Messwert 0,515 bei Schwelle 4. Der auffällige Einzelframe der 720p-Ausgangsfassung tritt im Full-HD-Render nicht auf. |
| Untertitel und Zugänglichkeit | 201 separate deutsche Segmente mit 1.970 Wörtern. Maximal 42 Zeichen je Zeile, höchstens zwei Zeilen, Mindeststandzeit 1,281 s, höchstens 19,01 Zeichen/s ohne Zeilentrenner. Die SRT ist bytegleich mit der geprüften Vorschau. Die unteren 172 Pixel sind in allen Frames frei, maximale RGB-Komponente in der Prüffläche 40. Zwei zugeschaltete SRT-Stichproben verfälschen das Lehrbild außerhalb der Zone nicht. |
| Ressourcen | Bildrender 40:32,88 min, Mux 13,17 s. Kleinster beobachteter verfügbarer RAM während der Messungen rund 25,3 GiB. Swap blieb unverändert frei. |
| Tests und CI | 87 Python-Tests, erweiterter Ruff, TypeScript, Manifestvalidierung, Render-Smokes für Ton/Untertitel, Robotik und DH/CAD bestanden. Push- und PR-CI für den Renderstand sind grün. |

Die vorgelegte MP4 umfasst 94.691.364 Byte. Ihre SHA-256 lautet `e56263ffd8b2d1cf558fc816f48c280e774cbff2fbe6334d345f7bb92d1ce2d3`. Die SRT hat die SHA-256 `c71eb9a7810224a86713252faeb4574481f262954926b3c25590770568332fe9`.

## Dateien zur Abnahme D

Alle folgenden Pfade beziehen sich auf `data/renders/industrierobotik-denavit-hartenberg/review-final/`.

| Inhalt | Pfad |
| --- | --- |
| Full-HD-Hauptfilm und separate SRT | `Denavit-Hartenberg-Final-Review-DE.mp4`, `Denavit-Hartenberg-Final-Review-DE.srt` |
| Visuelle Prüfung | `Kontaktbogen-18-Szenen.jpg`, `Kontaktbogen-17-Schnitte.jpg`, `Kontaktbogen-12-Sekunden.jpg`, `Fachdetails.jpg`, `Details-1080p/Katalog.json` |
| Restkorrekturen | `Restkorrekturen/Vorher-Nachher-Kontaktbogen.jpg`, sechs MP4-Clips, Full-HD-/720p-Bildpaare und Bewegtbildstichproben |
| Medienprüfung | `Pruefprotokoll.json`, `QA-Auswertung.txt`, `ffprobe.json`, `CAD-Zeitachse.json`, `CAD-Takt-15-30.json`, `Narrationsanker-Abgleich.json`, `Untertitel-Stichproben/` |
| Provenienz und Prüfsummen | `Denavit-Hartenberg-Final-Review-DE.mp4.provenance.json`, `Denavit-Hartenberg-Full-HD-Bildrender.mp4.provenance.json`, `SHA256SUMS` |

Die Renderprovenienz verbindet Manifest, Renderquellen, Modell, WAV, SRT und Wortzeitachse mit dem Bildrender. Die Mux-Provenienz bindet dessen H.264-Nutzdaten und den WAV-Master an die endgültige MP4. [Reproduktionsanleitung](README.md#full-hd-hauptfilm-zur-freigabe-d)

## Freigegebener Hauptfilm

Die geprüfte MP4 und SRT wurden nach Freigabe D bytegleich in `data/renders/industrierobotik-denavit-hartenberg/master/` als `Denavit-Hartenberg-Master-DE.mp4` und `Denavit-Hartenberg-Master-DE.srt` abgelegt. Das lokale `Master-Freigabe.json` bindet beide Dateien an ihre Review-Quellen, den Render-Commit und deren SHA-256. Die Übernahme bestätigt keine Logonutzungsrechte oder Förderzuordnung.
