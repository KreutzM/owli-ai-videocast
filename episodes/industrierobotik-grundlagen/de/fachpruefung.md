# Fach- und Produktionsprüfung · Vollvorschau

Geprüfte Ausgangsbasis ist `main` bei `b3edb05` (PR #41). Sprechertext, redaktionelle Zeitmarken, Storyboard und Bildkonzept wurden im Gespräch für den Stand `9c412ad` in PR #42 freigegeben. Danach erteilte die Freigabe zum Stand `13be239` die visuelle Zustimmung für den 75-Sekunden-Demonstrator und für Charon als TTS-Stimme.

## Nachweise

| Gegenstand | Prüfung und Befund |
| --- | --- |
| Quellen und Modell | Gepinnte ROS-Industrial-URDF, sieben DAE-Sichtnetze und alle sieben binären STL-Kollisionsnetze gelesen. Die URDF verarbeitet sechs Drehjoints in der Parent-Child-Reihenfolge, `tool0` und den didaktischen 0,12-m-Offset. Provenienz, Apache-2.0-Text und NOTICE liegen im Modellordner. |
| Vorwärtskinematik und DH | Nullstellung mit TCP-Offset `(1,06; 0; 1,455) m`. 50 gültige reproduzierbare Gelenkvektoren im Test, Matrixvergleich unabhängig formulierter DH- und URDF-FK bei absoluter Toleranz 1e-8. Three.js vergleicht TCP-Punkte an Anfang, Mitte und Ende jeder numerisch animierten Posefolge mit Python. |
| Inverse Kinematik | Positions- und Orientierungs-Roundtrip des lokalen DLS-Verfahrens. Toleranzen 2 µm und 20 µrad im Rechenmodell. Zusätzlich zweite analytisch konstruierte X–Y–X-Handgelenkstellung mit gleicher voller TCP-Transformation bei gültigen Winkeln. Beispielvektoren im Referenzplan. Keine Übertragung der Toleranzen auf reale Hardware. |
| Singularität | Die Jacobi-Matrix stimmt mit finiten Differenzen überein. Bei q₅ = 0 sind die Spalten für A4 und A6 gleich. Für die geplante Szene dient diese Abhängigkeit als direkter Rangnachweis. |
| Arbeitsraum | 3.500 FK-Stichproben mit Seed 2400 und fester Werkzeugdefinition. Visualisiert werden TCP-Positionen unter Gelenkwinkelgrenzen. Orientierung und Hindernisse sind bei dieser Stichprobe nicht Bestandteil der Auswahl. |
| PTP, LIN und CIRC | 241 Stützstellen pro Pfad, gemeinsamer Endpunktabstand etwa 600 mm. LIN und CIRC prüfen Position und Orientierung an jedem Ziel, CIRC zusätzlich Radius und Ebene im Regressionstest. Die aus FK-Punkten berechneten maximalen 3D-Abstände zum LIN-Segment betragen im Vergleich 53,46 mm, 0,00182 mm und 300,00 mm. Die Draufsichten verwenden einen gemeinsamen Maßstab. |
| Winkel und Geschwindigkeit | Die Float32-Zeitwerte des Plans werden in Three.js für den tatsächlichen Export verwendet und erneut gegen die Winkel- und Geschwindigkeitsgrenzen der geladenen URDF geprüft. Zu kurze Szenen fallen explizit durch. Die A1–A6-Anzeige der Referenz aktualisiert sich viermal pro Sekunde und verwendet die Winkelinterpolation und die lokale Intervallgeschwindigkeit des Plans. |
| Arbeitsstand | Gesperrte Python- und Node-Umgebungen auf Ubuntu 24.04, Ryzen 5 5600G. Grundstand mit 42 pytest-Tests, Ruff, TypeScript und beiden Smoke-Renders erfolgreich. Produktionsstand mit 43 pytest-Tests sowie Regressionsprüfungen für Radius, Handgelenkalternative und Textbänder. Zwei unabhängige Exporte liefern einen bytegleichen Plan und 19 bytegleiche GLBs. Aus jeder der 20 Szenen wurde ein technisches Still gerendert und auf erkennbare Bildausgabe geprüft. |
| Timing | 20 Szenen und 1.170.000 ms einschließlich Titelsequenz und Abschlusskarte. Der Einsprechtext umfasst 2.220 Wörter ohne Regieanweisungen. Die Pausen und die innere Choreografie der Szenen folgen der aufgenommenen und ausgerichteten Narration. |

## Geometrische Prüfung Pick-and-Place

Die URDF-Kollisionsnetze sind Hüllgeometrie des versionierten Modells. Pro Link umschließt eine linklokale Box alle STL-Vertices. Die Box folgt in jedem der 391 Keyframes demselben Forward-Kinematik-Pfad wie das Mesh. Als Testachsen dienen die Flächennormalen beider Boxen und deren paarweise Kreuzprodukte. Die größte positive projizierte Lücke ist eine Untergrenze für den Abstand der getesteten Geometrien an diesem Keyframe. Bei überlappenden Hüllboxen ist für die enthaltenen Meshes ein detaillierterer Test erforderlich.

Stationen, Greifer und Werkstück sind schematische Quader. Ihre Maße und Positionen stammen aus denselben Planwerten wie im GLB. Der TCP-Markierungszylinder in den anderen Lehrszenen entfällt in den Greifszenen. Die an seiner Stelle gezeigte Montage und die Backen sind Bestandteil der Prüfung. Die zwei Platten liegen geometrisch bündig auf ihren Trägern. Der Werkstück folgt dem TCP zwischen Greifen und Lösen und liegt davor und danach an der jeweiligen Station.

| Paargruppe | Kleinste Untergrenze über alle geprüften Posen |
| --- | ---: |
| Roboterlinks ↔ Stationskörper und Platten | 127,55 mm |
| Roboterlinks ↔ Werkstück | 83,55 mm |
| Greifer einschließlich Backen ↔ Stationskörper und Platten | 17,00 mm |
| Greiferkörper ↔ Werkstück | 35,50 mm |
| Werkstück ↔ Träger unter den Platten | 18,00 mm |
| Vorgesehene Kontakte Backen ↔ Werkstück und Werkstück ↔ Platte | 0 mm im numerischen Kontaktband von 0,01 mm |

Diese Befunde gelten für die aufgelisteten Paargruppen an den abgetasteten Posen. Zwischenzustände, Roboter-Selbstkollision, Montagekontakte zum Arm, Dynamik, Reibung und externe Hindernisse werden durch diese Methode nicht abgesichert. Abstände dienen der Modell- und Bildprüfung. Modelllimits sind keine Freigabe für einen realen Betrieb.

## Abnahmekriterien der offenen Issues

| Issue | Erreicht | Offen für die Abnahme |
| --- | --- | --- |
| #30 | Fach- und visuelle Demonstratorfreigabe, vollständige lokale Szenenfassung und Charon-Narration | Vorschau- und Exportfreigabe |
| #31 | Fachfreigabe für 20 Szenen und Abgleich mit der tatsächlichen Narration. Gesamtzeit 19:30 | Menschliche Kontrolle der wissenschaftlichen Verständlichkeit im vollständigen Video |
| #32 | Versioniertes Modell mit Lizenz, URDF, DAE und STL. Lokaler Import und Export ohne Download geprüft | Marken- und institutionelle Freigabe, gegebenenfalls weitere Wiederverwendung des Importcodes |
| #33 | FK/DH/Jacobi/IK inkl. voller Pose bei gleichem Ziel und unterschiedlichem Handgelenk validiert | Endgültige Bildprüfung der Singularitäts- und Frame-Erklärung |
| #34 | Geprüfte Pfade, Keyframe-Zeiten, Punktwolke und lokale Abstandsuntergrenzen. Gemeinsame Skalen und laufender Zeitcursor für die A1-Winkel- und Geschwindigkeitskurven in PTP, LIN und CIRC | Prüfung der sichtbaren Endfassung |
| #35 | 75-Sekunden-Demonstrator gerendert, gemessen und visuell freigegeben | Integrierte Sichtung der Vollfassung |
| #36 | Greifmotive mit Totale und Nahansicht, A1–A6 an gesprochenen Achsennamen verankert. Kettenansicht, projizierte Bezugssysteme, Stichprobenwolke und A1-Modellgrenze | Freigabe von Bild und Fachbeschriftungen in der vollständigen Vorschau |
| #37 | 2R-Projektion und zwei IK-Lösungen mit Reichweitenring, alternative Handgelenkstellungen, Singularität und zeitcodierte DH-Operationen. DH- und URDF-Frames getrennt dargestellt | Vorschaufreigabe der fachlichen Vermittlung und Lesbarkeit |
| #38 | PTP/LIN/CIRC einzeln und im Maßstabsvergleich, A1-Diagramme mit Zeitcursor, Greifphasen und Steuerungskette | Vorschaufreigabe der zeitlichen Dramaturgie |
| #39 | Freigegebene Charon-Stimme über OpenRouter, 57 WAV-Passagen, WhisperX-Zeitmarken und separate überprüfte SRT | Hör- und Untertitelfreigabe in der vollständigen Vorschau |
| #40 | Vollständige lokale Charon-Vorschau, separate SRT, FFprobe, Bild- und Tonprüfungen, Tests und Render-Smoke | Menschliche Vorschau- und Exportfreigabe, Publishing-Paket und endgültige Sichtprüfung |

## Modellabgleich für den Demonstrator

Die beiden exportierten Kameraansichten verwenden getrennte Rendergruppen. Die TCP-Transformationen der zwei 6R-Winkelvektoren unterscheiden sich im Modell um höchstens 3,1 · 10⁻¹⁶ je Matrixeintrag. Die identische Startperspektive und die Winkelbeschriftung erlauben einen direkten Vergleich, die zweite Blickrichtung zeigt die Geometrie des Handgelenks aus einem anderen Winkel.

Die Zeitstempel aller 18 Gelenkspuren der Vergleichs-GLB wurden aus der Datei ausgelesen. Sie stimmen mit dem validierten Float32-Plan überein. Der Rückvergleich der drei A1-Kurven mit den tatsächlichen Quaternionen der GLB ergibt maximal 2,4 · 10⁻⁶ Grad für die Winkel und 7,0 · 10⁻⁵ Grad pro Sekunde für die Intervallgeschwindigkeit. Das sind Differenzen zwischen numerischen Darstellungen desselben Rechenmodells.

## Gerenderter Demonstrator und Sichtprüfung

| Prüfung | Ergebnis |
| --- | --- |
| Laufzeit und Spuren | FFprobe meldet 75,000 s, 2.250 Bilder, 1920 × 1080 bei 30 fps und genau eine H.264-Bildspur. Der Demonstrator ist stumm. |
| Renderleistung | Ubuntu 24.04, Ryzen 5 5600G, Chromium/`swangle` und drei parallele Renderseiten. `/usr/bin/time -v` meldet 3:53,91 min und eine maximale Resident-Set-Größe von 1.016.636 KiB für den gemessenen Aufruf. Der RSS-Wert summiert die Browserprozesse nicht. Dateigröße 27.874.120 Byte. |
| Technische Sichtung | Die komplette Datei wurde mit FFmpeg dekodiert. Aus dem MP4 wurden Bilder unmittelbar vor und nach den Szenengrenzen bei 00:20, 00:35, 00:47 und 01:00 sowie dem Diagrammwechsel bei 01:06 extrahiert und visuell geprüft. |
| Motive | In den Greifstichproben bleiben Sockel, Backen und Werkstück sichtbar. Konfiguration A und B sind getrennt und beschriftet, der Beginn zeigt dieselbe Kameraperspektive. DH zeigt jeweils die aktuelle Operation. Die PTP-, LIN- und CIRC-Ansichten sowie Winkel- und Geschwindigkeitskurven tragen gemeinsame Skalen und einen laufenden Marker. |
| Lokales QA | 43 pytest-Tests, Ruff, TypeScript und beide Render-Smoke-Tests bestanden. Der erweiterte 3D-Smoke-Test rendert sowohl die Bahn- als auch die Gelenkdiagramme. |
| SHA-256 | `30ba4154e86bab9755396d3c17c379a585d8147afcb1b31c8463c95bb44c5222` |

Der lokale Ausgabeordner des Demonstrators enthält `kontaktbogen.jpg`, `schnittpruefung.jpg`, `ffprobe.json`, `modellabgleich.json`, `render-ressourcen.txt` und `SHA256SUMS`. Diese Prüfungen beziehen sich auf die fünf Demonstratorszenen.

## Narration und Untertitel der Vollvorschau

- Anbieter und Modell wurden im TTS-Manifest pro Passage verifiziert. Charon, `google/gemini-3.8-flash-tts` über OpenRouter. Alle 57 Passagen liegen separat als PCM-WAV mit 24 kHz und einem Kanal vor. Die Charon-Audiofreigabe schließt den TTS-Aufruf ein, die Veröffentlichung ist ein separater Freigabepunkt.
- Die Abmischung verwendet das unveränderte Sprechtempo aus den WAV-Passagen und verteilt Pausen auf die Regieabschnitte. WhisperX hat die 2.220 Wörter am freigegebenen Text ausgerichtet. Eine unabhängige ASR-Kontrolle der Aufnahmen ergab im Tokenvergleich 96,4 Prozent Übereinstimmung vor der Normalisierung von Zahlen, Einheiten und Zusammenschreibungen. Die SRT übernimmt die freigegebene Schreibweise, etwa Denavit–Hartenberg und TCP.
- Das gemasterte Review-WAV dauert 1.170,000 s. Integrierte Lautheit −18,3 LUFS und True Peak −1,0 dBTP. SHA-256 `34813cbc4188a6ae4d4f8a1742f50b2e1a204e8c1b30ba47b3a803cfd42505bd`.
- Die 257 SRT-Cues enthalten alle 2.220 Wörter in der freigegebenen Reihenfolge. Die Textzeilen sind auf zwei Zeilen mit je höchstens 42 Zeichen verteilt. Jede Einblendung dauert mindestens 0,9 s. Die Cues überlappen nicht. Der Median der Lesedichte liegt bei 17,6 Zeichen pro Sekunde. Drei Cues liegen wegen dicht gesprochener Passagen etwas über 22 Zeichen pro Sekunde.
- Die Gesamtzeit von 19:30 blieb erhalten. Der Abschnittswechsel von DH zu DH/URDF liegt nach der Audioanpassung bei 14:42,820. Die DH-Operationen und die A1–A6-Schritte folgen den ausgerichteten Wortanfängen. Die Singularitätsmarke erscheint bei der gesprochenen Stelle zur gemeinsamen Achsgeraden.

## Zuspielung und Barrierefreiheit

Die Vorschau nutzt die isolierte Variante `review-barrierearm`. Das Lehrlayout reserviert am unteren Bildrand 16 Prozent für optional zugeschaltete SRT. Damit stehen die Beschriftungen und die Untertitel in unterschiedlichen Bildbereichen. In den Renderstichproben zeigen sich die Matrixblöcke, die absoluten Handgelenkwinkel sowie die Diagrammwerte oberhalb der Untertitel. Der Untertitelabstand gilt für die geprüfte zweizeilige Darstellung. Player können Text anders positionieren oder skalieren.

## Prüfprotokoll der vollständigen MP4

Das lokale Prüfmaterial liegt in `data/renders/industrierobotik-grundlagen/review-charon-2/`. `Industrierobotik-Vorschau-Charon.mp4` und die gleichnamige SRT bilden den nächsten menschlichen Freigabepunkt. `teile/Industrierobotik-Animatic-ohne-Ton.mp4` enthält dieselben 20 Szenen ohne Narration.

| Prüfung | Befund |
| --- | --- |
| Container und Laufzeit | FFprobe meldet exakt 1.170,000 s und 17.550 Bilder. Eine H.264-Bildspur in 1280 × 720 bei 15 fps und eine AAC-Tonspur mit 24 kHz mono, beide ab 0,000 s. Der MP4-Container enthält keine Untertitelspur. Die Vorschau rendert die Fachbeschriftungen und lässt die Sprachuntertitel als separate SRT. |
| Renderleistung | Fünf Renderabschnitte mit Chromium/`swangle` und fünf parallelen Renderseiten. Die Summe der fünf mit `/usr/bin/time -v` erfassten Wandzeiten beträgt 28:39,57 min. Der höchste gemessene RSS beträgt 955.108 KiB pro Renderaufruf. Die Messung summiert die Browserprozesse nicht. Die MP4 umfasst 127.099.185 Byte. |
| Vollständige Dekodierung | FFmpeg dekodierte beide Spuren fehlerfrei. FFprobe und Hashes sind in `ffprobe.json` und `SHA256SUMS` dokumentiert. |
| Bildprüfung | Aus der fertigen MP4 wurden Stichproben aller 20 Szenen und die Bilder unmittelbar vor und nach allen 19 Szenengrenzen kontrolliert. `Kontaktbogen-aus-Vorschau.jpg` und die zwei Schnittbögen sichern den Nachweis. Zusätzliche Vollbildproben zeigen Matrix, IK, DH, Bahndiagramme und das Greif-Finale. |
| Synchronisation | Für jede der 20 Szenen wurde eine hörbare Sekunde aus dem dekodierten AAC mit dem gemasterten WAV korreliert. Maximaler Versatz 0 Samples auf dem 24-kHz-Raster, kleinster Korrelationskoeffizient 0,999785. Details in `synchronpruefung.json`. Die Wortanker der Bildanimationen stehen im [Storyboard](storyboard.md#wortanker-der-charon-vorschau). |
| Untertitelansicht | Bei 14 Zweizeilern wurde die separate SRT lokal auf Bilder der fertigen MP4 gelegt. Der Pixelvergleich ergab in allen 14 Stichproben einen unveränderten Lehrbereich. `untertitel-layoutpruefung.json` und fünf Vollbildproben dokumentieren den Test. |
| Reproduzierbarkeit und Tests | Szenenplan und alle 19 aktualisierten GLBs aus einem zweiten unabhängigen Lauf sind byteidentisch. Manifestvalidierung, 43 pytest-Tests, Ruff, TypeScript und beide Render-Smoke-Tests sind lokal erfolgreich. Der 3D-Smoke-Test prüft auch den freien Untertitelbereich. |
| SHA-256 · MP4 | `c17696e9f28f5edfa3bd7ae6254950c36e8917cea3684affa0ff9875f96200fc` |
| SHA-256 · SRT | `99f406052eda780c9d1cfb6d63bc77ce9c12af82af47d8706c64228ac224803a` |

Die redaktionellen Lehrpausen reichen in der aktuellen Mischung bis rund elf Sekunden. Die Vorschaufreigabe umfasst auch deren Wirkung und die Aussprache der Fachbegriffe.
