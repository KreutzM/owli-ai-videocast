# Bildkorrektur · Millimeter war gestern

| Zeit | Bildregie |
| --- | --- |
| 00:06.583 | Der ABB-Roboter führt einen Lichtschnittscanner. Das Werkstück zeigt zwei Ebenen mit einer Schräge dazwischen. Die Kamera nähert sich dem Werkstück. |
| 00:20.528 | Zwei unterschiedlich gezeichnete Kurven zeigen Soll- und Istbahn. Der Abstand ist schematisch vergrößert. |
| 00:33.950 | Die Nahaufnahme zeigt die Laserlinie über beide Ebenen und die Schräge. Das Three.js-Modell berechnet die Linie als Schnitt der Laserebene mit den Werkstückflächen. |
| 00:40.820 | Ein Vektordiagramm vergleicht korrekt und fehlerhaft im Raum positionierte Einzelprofile. |
| 01:00.067 | Diagramme erklären Position und Ausrichtung und führen von den Kamerabildern zur 6D-Pose. |
| 02:17.564 | Die Szene mit den ortsfesten Zielmarken beginnt. Der CPMS-Kamerakopf erscheint am Werkzeugflansch um denselben Scanner. Gestrichelte Sichtlinien verbinden den Kopf mit den Zielmarken. |

Die 3D-Szene nutzt die vorhandenen ABB-IRB-2400-Modelldaten. Scanner, Werkstück und CPMS-Kopf sind didaktisch vereinfachte Darstellungen. Das grundsätzliche Verfahren und die Profilregistrierung folgen Kreutzer (2016), Abb. 6, 10, 12 und 13 sowie Kap. 2.3. Die bestehende Kennzeichnung der KI-Illustrationen und ihr [Bildprotokoll](../../bildprotokoll.md) gelten auch für diese Fassung.

Die Überarbeitung räumt Beschriftungen an Bahnen und Zeitachsen frei, vergrößert den Abstand im Jakobimatrix-Diagramm und zieht die Kamera für die Kalibrierung zurück. Anmerkungen zu Messverfahren und Fertigungsfotos stehen in eigenen Bildbereichen. Podcast und SRT behalten ihre bisherigen Zeitmarken.

## Lokaler Export

Die folgenden Befehle laufen aus dem Repository-Stamm. Die Modell- und SVG-Quelldateien des [Erstexports](../../export.md) sind Voraussetzung.

```bash
REMOTION_BROWSER_EXECUTABLE=/usr/local/bin/chromium node episodes/kreutzer-dissertation/de/modelle.mjs --bildkorrektur
python3 episodes/kreutzer-dissertation/de/varianten/bildkorrektur/bildkorrektur.py
uv run --locked owli validate episodes/kreutzer-dissertation/de/varianten/bildkorrektur/episode.json
uv run --locked owli prepare episodes/kreutzer-dissertation/de/varianten/bildkorrektur/episode.json
node episodes/kreutzer-dissertation/de/folge-rendern.mjs --bildkorrektur --stichproben
node episodes/kreutzer-dissertation/de/folge-rendern.mjs --bildkorrektur
```

Die MP4 erscheint unter `data/renders/kreutzer-dissertation/Millimeter-war-gestern-DE-Bildkorrektur.mp4`. Die separate `Millimeter-war-gestern-DE-Bildkorrektur.srt` ist eine identische Kopie der freigegebenen SRT. Die erste MP4 bleibt unter ihrem eigenen Dateinamen erhalten.

Der Export dauert 19:58,433 und enthält eine H.264-Videospur mit 1920 × 1080 bei 30 fps sowie eine AAC-Tonspur. Die AAC-Pakete und dekodierten Audiosamples stimmen mit dem Original überein. Untertitel liegen separat als SRT vor. Die Sichtprüfung umfasste Einzelbilder aus allen 88 Einstellungen. Der technische Vergleich erfasste 214 Bilder einschließlich aller 87 Szenengrenzen. Die Kalibrierungsansichten bei 15:48 und 16:45 wurden nach der letzten Korrektur erneut an der MP4 geprüft. Die Prüfdaten stehen neben dem Export in `pruefergebnisse-bildkorrektur.json`.
