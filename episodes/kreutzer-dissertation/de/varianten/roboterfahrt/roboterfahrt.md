# Roboterfahrt · Millimeter war gestern

| Originalton | Bild |
| --- | --- |
| 00:06.583 bis 00:11.385 | Die Kamera bleibt in der Dreiviertelansicht. Basis, Schulter, Ellbogen und Handgelenk führen den Lichtschnittscanner aus einer zurückgezogenen Haltung in die Startposition am Werkstück. |
| 00:11.385 bis 00:20.528 | Der Roboter führt den ausgerichteten Scanner auf einer geraden, rund 25 cm langen Bahn. Die Laserlinie erscheint mit Beginn der Messfahrt und folgt dem Werkstückprofil. |
| 00:20.528 bis 00:48.085 | Soll- und Istbahn, Nahaufnahme des Lichtschnitts und die Registrierung der Profile erläutern die Bedeutung einer genauen Bahnmessung. |

Die Arbeitsabstände betragen wie in der [vorigen Fassung](../arbeitsabstand/arbeitsabstand.md) 220 mm zur oberen und 265 mm zur unteren Fläche. Die Zustellung interpoliert definierte Gelenkwinkel. Für die Messfahrt werden die Gelenkwinkel anhand der Werkzeugbahn berechnet und im GLB gespeichert. Der Export prüft die URDF-Grenzen für Winkel und Geschwindigkeit, den Mindestabstand und das Messfeld. Die separate Prüfung des exportierten Modells erfasste alle 418 Bewegungsbilder. Eine Dreiecksprüfung bestätigte den freien Weg des Roboters am Tisch.

Die Vorschau umfasst die ersten 48,1 Sekunden mit dem Originalton. Die Untertitel liegen separat als SRT vor. Das Episodenmanifest ändert den Modellpfad der ersten Roboterszene. Alle späteren Einstellungen, Texte und Zeitmarken stammen aus der vorigen Fassung.

## Vorschau erzeugen

```bash
REMOTION_BROWSER_EXECUTABLE=/usr/local/bin/chromium node episodes/kreutzer-dissertation/de/modelle.mjs --roboterfahrt
python3 episodes/kreutzer-dissertation/de/varianten/roboterfahrt/roboterfahrt.py
uv run --locked owli validate episodes/kreutzer-dissertation/de/varianten/roboterfahrt/episode.json
uv run --locked owli prepare episodes/kreutzer-dissertation/de/varianten/roboterfahrt/episode.json
node episodes/kreutzer-dissertation/de/folge-rendern.mjs --roboterfahrt --vorschau
```

## Vollständiger Export

Die Freigabe der Vorschau für den vollständigen Export erfolgte am 30. November 2026.

```bash
node episodes/kreutzer-dissertation/de/folge-rendern.mjs --roboterfahrt
```

Die Dateien liegen im Verzeichnis `data/renders/kreutzer-dissertation/`. Die vollständige Fassung hat den Dateinamen `Millimeter-war-gestern-DE-Roboterfahrt.mp4`. Die gleichnamige SRT enthält die freigegebenen Untertitel der vorigen Fassung.

Der Export dauert 19:58,433 und enthält eine H.264-Spur in 1920 × 1080 bei 30 fps sowie die unveränderte AAC-Spur. Die technische Prüfung verglich 641 Einzelbilder, darunter alle 418 Bilder der neuen Roboterfahrt und alle 87 Szenengrenzen. Die Laserlinie erscheint bei 00:11,400. Repräsentative Einzelbilder aus der fertigen MP4 wurden visuell geprüft. Manifestvalidierung, 31 Pytest-Tests, Ruff und TypeScript waren erfolgreich. Die technischen Ergebnisse stehen in `pruefergebnisse-roboterfahrt.json`.

Die abschließende visuelle Prüfung verwendet dekodierte Einzelbilder aus allen 88 Einstellungen. Ergänzende Stichproben zeigen den Beginn und das Ende der Roboterfahrt, die Einblendungen während des Kameraschwenks, die LED-Beleuchtung und die Zielmarken bei der Systemkalibrierung. Der Zahlenvergleich bei 14:18 weist im Bild ausdrücklich auf die verschiedenen Messgrößen hin. Aus der vorigen Sichtprüfung bleiben Verbesserungsmöglichkeiten bei kurzen Sichtlinien-Überlagerungen um 02:34 und 15:04, der Einblendung „Drei Kameras“ bei 12:42 und der Lesbarkeit einzelner Originaldiagramme in kleiner Wiedergabe.

SHA-256 der freigegebenen MP4 `5d3ccee10ec8510355c3ea4fe0af229c12993e7e3ab9f14b70df3711bc493256`.
