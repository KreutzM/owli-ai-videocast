# Owli-AI Videocasts veröffentlichen

Owli-AI Videocasts erscheinen in zwei sprachspezifischen Podcast-Playlists. DE und EN haben eigene Videos, Aufnahmen und Zeitachsen. Owli-AI ist die Dachmarke. Projektbranding und Förderhinweise brauchen je Fassung eine redaktionelle Freigabe.

## Zuordnung der ersten sechs Fassungen

Jede `publishing.json` legt das Episodenmanifest und die vorgesehenen lokalen MP4- und SRT-Eingaben mit SHA-256 fest. Die deutschen Fassungen basieren auf WayBuddy v3, AHRUS 3D mit Branding aus PR #21 und der IncluLearn.ai-Bildgeschichte mit korrigiertem Vorspann und Tonpause aus PR #18. Die englischen Fassungen stammen aus PR #23, #22 und #20.

| Paket unter `data/publishing/` | Dauer | MP4 unter `data/renders/` | SRT unter `data/captions/` |
| --- | ---: | --- | --- |
| `way-buddy-de` | 17:37,152 | `waybuddy-v3.mp4` | `02-entstehung-von-waybuddy-de.srt` |
| `way-buddy-en` | 17:23,233 | `waybuddy-en-v3/folge/WayBuddy-EN-v3.mp4` | `waybuddy-en-v3-youtube.srt` |
| `ahrus-de` | 24:59,900 | `ahrus-3d-branding/folge/AHRUS-DE-3D-Branding.mp4` | `ahrus-de-3d-branding-youtube.srt` |
| `ahrus-en` | 33:07,500 | `ahrus-en-3d/folge/AHRUS-EN-3D.mp4` | `ahrus-en-3d-youtube.srt` |
| `inclulearn-ai-de` | 17:40,933 | `inclulearn-bildgeschichte/folge/IncluLearn-ai-Bildgeschichte.mp4` | `04-projekt-vorstellung-inclulearn-ai-de.bildgeschichte.srt` plus Förderuntertitel aus den Metadaten |
| `inclulearn-ai-en` | 13:37,233 | `inclulearn-bildgeschichte-en/folge/IncluLearn-ai-EN.mp4` | `inclulearn-bildgeschichte-en-youtube.srt` |

Die Kapitel beginnen bei 00:00 und folgen einer redaktionellen Szenenauswahl. Der Builder verwendet den Frame-Takt der Filme und rechnet den Vorspann ein. Die auf ganze Sekunden gekürzten Marken werden im Player kontrolliert. Fünf Folgen haben eine Kapitelmarke für den Förderabspann.

## Reproduzierbar lokal verpacken

FFmpeg und FFprobe installieren, die Artwork-Dateien bei Bedarf per Git LFS beziehen und die gesperrten Python- und Node-Umgebungen installieren. Für das integrierte Remotion-Thumbnail den Pfad zum lokal installierten Chromium oder Chrome setzen. Vom Repository-Stamm:

~~~bash
export REMOTION_BROWSER_EXECUTABLE=/usr/bin/chromium
for metadata in episodes/*/*/publishing.json; do
  slug=$(jq -r '.project + "-" + .language' "$metadata")
  uv run --locked owli publish-prepare "$metadata" --output "data/publishing/$slug" || break
  (cd "data/publishing/$slug" && sha256sum -c checksums.sha256) || break
done
~~~

Mit `--video`, `--subtitles` und `--thumbnail` lassen sich die zugeordneten Medien von einem anderen Speicherort lesen. Ihre Prüfsummen müssen zur gewählten Fassung passen. Ein fertiges Thumbnail lässt sich unter `media.thumbnail` mit Pfad innerhalb von `data/` und SHA-256 hinterlegen. Der Builder akzeptiert PNG oder JPEG im Verhältnis 16:9 ab 640 Pixel Breite. Für Folgen mit einem `thumbnail`-Design rendert der Builder das Motiv wie bisher in Remotion.

Für bereits gerenderte Folgen kann `owli_pipeline.postbranding.join_branding` kompatible H.264-Segmente zusammenfügen. Die Funktion vergleicht Codec, Profil, Pixelformat, Pegelbereich, Auflösung, Bildrate, Zeitbasis und die erwartete Dauer in Frames. Sie übernimmt das Bild per Stream-Copy und baut aus dem Sprachmaster und der vorhandenen Förderansage eine AAC-Spur mit Pausen. Die Folge [Industrierobotik](../episodes/industrierobotik-grundlagen/de/publishing-branding.md) zeigt den Ablauf von den in Remotion gerenderten Tafeln bis zum Paket und zum Nachweis des exakten Versatzes anhand der H.264-Paketdaten.

Das Remotion-Layout rendert 1280 × 720 JPEG. Es kombiniert den Owli-AI-Serientitel und das Sprachkürzel mit redaktionell gewähltem Text, einer Projektfarbe und einem Motiv aus der bereits freigegebenen Bildfolge. Die verwendeten KI-Illustrationen sind auf Deutsch oder Englisch gekennzeichnet. Die Metadaten hinterlegen ihre Motivbeschreibungen. Die drei Motive sind in den Bildprotokollen für WayBuddy (Gehweg), AHRUS (Innenflur) und IncluLearn.ai (Braillezeile) dokumentiert.

Jedes Paket enthält neun Dateien:

- `video.mp4`, bytegleich zur freigegebenen Datei mit genau einer H.264- und einer AAC-Spur.
- `subtitles.srt`, separate Untertitel auf der Zeitachse der MP4. Die Paketkopie bricht lange Zeilen um und verbindet einzelne unmittelbar benachbarte, sehr kurze Cues. Gesprochene Wörter bleiben erhalten. Bei IncluLearn.ai DE kommen sechs Cues für die Charon-Ansage hinzu. Sie übernehmen den Wortlaut und die Zeitabstände aus der geprüften AHRUS-DE-SRT mit derselben Aufnahme. Der Offset ist der Start der Förderansage bei 17:02,933.
- `thumbnail.jpg` oder die validierte Bilddatei, `description.txt`, `chapters.txt` und `youtube.json` mit den lokalen Metadaten und dem Entwurfsstatus `private`.
- `transcript.html` mit Sprachkennzeichnung und Sprunglinks zum Video. Es gibt die Untertitel wieder. Die Videobeschreibung ergänzt kurzen Bildkontext.
- `release-checklist.md` mit dem konkreten Förderprüfpunkt und `checksums.sha256` für die acht Paketdateien.

Eine vorhandene Ausgabe führt zu einem Fehler. Die Erstellung benutzt lokale Dateien und Werkzeuge.

## Dissertationsfolge „Millimeter war gestern“

Das Paket `data/publishing/kreutzer-dissertation-de/` verwendet die deutsche Dark-Mode-Fassung mit IncluLearn.ai-Projektbranding. Die Eingabe-SRT enthält die Förderansage bereits auf der Zeitachse der MP4. Die Zuordnung, das Motiv für das Thumbnail und die Kapitel stehen in den [Publishing-Metadaten](../episodes/kreutzer-dissertation/de/publishing.json).

~~~bash
uv run --locked owli publish-prepare episodes/kreutzer-dissertation/de/publishing.json --output data/publishing/kreutzer-dissertation-de
(cd data/publishing/kreutzer-dissertation-de && sha256sum -c checksums.sha256)
~~~

## Geprüfter Stand zu PR #24

- **Video und Ton:** Alle sechs MP4 sind Full HD bei 30 fps. FFprobe bestätigt je eine H.264- und eine AAC-Spur und null Untertitelspuren. 83 Vergleiche zwischen dekodiertem AAC und der jeweiligen Originalaufnahme oder der vorhandenen Charon-Ansage ergaben auf dem Prüfraster von 0,125 ms jeweils 0 ms Versatz. Die fünf gebrandeten Fassungen haben zwei Sekunden digitale Stille zwischen Podcast und Förderansage. Die Stichprobe schließt die Umgebung von 51 Kapitelstellen ein.
- **Branding:** Die fünf gebrandeten Filme zeigen zu Beginn IncluLearn.ai und THM und am Ende die Fördertafel in der jeweiligen Sprache. WayBuddy DE beginnt mit der eigenen Folge und hat keinen Förderabspann. Alle Vorspänne, Kapitelübergänge und Abspänne wurden an dekodierten Bildern geprüft. Die Thumbnails verwenden die Dachmarke und das Episodenmotiv.
- **Förderzuordnung:** Der Abspann bei AHRUS DE/EN und WayBuddy EN bezieht sich auf IncluLearn.ai. Die englische Sprachfassung behauptet zusätzlich, der jeweilige Film sei im Rahmen von IncluLearn.ai erstellt worden. Die Beschreibungen grenzen den Inhalt von der Projektförderung ab. Vor Veröffentlichung die tatsächliche Förderung der Videoproduktion und die Verwendung dieses Abspanns schriftlich klären oder eine geänderte Fassung freigeben. Die IncluLearn.ai-Tafeln nennen blista als assoziierten Praxispartner. Das offizielle Projektprofil nennt zusätzlich Draeger Lienert GmbH & Co. KG. Die Paketbeschreibungen führen beide. Das EU-Emblem und der ausgeschriebene Hinweis sind auf den Fördertafeln sichtbar. Die Freigabe der Fördertafeln und die Frage, ob der Förderhinweis zusätzlich auf den IncluLearn.ai-Thumbnails erscheinen muss, sind anhand des Zuwendungsbescheids zu klären. [Projektprofil und Förderung](https://owli-ai.com/research/projects/inclulearn-ai/) · [EFRE-Leitfaden Hessen](https://wirtschaft.hessen.de/sites/wirtschaft.hessen.de/files/2024-04/leitfaden_kommunikationsmassnahmen_efre_fp_2021-27_he.pdf)
- **Zugänglichkeit:** Die SRTs sind getrennt und reichen bei fünf Folgen bis zum Ende der Förderansage. Fachbeschriftungen im Video und visuelle Zusatzinformationen bleiben redaktionell relevant. Die HTML-Dateien sind Untertiteltranskripte. Für eine vollständig beschreibende Textfassung müssten die technisch relevanten Bildinformationen zusätzlich beschrieben werden.
- **CI:** Lokal waren die drei Ruff-Verstöße aus dem ursprünglichen PR reproduzierbar und wurden behoben. Die gesperrten Umgebungen, 29 Python-Tests, Ruff, TypeScript und der Remotion-Smoke-Test für Ton- und Untertitel-Timing liefen lokal erfolgreich. GitHubs ursprünglicher CI-Lauf startete wegen der Abrechnung bzw. des Ausgabenlimits keine Jobs. [GitHub Actions](https://github.com/KreutzM/owli-ai-videocast/actions/runs/46265910466/job/141355713189)

## Redaktionelle Freigabe

Die Pakete bleiben Entwürfe. Vor einem ausdrücklich freigegebenen Upload Förderzuordnung, Materialrechte, KI-Kennzeichnung, Lesbarkeit und die gesprochenen und visuellen Informationen am Player prüfen. Beim späteren Upload die Sprach-Playlist wählen und die URL der anderen Sprachfassung ergänzen, sobald beide URLs bekannt sind.
