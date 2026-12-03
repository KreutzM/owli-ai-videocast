# Publishing-Fassung · Industrierobotik II

Die Schlussabnahme D vom 3. Dezember 2026 bezieht sich auf den wissenschaftlichen Hauptfilm einschließlich der separaten SRT. Die MP4, die SRT und die dokumentierte Freigabe liegen unter `data/renders/industrierobotik-denavit-hartenberg/master/`. [Freigabe und Prüfsummen](final-visual-review.md#freigegebener-hauptfilm)

Der Auftraggeber hat für Teil II ausdrücklich die Dark-Mode-Rahmung der Grundlagenfolge mit IncluLearn.ai und THM sowie deren Projekt- und Förderabspann bestätigt. Die Vorspanntafel trägt den Titel von Teil II. Der Abspann verwendet dieselbe Tafel wie die Grundlagenfolge. Sie zeigt THM, ITI, BliZ, die Carl-Strehl-Schule-Marburg (blista), die EU-Kofinanzierungsmarke und den Förderhinweis zu EFRE und dem Land Hessen. Tafel und Ansage benennen IncluLearn.ai als Fördergegenstand. Die deutsche Charon-Förderansage stammt aus `assets/approved/inclulearn-branding/foerderhinweis.wav`. [Referenz der Grundlagenfolge in PR #43](https://github.com/KreutzM/owli-ai-videocast/pull/43)

| Zeit | Inhalt |
| --- | --- |
| 00:00–00:05 | Stummer Vorspann mit IncluLearn.ai, THM, Owli-AI, Titel und Studiengang |
| 00:05–19:05 | Abgenommener Hauptfilm |
| 19:05–19:07 | Digitale Stille auf dem letzten Hauptfilmbild |
| 19:07–19:45 | Projekt- und Fördertafel mit vorhandener deutscher Förderansage und Lesezeit |

## Dateien

- `data/renders/industrierobotik-denavit-hartenberg/publishing-final/` enthält die finale MP4, die separate SRT, das Serien-Thumbnail, Provenienz, Prüfsummen und den aktualisierten 59-s-Branding-Prüfclip.
- `data/publishing/industrierobotik-denavit-hartenberg-de-final/` enthält Video, SRT, Thumbnail, Kapitel, Beschreibung, HTML-Transkript, YouTube-Entwurfsmetadaten, Freigabecheckliste, Medienprovenienz, das Freigabe- und Prüfprotokoll sowie Prüfsummen.
- Die Referenz vor PUB-01 und PUB-02 liegt in `data/renders/industrierobotik-denavit-hartenberg/publishing-projektbranding/`. Ihre finale Bildspur ist die Stream-Copy-Quelle. Der neutrale Entwurf behält seine eigenen Medienordner und die Metadaten in `publishing-neutral.json`.
- Die wissenschaftlichen Begleitmaterialien bleiben als Markdown, Python und getrennte PDFs verfügbar. Die PDFs liegen unter `data/renders/industrierobotik-denavit-hartenberg/lehrmaterial-final/`.

## Reproduktion des letzten Publishing-Schritts

Vom Repository-Stamm. `publishing-finish.py` prüft die Ausgangsdateien gegen SHA-256, übernimmt die H.264-Spuren der Publishing-MP4 und des Prüfclips per Stream-Copy und bildet aus den vorhandenen WAV-Dateien die AAC-Spur mit −3 dB ausschließlich auf der Förderansage. Es bricht sechs Förder-Cues redaktionell um und bindet jede abgeleitete Datei an die Eingaben. Das Thumbnail stammt bytegleich aus der vorherigen Fassung.

```bash
ep=episodes/industrierobotik-denavit-hartenberg/de
base=data/renders/industrierobotik-denavit-hartenberg
out="$base/publishing-final-reproduktion"
package=data/publishing/industrierobotik-denavit-hartenberg-de-final-reproduktion

(cd "$base/master" && sha256sum -c SHA256SUMS)
(cd "$base/publishing-projektbranding" && sha256sum -c SHA256SUMS)
uv run --locked owli validate "$ep/publishing-projektbranding-episode.json"
uv run --locked python "$ep/publishing-finish.py" --out "$out"
uv run --locked owli publish-prepare "$ep/publishing.json" \
  --video "$out/Denavit-Hartenberg-Publishing-DE.mp4" \
  --subtitles "$out/Denavit-Hartenberg-Publishing-DE.srt" \
  --thumbnail "$out/thumbnail.jpg" --output "$package"
uv run --locked python "$ep/publishing-qa.py" --out "$out" --package "$package" --final-adjustments
(cd "$package" && sha256sum -c checksums.sha256)
(cd "$out" && sha256sum -c SHA256SUMS)
```

Der Builder prüft die drei Media-SHA-256-Werte. Bei tatsächlich geänderten Werkzeug- oder Design-Eingaben zunächst die neue Fassung prüfen und deren Prüfsummen zuordnen. Der redaktionellen Schlussfreigabe folgt eine gesonderte Entscheidung zur Veröffentlichung.

## Technische Schlussprüfung

Die unabhängige Prüfung der vorherigen Publishing-Fassung empfahl die Freigabe mit 9/10 und benannte die beiden Korrekturen PUB-01 und PUB-02. Die Endfassung enthält nur diese Anpassungen.

- **PUB-01 · Förderansage:** Der Gain der vorhandenen Förder-WAV ist um 3 dB abgesenkt. Die gemessene Lautheit im 26-s-Fenster ab 19:07 fällt von −17,78 auf −20,74 LUFS. Der True Peak der Ansage fällt von +0,11 auf −2,86 dBTP. Die letzten 20 s des Lehrfilms bleiben bei −22,15 LUFS. Der Lautheitssprung zum Förderabspann sinkt von 4,37 auf 1,41 LU. Der True Peak der gesamten Fassung beträgt −1,48 dBTP. Bis zum Ende des Hauptfilms sind 26.837 AAC-Pakete und die dekodierten PCM-Samples exakt identisch.
- **PUB-02 · Förder-Cues:** Alle sechs Förderuntertitel haben zwei sprachlich umbrochene Zeilen mit höchstens 42 Zeichen. Wortlaut und Zeitmarken aller 207 Untertitel entsprechen der Referenz. Die 201 Lehr-Cues sind identisch. Die Paket-SRT übernimmt die redaktionellen Zeilenumbrüche bytegleich.
- **Bild und Synchronität:** Alle 35.550 Videopakete der Publishing-Fassung und alle 1.770 Videopakete des Prüfclips stimmen mit der Referenz überein, einschließlich Bilddaten und Zeitstempeln. Vollständige Dekodierung beider Dateien bestanden. Elf Tonfenster der Lehrnarration, vier der Förderansage und drei im Prüfclip ergeben jeweils 0 ms Versatz. Vorspann, zweisekündige Pause und die letzten fünf Sekunden der Fördertafel sind digital stumm.
- **Reproduktion und Paket:** Ein unabhängiger Nachbau reproduzierte MP4, SRT, Prüfclip, dessen SRT und Thumbnail bytegleich. Die Medien- und Paketprüfsummen wurden rückgeprüft. Die finale MP4 hat die SHA-256 `3e0cddf327371fe647805ce7b9ee860a304e2355f612e83963a7564f1a2cdc09`. Manifestvalidierung, 87 lokale Python-Tests, Ruff und TypeScript waren erfolgreich.

**Empfehlung:** Diese Publishing-Fassung zur redaktionellen Schlussfreigabe vorlegen.
