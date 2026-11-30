# Messgeometrie · Millimeter war gestern

| Zeit | Bildkorrektur |
| --- | --- |
| 00:06 bis 00:41 | Der Scanner steht rund 37 cm über der oberen Ebene. Das Werkstück ist quer zur Scanrichtung etwa 18 cm breit und hat 4,5 cm Höhenunterschied. Die Nahaufnahme zeigt den Abstand und den Knick der Scanlinie an der Schräge. |
| 01:45 | Die Beschriftung der absoluten Bahngenauigkeit ist mit der gezeichneten Abweichung zwischen Sollbahn und mittlerer Istbahn verbunden. |
| 02:24 und 03:15 | Bezugslinien zeigen auf Kamerakopf und Lichtschnittscanner. Die Kamera hält während der Beschriftungen ihre Position. |
| 02:36 und 15:06 | Der neue Blickwinkel hält die gestrichelten Sichtlinien vor dem Hintergrund und abseits der Silhouette des Roboterkörpers. |
| 08:01 bis 08:17 | Die LED am Kamerakopf und die aufgehellte Zielmarke verdeutlichen die gerichtete Beleuchtung. Ein beschrifteter Lichtkegel zeigt schematisch die Ausbreitungsrichtung. |

Das Three.js-Modell übernimmt das Werkstück mit zwei Ebenen und Schräge aus der [Bildkorrektur](../bildkorrektur/bildkorrektur.md). Der rote Lichtschnitt folgt dem Schnitt der Laserebene mit den drei Flächen. Die Prüfung beim GLB-Export stellt über die ganze Fahrt sicher, dass die Werkstückflächen im gewählten Arbeitsabstand und innerhalb des gewählten Laserfächers liegen. Profilbreite und Arbeitsabstand sind für dieses illustrative Beispiel dimensioniert. Die [technischen Daten eines industriellen Profilscanners](https://www.keyence.com/products/measure/laser-2d/lj-x8000/specs/) dienen als Größenvergleich.

## Lokaler Export

```bash
REMOTION_BROWSER_EXECUTABLE=/usr/local/bin/chromium node episodes/kreutzer-dissertation/de/modelle.mjs --messgeometrie
python3 episodes/kreutzer-dissertation/de/varianten/messgeometrie/messgeometrie.py
uv run --locked owli validate episodes/kreutzer-dissertation/de/varianten/messgeometrie/episode.json
uv run --locked owli prepare episodes/kreutzer-dissertation/de/varianten/messgeometrie/episode.json
node episodes/kreutzer-dissertation/de/folge-rendern.mjs --messgeometrie --stichproben
node episodes/kreutzer-dissertation/de/folge-rendern.mjs --messgeometrie
```

Die Installation nutzt dieselben Ausgangsdateien wie der [Erstexport](../../export.md). Der Export nach `data/renders/kreutzer-dissertation/Millimeter-war-gestern-DE-Messgeometrie.mp4` verwendet die Bildzeitmarken und den Originalton der vorherigen Fassung. Die freigegebenen Untertitel liegen als gleichnamige separate SRT vor.

Beim lokalen Chromium-Export wurde `--disable-gpu-rasterization` gesetzt, nachdem ein Testbild gekachelte Beschriftungen gezeigt hatte. Three.js verwendet weiterhin den SwiftShader-Modus von Remotion.

Die fertige Datei dauert 19:58,433. Sie enthält genau eine H.264-Videospur in 1920 × 1080 bei 30 fps und die unveränderte AAC-Tonspur. Der technische Bildvergleich erfasst 227 Frames an allen 87 Szenengrenzen und weiteren Prüfpunkten. Die geänderten Motive wurden anhand von Einzelbildern aus der MP4 gesichtet. Die 358 Untertiteleinträge liegen separat vor. Validierung, 31 Pytest-Tests, Ruff und TypeScript waren erfolgreich. Die technischen Prüfdaten stehen in `pruefergebnisse-messgeometrie.json`.
