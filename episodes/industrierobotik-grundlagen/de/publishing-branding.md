# Industrierobotik · Publishing mit IncluLearn.ai im Dark Mode

Die Fassung übernimmt den abgenommenen Lehrfilm aus `review-final/` und ergänzt die Dark-Mode-Tafeln nach dem [Dissertationsschnitt](../../kreutzer-dissertation/de/varianten/inclulearn-dark-projektbranding/branding.md). Der Auftraggeber hat die Nutzung des THM-Logos und die redaktionelle Zuordnung zu IncluLearn.ai bestätigt. Der Förderhinweis in Bild, Ton und Metadaten benennt das Projekt IncluLearn.ai als Fördergegenstand. Die wissenschaftlichen Quellen und die ABB-Modelllizenz bleiben im Lehrfilm erhalten und sind in der Paketbeschreibung aufgeführt.

| Zeit in der MP4 | Inhalt | Frames |
| --- | --- | ---: |
| 00:00–00:05 | Stummer Vorspann mit Titel, Studiengang, Owli-AI, IncluLearn.ai und THM | 150 |
| 00:05–19:35 | Freigegebener Lehrfilm mit vorhandener Charon-Narration | 35.100 |
| 19:35–19:37 | Stumm gehaltenes Schlussbild mit ABB-Modellhinweis | 60 |
| 19:37–20:15 | Projekt- und Fördertafel mit vorhandener Förderansage und anschließender Lesezeit | 1.140 |

Die Tafeln verwenden das horizontale Dark-Mode-Signet aus dem vorhandenen IncluLearn.ai-Logoarchiv, das Original der THM und die deutsche EU-Kofinanzierungsmarke. Die Förderansage stammt aus `assets/approved/inclulearn-branding/foerderhinweis.wav`. Für das Thumbnail rendert die vorhandene Serienkomposition einen Ausschnitt des ABB IRB 2400 aus Bild 240 des Hauptfilms.

## Lokale Ergebnisse

- `data/renders/industrierobotik-grundlagen/publishing/` enthält `Industrierobotik-Publishing-DE.mp4`, die gleichnamige SRT, `ffprobe.json`, das Prüfprotokoll, die Provenienzdateien und `SHA256SUMS`. Die vorliegenden Tafelsegmente `vorspann.mp4` und `nachspann.mp4` sowie `pause.mp4` sind Eingaben für den bytegleichen Nachbau.
- `Industrierobotik-Branding-Pruefclip.mp4` und die gleichnamige SRT zeigen 00:00–00:12 und 19:28–20:15 der Vollfassung. Der Ausschnitt wechselt bei 00:12 zum Ende der Folge. Im Prüfclip beginnt die Fördertafel bei 00:21.
- `data/publishing/industrierobotik-de/` enthält Video, separate Untertitel, Serien-Thumbnail, Beschreibung, Kapitel, YouTube-Metadaten, HTML-Transkript, Freigabecheckliste und Prüfsummen. Das Paket ist zur menschlichen Branding-Abnahme vorbereitet.

## Reproduktion

Vom Repository-Stamm mit der gesperrten Python- und Node-Umgebung, FFmpeg/FFprobe und lokal installiertem Chromium. Grundlage sind die freigegebene MP4 und SRT mit ihrer Provenienz, der vorhandene Charon-WAV-Master, die freigegebene Förderansage und die Branding-Tafeln. Die Skripte erwarten die Quellen an den dokumentierten Projektpfaden. Das Paket bindet Video, SRT und Thumbnail mit den SHA-256-Werten in `publishing.json`.

```bash
ep=episodes/industrierobotik-grundlagen/de
out=data/renders/industrierobotik-grundlagen/publishing
repro="${out}-nachbau"
export REMOTION_BROWSER_EXECUTABLE=/usr/local/bin/chromium

uv run --locked owli validate "$ep/publishing-projektbranding-episode.json"
uv run --locked python "$ep/publishing_assemble.py" --cards "$out" --hold "$out/pause.mp4" --out "$repro"
diff "$out/SHA256SUMS" "$repro/SHA256SUMS"
uv run --locked python "$ep/publishing_clip.py" --out "$repro"
uv run --locked owli publish-prepare "$ep/publishing.json" \
  --video "$repro/Industrierobotik-Publishing-DE.mp4" \
  --subtitles "$repro/Industrierobotik-Publishing-DE.srt" \
  --output data/publishing/industrierobotik-de-nachbau
uv run --locked python "$ep/publishing_verify.py" --out "$repro" \
  --package data/publishing/industrierobotik-de-nachbau
```

