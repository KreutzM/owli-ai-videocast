# Visuelles Review der Charon-Vorschau · zweite Fassung

Die Überarbeitung bezieht sich auf den visuellen Review-Kommentar in PR #42 zum Stand `76a4bf3`. Die lokale Variante `review-vq2` verwendet den freigegebenen Charon-Master, dieselben 2.220 Wörter, die bestehenden WhisperX-Wortzeiten und die separate SRT. Die 20 Szenengrenzen und die Gesamtlaufzeit von 19:30 bleiben erhalten.

Kamera, Licht und 3D-Panel-Layout liegen in `2c63c68` (`framing.mjs`, `modelle-web.mjs`, `model-panels.ts`, `model.tsx`). Wortanker, wissenschaftliche Einblendungen, 2R-Diagramm und Referenzprüfungen liegen in `c3e0864` (`visual_review.py`, `plan.py`, `manifest.py`, `planar-fk.tsx`, `review_reference.py`).

## Findings und Nachweise

| Finding · Issues | Stand zur visuellen Prüfung | Nachweis und verbleibende Grenze |
| --- | --- | --- |
| VQ-01 · #35, #36, #37 | Größere Totale und getrennte Details für Pose/TCP und Singularität. Größere 2R-Grafik, Produktformeln und gleich große Bahn-Panels. Die Untertitelzone bleibt 16 Prozent hoch. | Vorher/Nachher bei 04:45, 07:20, 08:40 und 18:19. Zweizeilige SRT in 1080p und 720p. Größe und Rhythmus der vollständigen Folge benötigen Sichtabnahme. |
| VQ-02 · #32, #36, #40 | `framing.mjs` projiziert lokale Mesh-Grenzen mit animierten Modelltransformationen und dem Kamera-Seitenverhältnis des tatsächlich verwendeten Panels. Totalen und Detailmotive haben eigene Prüfmengen. | Angleichung an Kamera- und Bewegungs-Keyframes sowie Viertelsekundenproben. `Referenzpruefung.json` führt die gemessenen Projektionsgrenzen je Panel. 04:45 und 12:24 zeigen Sockel, Roboter und separat das Werkzeug beziehungsweise Handgelenk. In den Greif-, Handgelenk- und IK-Details ist der Rest des Arms bewusst angeschnitten. Endliche Stichproben sichern keine kontinuierliche Frustum- oder Verdeckungsanalyse. |
| VQ-03 · #31, #36, #37, #38, #39 | Wortanker für Kette, Frames, TCP, FK, Singularität, DH, PTP/LIN/CIRC und Finale. Mit ihnen wechseln Lehrhinweis, aktive Geometrie, Projektionsstufe oder Formelteil. TCP-Drehung und A3-Beispiel verwenden dieselben Gelenk- und Geschwindigkeitsprüfungen wie der bestehende Export. | Beispiele in `09-fk2r-herleitung.mp4`, `11-fk6r-gelenkbewegung.mp4` und `08-finale.mp4`. Längere ruhige Einstellungen bleiben dort möglich, wo die Erklärung eine Ablese- oder Lehrpause vorsieht. Ein Teil der zusätzlichen Beats verwendet Fachhinweise über der bestehenden Animation. |
| VQ-04 · #35, #40 | Framing-Prüfung beim GLB-Export, gemessene Labelbreiten und Panel-Grenzen, separate Untertitelzone und validierte Diagrammzeiten. | Full-HD-Vorher/Nachher-Stills, Detailstills und Clips. `review_reference.py verify` kontrolliert Projektionsdaten, Tracks und den Lernbereich bei zugeschalteter SRT. Die Illustrationen in voller Bewegung bleiben der Sichtabnahme der Vollvorschau vorbehalten. |
| VQ-05 · #33, #37 | Große, aus 2R-Kinematik berechnete Vektorgrafik. Relative q₂-Drehung, L₁/L₂, farbgleiche Projektionen und Formelterme, animierte Zahlen und TCP. | 07:20 zeigt die Winkelkonvention, 07:46 die Projektionen und 07:59 die Kontrolle mit q₁ = 35° und q₂ = 55°. Für das Kontrollbeispiel ist x₂ = 0 m und y₂ = 0,7 m. |
| VQ-06 · #33, #37 | Transparentes Modell mit Gelenkorten und aktiver Bezugstriade, A₁ bis A₆ und fester TCP-Faktor. Ein isolierter A3-Ausschlag bewegt die nachfolgende Kette am ausgerichteten Sprecherwort. | 08:40 und 09:44. Die Triaden des 6R-Überblicks zeigen die URDF-Kette. Die getrennte DH/URDF-Szene und der bestehende FK-Test weisen die gleiche Endpose nach. |
| VQ-07 · #33, #37 | Größere Triaden, vorheriger transparent dargestellter Frame, Bögen und Verschiebungspfeile mit Wert und zugehörigem Faktor der klassischen DH-Konvention. In der Folgeszene erscheint Zeile 3 aus der versionierten ABB-DH-Tabelle. | 13:25 und Detailbilder bei 13:33,5, 13:38,5, 13:43 und 13:50. Die vier kausalen Faktoren stehen symbolisch im Bild. Ausgeschriebene 4×4-Matrizen würden das geometrische Beispiel und die Lesbarkeit im reservierten Bereich belasten. |
| VQ-08 · #33, #37 | Totale plus Makro. Bei q₅ = 0 wird eine gemeinsame Achsgerade sichtbar. Der Lehrhinweis verbindet die gleiche Jacobi-Spalte mit dem Rangverlust und hält fest, dass die Pose erreichbar ist. | Um 12:23,441 werden die getrennten Markierungen zur gemeinsamen Linie. Numerischer Jacobi-Test und `05-singularitaet.mp4`. |
| VQ-09 · #34, #38 | Drei gleich große Panels mit denselben Kameraparametern, markergeführte XY-Bahnen und vorhandene A1-Winkel- und Geschwindigkeitsdiagramme. | 18:19 und 18:25,8. Unveränderte Abstände der 3D-Pfade zur LIN-Strecke. PTP 53,5 mm, LIN <0,01 mm, CIRC 300,0 mm. Eine zusätzliche Überlagerung wurde zugunsten der drei direkt zuordenbaren Ansichten zurückgestellt. |
| VQ-10 · #35, #38 | Wärmeres Hauptlicht, kühleres Konturlicht und lokale weiche Bodenkontaktflächen im vorhandenen Three.js-Renderer. Abschließende Greifsequenz mit schrittweise eingeblendeter Steuerungskette. | Vorher/Nachher bei 00:08 und 18:56. Der Bodenkontakt ist eine grafische Hilfestellung. Physikalische Schatten und eine neue Renderpipeline waren für diesen Review-Schritt nicht erforderlich. |

