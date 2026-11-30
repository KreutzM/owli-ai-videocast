# Export · Millimeter war gestern

Die [Fassung mit Roboterfahrt](varianten/roboterfahrt/roboterfahrt.md) ist die freigegebene Grundlage. Die [Fassung mit IncluLearn.ai-Projektbranding im Dark Mode](varianten/inclulearn-dark-projektbranding/branding.md) ergänzt die dunklen Vor- und Nachspanntafeln und die Förderansage. Die folgenden Angaben dokumentieren den ersten vollständigen Export.

Das Episodenmanifest enthält 87 aufeinanderfolgende Einstellungen, darunter 33 Three.js-Einstellungen. Es setzt die 51 Passagen des freigegebenen Storyboards anhand der Wortzeitmarken in Bildwechsel und technisch beschriftete Szenen um. Der Titel und die Quellenangabe stehen über dem Originalton. Der Abspann nennt die Universität Clausthal und die Technische Hochschule Mittelhessen als Entstehungskontext. Die Dissertation führt in ihrer Danksagung ein Stipendium der Johannes-Hübner-Stiftung Gießen für das Forschungsvorhaben an.

## Lokale Dateien

- `data/renders/kreutzer-dissertation/Millimeter-war-gestern-DE.mp4`
- `data/renders/kreutzer-dissertation/Millimeter-war-gestern-DE.srt`
- `data/renders/kreutzer-dissertation/pruefergebnisse.json`

Die separate SRT übernimmt die freigegebenen Wörter, setzt deutschsprachige Untertitel und kennzeichnet den unklaren Satzanfang bei 18:07. Die Filmdatei setzt `burnCaptions` auf `false` und enthält fachliche Beschriftungen im Bild.

## Reproduzieren

Aus dem Repository-Stamm ausführen. Das Skript lädt URDF und DAE-Dateien standardmäßig aus dem [ABB-IRB-2400-Modell](../../../assets/models/abb-irb2400/README.md). Lokal werden der Originalton unter `data/audio/kreutzer-dissertation-de.m4a` und die per SHA-256 abgesicherte, freigegebene Wortausrichtung unter `data/alignment/kreutzer-dissertation-de/kreutzer-dissertation.json` erwartet.

```bash
REMOTION_BROWSER_EXECUTABLE=/usr/local/bin/chromium node episodes/kreutzer-dissertation/de/modelle.mjs
python3 episodes/kreutzer-dissertation/de/diagramme.py
python3 episodes/kreutzer-dissertation/de/grafiken.py
uv run --locked owli validate episodes/kreutzer-dissertation/de/episode.json
uv run --locked owli prepare episodes/kreutzer-dissertation/de/episode.json
node episodes/kreutzer-dissertation/de/folge-rendern.mjs --stichproben
node episodes/kreutzer-dissertation/de/folge-rendern.mjs
uv run --locked python episodes/kreutzer-dissertation/de/untertitel.py
```

Remotion setzt den Film auf die Bildgrenzen bei 30 fps. Die Bildfolge rendert jede bewegte Einstellung mit voller Bildrate und verwendet auf unveränderten Abschnitten das zuletzt gerenderte Bild. Der Cache hängt vom Manifest, den Bilddateien und dem Renderer ab. FFmpeg kodiert das Bild in H.264 und übernimmt die vorhandene AAC-Spur des Podcasts. Bild- und Tonspur beginnen bei 0.

## Prüfergebnisse

- Laufzeit 19:58,433. Das MP4 enthält genau eine H.264-Videospur mit 1920 × 1080 bei 30 fps sowie genau eine AAC-Tonspur mit 44,1 kHz in Mono. FFmpeg hat Bild und Ton vollständig dekodiert.
- Originaldatei und Export haben identische AAC-Pakete und identische dekodierte PCM-Samples. Beide Spuren beginnen bei 0. Die Bildspur endet durch die Videoframe-Rundung rund 5 ms nach der Audiospur.
- 214 Frames aus der MP4-Datei mit den gerenderten Bildvorlagen verglichen. Die Stichprobe enthält Vorher-Nachher-Bilder an allen 86 Szenengrenzen. Ausschnitte mit 120°-Anordnung, Kalibrierung, Ergebniswerten und Quellenangaben visuell kontrolliert.
- 358 SRT-Einträge mit fortlaufenden Zeitmarken, höchstens zwei Zeilen je Eintrag und ohne Überschneidungen geprüft.
- Manifestvalidierung, 31 Pytest-Tests, Ruff, TypeScript und der Remotion-Smoke-Test waren erfolgreich.
- SHA-256 der MP4-Datei `c46007bb5acbd5300ce9ed0c4629248168b29a816f0ca19761c6d4b7e4f40cc1`.