Um die Karten neu zu rendern, `uv run --locked python "$ep/publishing_cards.py" --out "${out}-tafeln"` ausführen und das neue Verzeichnis an `--cards` übergeben. Ohne `--hold` erzeugt der Assembler das Standbild aus dem letzten Hauptfilmframe. Er rendert dafür nur die 60 zusätzlichen Frames. `publishing_thumbnail.py` rendert das Serien-Thumbnail an einen frei wählbaren neuen JPEG-Pfad. Neu gerenderte Tafeln und Standbilder können je nach Chromium- und Encoder-Version unterschiedliche Bytes erzeugen. Das Publishing-Manifest darf erst nach Prüfung auf die neuen Prüfsummen umgestellt werden.

Die Medienzusammenführung ist in `pipeline/owli_pipeline/postbranding.py` allgemein nutzbar. `join_branding` erwartet die Videosegmente mit Frameanzahl, den Sprachmaster, die separate Ansage und die ganzzahligen Zeitoffsets. Der Assembler liest deren Zeitachse aus dem validierten Branding-Manifest, bindet die Eingaben per SHA-256 und schützt vorhandene Dateien vor Überschreiben. Der Publishing-Builder liest die bereits verschobene SRT. Er übernimmt die Kapitel-Offsets aus dem Manifest und wickelt lange Fördertexte für das Paket auf zwei Zeilen um. Die Zeiten und Wörter bleiben dabei gleich.

## Prüfprotokoll

- **Bild und Spuren:** 20:15,000, 36.450 Frames in 1920 × 1080 bei 30 fps. Eine H.264-Spur und eine AAC-Spur mit 24 kHz mono. Frame-Zeitstempel lückenlos. Keine Untertitelspur und keine eingebrannten Untertitel. FFmpeg 6.1.1 hat den vollständigen Export mit `-xerror` fehlerfrei dekodiert. Der Ein-Thread-Lauf benötigte 69,61 s und knapp 83 MiB maximalen Arbeitsspeicher.
- **Hauptfilm:** Alle 35.100 H.264-Payloads sowie 20 dekodierte Szenenstichproben stimmen mit der Quelle überein. Alle Hauptfilm-Bildzeitstempel sind um exakt 450.000 Ticks auf der 90-kHz-Zeitbasis versetzt. Der unabhängige Remux mit denselben drei Rahmensegmenten reproduzierte MP4 und SRT bytegleich.
- **Ton:** Die 13 Stichproben am Lehrfilm und vier an der Förderansage stimmen mit den WAV-Mastern am vorgesehenen Offset überein. Gemessene Restabweichung 0 ms bei der Prüfung mit 8 kHz, Korrelation mindestens 0,99955. Die dekodierten Samples der fünf Sekunden Vorspann und der zwei Sekunden Pause sind null.
- **Barrierefreiheit:** 257 Lehrsegmente mit 2.220 unveränderten Wörtern und genau +5.000 ms. Sechs Fördersegmente mit +1.177.000 ms. Kapitel beginnen auf der Publishing-Zeitachse. Der Förderhinweis startet im Kapitelverzeichnis bei 19:37.
- **Sichtprüfung:** Vorspann, erster Hauptfilmframe, ABB-Schlussbild, Pause, Fördertafel und Ende wurden an tatsächlich dekodierten Bildern geprüft. Logos und Beschriftungen sind lesbar und proportional. Das Serien-Thumbnail zeigt den Roboter mit Greifer und Sockel. Der 59-sekündige Prüfclip hat 1.770 Bilder und eine gleich lange AAC-Spur. Stichproben am Beginn des Hauptfilms und der Förderansage ergaben auch im Prüfclip 0 ms Abweichung.
- **Integrität:** Erwartete Quellprüfsummen und ihre Provenienz stimmen überein. Die Veröffentlichungsdateien und alle acht Paketbestandteile bestehen den SHA-256-Abgleich.
- **Repository:** 46 Pytest-Tests, Ruff, TypeScript, Manifestvalidierung und beide Render-Smoke-Tests erfolgreich. Die Branding-Tafeln ließen sich separat in Remotion rendern.

| Datei | SHA-256 |
| --- | --- |
| Freigegebene MP4 | `5c0123657e2f427c02bfae568ebd4fa402aaac72d016844ef907f4f63869221e` |
| Freigegebene SRT | `99f406052eda780c9d1cfb6d63bc77ce9c12af82af47d8706c64228ac224803a` |
| Publishing-MP4 | `0f592324d22c91a1537784b984ee7c4b538de5cf23a8cb67bc9298e93f4c0939` |
| Publishing-SRT | `df1472d2237215b08e3bba5eb09cbd962a06dd01e25c172992024f3fc5e28ce7` |