Die optionale Schichtung der Punktwolke, ein Kreissektor für Gelenkgrenzen, eine weitere Version der 2R-IK-Grafik und eine erweiterte Abschlusskarte bleiben Vorschläge für die folgende visuelle Runde. Sie verlangen zusätzliche Szenenarbeit und sind für die Abnahme dieser Referenzen nachrangig.

## Technische Nachweise

- 16 der 19 Modell- und Diagrammszenen enthalten geometrische Framing-Prüfungen. In 23 Panels mit insgesamt 9.691 Zeitstichproben ist der größte normierte Abstand vom Bildzentrum 0,893 auf einer Achse mit Rand bei 1. Die Punktwolke und die rein ebenen Darstellungen folgen ihrer eigenen Diagrammkomposition.
- Die Planwerte für PTP, LIN und CIRC, ihre Keyframe-Uhren, die Greifgeometrie und die Arbeitsraumstichprobe sind gegenüber der vorherigen Vollvorschau gleich. Die 19 GLBs und der aktualisierte Szenenplan sind bytegleich reproduzierbar. Die SRT der isolierten Variante ist bytegleich mit der vorherigen vollständigen SRT.
- Manifestvalidierung, 44 pytest-Tests, Ruff, TypeScript und beide Render-Smoke-Tests erfolgreich.
- Die zwölf Full-HD-Referenzclips umfassen 2.670 Bilder und wurden vollständig dekodiert. FFprobe bestätigt pro Clip eine H.264-Spur bei 30 fps und eine AAC-Spur. In elf hörbaren Stichproben lag der Versatz zum Charon-Master bei 0 Samples auf dem 8-kHz-Prüfraster. Die kleinste Korrelation betrug 0,999104. Der zwölfte Clip zeigt eine vorhandene Lehrpause.
- In 28 Überlagerungsproben in Full HD und 720p bleiben die Bildpixel oberhalb der Untertitelzone unverändert. Drei Kontaktbögen `Bewegungsstichproben-*.jpg` zeigen Anfang, Mitte und Ende der zwölf Clips. Darunter sind der TCP-Schnitt, die DH-Schritte, der Übergang zu den A1-Kurven und die Werkstückablage.

## Lokales Prüfmaterial und Reproduktion

`data/renders/industrierobotik-grundlagen/review-vq2/` enthält `Vorher-Nachher.jpg`, Full-HD-Stills, kurze H.264/AAC-Clips mit der Charon-Narration, SRT-Spielerproben und `Referenzpruefung.json`. Der Ausgangsfilm liegt weiterhin in `review-charon-2/`. Die Clips verwenden ihre ursprünglichen Szenenzeitpunkte. Eine neue vollständige Vorschaufassung folgt erst nach menschlicher Freigabe dieser Referenzen.

Aus dem Repository-Stamm mit den vorhandenen gesperrten Abhängigkeiten ausführen.

```bash
export REMOTION_BROWSER_EXECUTABLE="$(command -v chromium)"
EP=episodes/industrierobotik-grundlagen/de
MIX=data/audio/industrierobotik-charon-1/abmischung-2
ASSETS=data/scene-assets/industrierobotik-review-vq2
uv run --locked python "$EP/plan.py" --production --timings "$MIX/timings.json" --cues "$MIX/cues.json" --visual-review "$MIX/corrected.words.json" --output-dir "$ASSETS"
ROBOTIK_OUT="$ASSETS" node "$EP/modelle.mjs"
uv run --locked python "$EP/manifest.py" --variant review-vq2 --assets-dir "$ASSETS" --audio "$MIX/Industrierobotik-Charon-DE-Review.wav" --captions "$MIX/review-captions.json"
uv run --locked owli validate "$ASSETS/episode-review-vq2.json"
uv run --locked owli prepare "$ASSETS/episode-review-vq2.json"
uv run --locked python "$EP/review_reference.py" stills
uv run --locked python "$EP/review_reference.py" clips
uv run --locked python "$EP/review_reference.py" verify
```
