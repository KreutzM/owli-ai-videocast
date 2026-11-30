# Fach- und Produktionsprüfung · erster Freigabepunkt

Geprüfte Ausgangsbasis ist `main` bei `b3edb05` (PR #41). Der Produktionsbranch enthält den fachlichen Entwurf und die Referenzgestaltung. Das freigegebene Lehrvideo entsteht erst nach den vier Freigabepunkten.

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
| Timing | 20 Szenen und 1.170.000 ms redaktionelle Dauer. Der Einsprechtext umfasst 2.220 Wörter ohne Regieanweisungen. Bei etwa 145 Wörtern pro Minute bleiben insgesamt rund vier Minuten für kurze Pausen und visuelle Vertiefung. Die beiden dichtesten kurzen Abschnitte sind der 45-s-Einstieg und das 45-s-Kapitel zu den Gelenkgrenzen. Die reale Sprachdauer wird beim Einsprechen und Alignment geprüft. |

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
| #30 | Fachentwurf und reproduzierbare Referenzproduktion | Freigaben, vollständige Lehrfolge und Exportprüfung |
| #31 | 20 Szenen mit Lernziel, Text, Regie und Nachweis. Zeitbudget innerhalb der Obergrenze | Fachfreigabe mit Dozenten |
| #32 | Versioniertes Modell mit Lizenz, URDF, DAE und STL. Lokaler Import und Export ohne Download geprüft | Marken- und institutionelle Freigabe, gegebenenfalls weitere Wiederverwendung des Importcodes |
| #33 | FK/DH/Jacobi/IK inkl. voller Pose bei gleichem Ziel und unterschiedlichem Handgelenk validiert | Endgültige Bildprüfung der Singularitäts- und Frame-Erklärung |
| #34 | Geprüfte Pfade, Keyframe-Zeiten, Punktwolke und lokale Abstandsuntergrenzen | Vollständige Gelenkwinkel- und Geschwindigkeitsdiagramme sowie Prüfung der sichtbaren Endfassung |
| #35 | Aktualisierte Referenzstills und Bewegungstest, 75-s-Zeitachse durch Remotion vorbereitbar | Vollständiger hochwertiger Demonstrator und visuelle Freigabe |
| #36 | Greifmotive mit Totale und Nahansicht, Datenanzeige zu A1–A6 | Ausarbeitung von Kette, Frame-Labels, Workspace und Grenzen nach Freigabe |
| #37 | Validierte alternative 6R-Pose und DH-Operationsentwurf gerendert | Geplante 2R-/6R-Fallbeispiele, beschriftete DH- und URDF-Frames sowie redaktioneller Abgleich |
| #38 | Maßstabsgleicher PTP/LIN/CIRC-Vergleich und Greifphasen in der Referenz | Kurven mit Zeitcursor und endgültige Fassung der Steuerungskette |
| #39 | Einsprechtext vorgelegt, redaktionelle Zeitachse und Erklärpausen dokumentiert | Textfreigabe, Stimmentscheidung, Aufnahme, WhisperX und geprüfte SRT |
| #40 | Tests, Renderproben und reproduzierbare lokale Produktion | Vollständige Vorschau mit Originalnarration, Exportfreigabe, Packaging und endgültige Sichtprüfung |

## Prüfmaterial am Freigabepunkt

- [Sprechertext](sprechertext.md) und [Storyboard](storyboard.md) folgen denselben 20 Szenen-IDs.
- [Produktionsanleitung](README.md) beschreibt Referenzstills, Testclip und die vorbereitete 75-s-Fassung.
- Die Referenzprüfung bestätigte den sichtbaren Sockel in der Greiftotalen, klar erkennbare Backen und Werkstück in der Nahansicht sowie unterscheidbare Bahnen. Die abschließende Gestaltung des IK-Vergleichs braucht eine deutlicher isolierte zweite Handgelenkansicht. Zusätzlich bleiben X-/Y-/Z-Labels und Gelenkplots mit Zeitcursor als nächste didaktische Bausteine offen.
- Für eine fachliche Freigabe besonders prüfen: Notation von T, Wortwahl bei dexterem Arbeitsraum, der didaktische Wechsel zwischen 2R-Zielpunkt und vollständiger 6R-Pose sowie die Angabe der Modellgrenzen.
- Vorschlag für die Aufnahme ist eine menschliche Lehrstimme mit gezielten Formelpausen. Ziel ist zunächst eine kurze Sprechprobe für die dichten Passagen im Einstieg und die Umkehr der Kinematik. Die Entscheidung gehört zur Freigabe.
