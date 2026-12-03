# Publishing-Fassung · Industrierobotik II

Die Schlussabnahme D vom 3. Dezember 2026 bezieht sich auf den wissenschaftlichen Hauptfilm einschließlich der separaten SRT. Die MP4, die SRT und die dokumentierte Freigabe liegen unter `data/renders/industrierobotik-denavit-hartenberg/master/`. [Freigabe und Prüfsummen](final-visual-review.md#freigegebener-hauptfilm)

Der lokale Veröffentlichungsentwurf verwendet die neutrale Owli-AI-Rahmung. Der Dark Mode und die Typografie folgen der ersten Industrierobotikfolge. Eine Freigabe für Logos, die Projektzuordnung und den Förderabspann der ersten Folge ist in PR #43 dokumentiert. Für diese Folge verwendet der Entwurf die Dachmarke und nennt Studiengang und Hochschule redaktionell. Logo- und Förderzuordnung sind Entscheidungspunkte für eine gegebenenfalls gebrandete Ersatzfassung.

| Zeit | Inhalt |
| --- | --- |
| 00:00–00:05 | Stummer Owli-AI-Vorspann mit Titel und Studiengang |
| 00:05–19:05 | Abgenommener Hauptfilm |
| 19:05–19:07 | Digitale Stille auf dem letzten Hauptfilmbild |
| 19:07–19:15 | Stumme Tafel mit Materialhinweis, Modelllizenz und Kennzeichnung der synthetischen Narration |

## Dateien

- `data/renders/industrierobotik-denavit-hartenberg/publishing/` enthält `Denavit-Hartenberg-Publishing-DE.mp4`, die gleichnamige SRT, `thumbnail.jpg`, das Prüfprotokoll, Provenienz und `SHA256SUMS`.
- `Denavit-Hartenberg-Branding-Pruefclip.mp4` mit eigener separater SRT zeigt 00:00–00:12 und 18:58–19:15. Der Clip dient der Abnahme der Rahmung.
- `data/publishing/industrierobotik-denavit-hartenberg-de/` enthält die neun Ausgaben des bestehenden Publishing-Builders. Dazu gehören die separate SRT, Kapitel, Beschreibung, Thumbnail, HTML-Transkript, YouTube-Metadaten im Entwurfsstatus, Freigabecheckliste und Prüfsummen.
- Die wissenschaftlichen Begleitmaterialien bleiben als Markdown, Python und getrennte PDFs verfügbar. Die PDFs liegen unter `data/renders/industrierobotik-denavit-hartenberg/lehrmaterial-final/`.

## Reproduktion

Vom Repository-Stamm. Die freigegebene MP4, SRT, ihr Freigabebeleg und das Charon-WAV liegen an den Pfaden in `publishing-master.py`. Die vorhandene Infrastruktur bietet die separaten Branding-Tafeln und das Owli-AI-Thumbnail als Remotion-Stills. `join_branding` kopiert die Videospur und mischt die AAC-Spur direkt aus dem freigegebenen WAV. Der neutralen Variante genügt die vorhandene Lehrnarration.

```bash
ep=episodes/industrierobotik-denavit-hartenberg/de
base=data/renders/industrierobotik-denavit-hartenberg
out="$base/publishing-reproduktion"
package=data/publishing/industrierobotik-denavit-hartenberg-de-reproduktion
export REMOTION_BROWSER_EXECUTABLE=/usr/local/bin/chromium

(cd "$base/master" && sha256sum -c SHA256SUMS)
uv run --locked owli validate "$ep/publishing-episode.json"
uv run --locked python "$ep/publishing-master.py" --out "$out"
uv run --locked owli publish-prepare "$ep/publishing.json" \
  --video "$out/Denavit-Hartenberg-Publishing-DE.mp4" \
  --subtitles "$out/Denavit-Hartenberg-Publishing-DE.srt" \
  --thumbnail "$out/thumbnail.jpg" --output "$package"
uv run --locked python "$ep/publishing-qa.py" --out "$out" --package "$package"
(cd "$package" && sha256sum -c checksums.sha256)
(cd "$out" && sha256sum -c SHA256SUMS)
```

Der Builder prüft die drei Media-SHA-256-Werte. Bei tatsächlich geänderten Werkzeug- oder Design-Eingaben zunächst die neue Fassung prüfen und deren Prüfsummen zuordnen. Der Branding-Abnahme folgt eine gesonderte Entscheidung zur Veröffentlichung.

## Medienprüfung

- Die Publishing-MP4 dekodiert vollständig. Sie enthält 34.650 Bilder bei 1.920 × 1.080 und 30 fps, eine H.264-Spur und eine AAC-Spur mit je exakt 19:15. Die 34.200 kodierten Lehrbilder und alle Bildzeitstempel sind abgesehen vom gewollten Offset von +5.000 ms identisch. Beim Zusammenfügen wiederholt FFmpeg in 144 Schlüsselbildpaketen H.264-Parameterdaten. Nach Entfernen nur dieser SPS-/PPS-Daten sind alle Lehrfilmpakete bytegleich. Die dekodierten Vergleichsbilder aller 18 Szenen stimmen ebenfalls überein.
- In elf Tonfenstern wurde gegen den freigegebenen Charon-WAV-Master ein Versatz von 0 ms gemessen. Die niedrigste Korrelation beträgt 0,999921. Vorspann, Pause und Abspann haben in der dekodierten Spur den gemessenen Spitzenwert null.
- Kapitelmarken berücksichtigen den fünfsekündigen Vorspann. Alle 201 SRT-Cues mit 1.970 Wörtern wurden exakt um +5.000 ms verschoben. Die Paket-SRT übernimmt Text und Timing. Die Untertitel sind separat.
- Die Tafeln, das ABB-Motiv im Serien-Thumbnail und die Szenenwechsel wurden an gerenderten Bildern geprüft. Ein unabhängiger Nachbau erzeugte eine bytegleiche Publishing-MP4, SRT und Thumbnail. Die Medien- und Paketprüfsummen wurden rückgeprüft.
- Die MP4 hat die SHA-256 `888afc515c7128f8ae91b54797ba5c55aeedc873fe857968904248278edfc19c`. Der reproduzierte Lehrfilm steht mit seinen eigenen Prüfsummen im Master-Verzeichnis. Die automatisierten Tests, Ruff und TypeScript liefen lokal erfolgreich.
