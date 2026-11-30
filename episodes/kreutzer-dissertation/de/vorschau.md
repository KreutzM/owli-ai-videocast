# Vorschau · Millimeter war gestern

Die Originalzeit bleibt die Grundlage für die Einstellungswechsel und Beschriftungen. Vier Ausschnitte des freigegebenen Storyboards werden für die Vorschau auf die jeweils nächste volle Videoframe-Grenze bei 30 fps gelegt.

| Datei | Bereich im Originalton | Prüfschwerpunkt |
|---|---|---|
| `01-einstieg.mp4` | 00:00.000–00:27.883 | Gekennzeichnetes Titelmotiv, Kamerafahrt zur Messfahrt, Soll- und Istbahn |
| `02-auge-in-hand.mp4` | 02:17.564–02:52.528 | Werkzeugflansch, Kamerakopf und Lichtschnittscanner, ortsfeste Zielmarken, 6D-Pose und zeitgestempelte Zuordnung |
| `03-kameraanordnung.mp4` | 12:28.726–13:12.983 | Vergleich 90° und 120°, drei Ortskoordinaten und drei Drehwinkel |
| `04-simulationsergebnisse.mp4` | 13:23.573–14:24.525 | Originalabbildung 14, Richtigkeit und Präzision, getrennte Einheiten, Einordnung gegenüber der Roboterbahngenauigkeit |

Die lokale Wiedergabeseite liegt unter `data/Dissertationen/Kreutzer/pruefung/vorschau/index.html`. Jede MP4-Datei erhält eine eigene SRT-Datei mit relativen Zeiten für den jeweiligen Ausschnitt. H.264 bei 1280 × 720 und 30 fps sowie AAC-Mono liefern die Bild- und Tonspuren. Die optionalen Untertitel im Browser verwenden dieselben Cues.

## Vorschau neu erzeugen

Aus dem Repository-Stamm ausführen. Das Originalaudio liegt als unveränderte Kopie unter `data/audio/kreutzer-dissertation-de.m4a`. Die geprüfte Wortausrichtung liegt lokal unter `data/alignment/kreutzer-dissertation-de/kreutzer-dissertation.json`. Das Manifest `vorschau.json` verwendet die Originalzeit und enthält nur Szenen für die Vorschauausschnitte.

```bash
REMOTION_BROWSER_EXECUTABLE=/usr/local/bin/chromium node episodes/kreutzer-dissertation/de/modelle.mjs
python3 episodes/kreutzer-dissertation/de/diagramme.py
uv run --locked owli prepare episodes/kreutzer-dissertation/de/vorschau.json
node episodes/kreutzer-dissertation/de/vorschau-rendern.mjs
```

Der Renderbefehl nimmt optional den Dateinamen eines Ausschnitts ohne Dateiendung entgegen. `--stills` rendert Einzelbilder an repräsentativen Zeitmarken. Remotion zeichnet die Bilder, FFmpeg übernimmt den Ausschnitt aus der Originaldatei anhand der zugehörigen Videoframes.

## Geprüfte Aussagen

- Die 120° beziehen sich auf die optischen Achsen der drei planaren Kameras. Die verglichene Zwei-Kamera-Anordnung ist im Modell orthogonal.
- Die Positionsabweichungen von 34 und 23 µm und die Orientierungsabweichungen von 55 und 49 µrad gehören zu den beiden simulierten Referenzplattenvarianten. Die Grafik unterscheidet diese Werte von der Positionsstreuung mit 8 µm und der Orientierungsstreuung mit 9 µrad.
- Die Abbildung des XYZ-Lineartisches zeigt den dokumentierten Versuch. Die Three.js-Zelle ist eine Illustration des Einsatzprinzips. Die Ergebnisgrafik weist die Zahlen der Simulation aus.

## Prüfergebnisse

- Vier MP4-Dateien mit jeweils genau einer H.264- und einer AAC-Spur geprüft. Die Spurprüfung und das vollständige Dekodieren mit FFmpeg liefen fehlerfrei. Der Originalton ist mono. Untertitel stehen getrennt bereit.
- Den Ton an 16 Zeitpunkten mit der Originaldatei verglichen. Gemessener Versatz 0 ms bei 0,125 ms Messauflösung. Die Verschiebung zwischen Schnittzeitpunkt und zugehöriger Originalzeit wurde für jeden Ausschnitt separat berücksichtigt.
- Den Wechsel der Kameraanordnung und die Freischaltung der Orts- und Drehachsen im gerenderten Video kontrolliert. Die Einblendungen für die letzten beiden Begriffe wurden nach dem ersten Render an die Wortzeitmarken gesetzt und erneut gerendert.
- Werte, Einheiten und Zuordnung zu den Referenzplatten anhand von Tabelle 19 überprüft. Die geprüften Clip-Metadaten und Audiosynchronisationswerte stehen lokal in `vorschau/pruefergebnisse.json`.
- Manifestvalidierung, 30 Pytest-Tests, Ruff, TypeScript und der Remotion-Smoke-Test waren erfolgreich.
