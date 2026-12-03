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

- `data/renders/industrierobotik-denavit-hartenberg/publishing-projektbranding/` enthält `Denavit-Hartenberg-Publishing-DE.mp4`, die gleichnamige SRT, `thumbnail.jpg`, das Prüfprotokoll, Provenienz und `SHA256SUMS`.
- `Denavit-Hartenberg-Branding-Pruefclip.mp4` mit eigener separater SRT zeigt 00:00–00:12 und 18:58–19:45. Im Prüfclip beginnt die Fördertafel bei 00:21.
- `data/publishing/industrierobotik-denavit-hartenberg-de-projektbranding/` enthält Video, SRT, Thumbnail, Kapitel, Beschreibung, HTML-Transkript, YouTube-Entwurfsmetadaten, Freigabecheckliste und Prüfsummen.
- Der vorherige neutrale Entwurf behält seine eigenen Medienordner und die Metadaten in `publishing-neutral.json`. Seine Reproduktion verwendet `publishing-master.py --manifest "$ep/publishing-episode.json"` und `publishing-qa.py --metadata "$ep/publishing-neutral.json"`.
- Die wissenschaftlichen Begleitmaterialien bleiben als Markdown, Python und getrennte PDFs verfügbar. Die PDFs liegen unter `data/renders/industrierobotik-denavit-hartenberg/lehrmaterial-final/`.

## Reproduktion

Vom Repository-Stamm. Das Skript rendert mit Remotion lediglich die Branding-Tafeln und das Serien-Thumbnail. Die Tafelgeometrie stammt aus dem vorhandenen Dark-Mode-Rezept der Dissertation, wie bei der Grundlagenfolge. FFmpeg übernimmt die kodierten Bilder des Hauptfilms und mischt die AAC-Spur direkt aus den beiden vorhandenen WAV-Dateien.

```bash
ep=episodes/industrierobotik-denavit-hartenberg/de
base=data/renders/industrierobotik-denavit-hartenberg
out="$base/publishing-projektbranding-reproduktion"
package=data/publishing/industrierobotik-denavit-hartenberg-de-projektbranding-reproduktion
export REMOTION_BROWSER_EXECUTABLE=/usr/local/bin/chromium

(cd "$base/master" && sha256sum -c SHA256SUMS)
uv run --locked owli validate "$ep/publishing-projektbranding-episode.json"
uv run --locked python "$ep/publishing-master.py" --out "$out"
uv run --locked owli publish-prepare "$ep/publishing.json" \
  --video "$out/Denavit-Hartenberg-Publishing-DE.mp4" \
  --subtitles "$out/Denavit-Hartenberg-Publishing-DE.srt" \
  --thumbnail "$out/thumbnail.jpg" --output "$package"
uv run --locked python "$ep/publishing-qa.py" --out "$out" --package "$package"
(cd "$package" && sha256sum -c checksums.sha256)
(cd "$out" && sha256sum -c SHA256SUMS)
```

Der Builder prüft die drei Media-SHA-256-Werte. Bei geänderten Werkzeug- oder Design-Eingaben zunächst die neue Fassung prüfen und deren Prüfsummen zuordnen. Der Branding-Abnahme folgt eine gesonderte Entscheidung zur Veröffentlichung.

## Medienprüfung

- Die MP4 dekodiert vollständig. Sie hat 35.550 Bilder bei 1.920 × 1.080 und 30 fps. Die H.264- und die AAC-Spur dauern je exakt 19:45. Alle 34.200 kodierten Lehrbilder und die 18 dekodierten Szenenstichproben stimmen mit dem freigegebenen Hauptfilm überein. Die Hauptfilm-Zeitstempel sind exakt um 5.000 ms verschoben. FFmpeg wiederholt an 144 Schlüsselbildern Parameterdaten. Nach Entfernung nur dieser SPS-/PPS-Daten stimmen alle Lehrfilmpakete bytegenau überein.
- In elf Stichproben der Charon-Lehrnarration und vier Stichproben der bestehenden Förderansage wurde ein Versatz von 0 ms gemessen. Die niedrigste Korrelation beträgt 0,999566. Vorspann, Pause und die letzten fünf Sekunden der Fördertafel sind in der dekodierten Spur digital stumm.
- Alle 201 Hauptfilm-Cues sind um exakt 5.000 ms verschoben. Sechs Förder-Cues ergänzen sie am Abspann-Offset 19:07. Die Paket-SRT übernimmt die 207 Cues mit identischem Text und Timing. Das Förderkapitel beginnt bei 19:07.
- Das SVG der Fördertafel ist bytegleich mit der Vorlage der Grundlagenfolge. Logo-Proportionen, Text und Übergänge wurden an den gerenderten Bildern und am 59-sekündigen Branding-Prüfclip geprüft. Die beiden Tonübergänge und der Beginn der Förderansage sind auch im Clip synchron.
- Der unabhängige Nachbau reproduzierte MP4, SRT und Thumbnail bytegleich. Die Medien- und Paketprüfsummen wurden rückgeprüft. Die MP4 hat die SHA-256 `d04b5cfab89dcbab995508f7f6cbfe5770b613cbe7847d904cd7fb1d0b79a505`. Manifestvalidierung, 87 lokale Python-Tests, Ruff und TypeScript waren erfolgreich.
