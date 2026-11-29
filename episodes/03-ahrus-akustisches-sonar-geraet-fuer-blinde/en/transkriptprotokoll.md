# AHRUS 3D · Englische Originalaufnahme und Quellenprüfung

Die englische Fassung verwendet die englische Originalaufnahme als Zeitbasis. Visuelle Vorlage ist die [freigegebene deutsche 3D-Fassung mit Branding](../de/varianten/3d-branding/branding.md) aus [PR #21](https://github.com/KreutzM/owli-ai-videocast/pull/21). Die englische Erzählung erhält eigene Szenen- und Animationstakte.

## Geprüfte Aufnahme

| Merkmal | Wert |
| --- | --- |
| Original | [AHRUS – An acoustic sonar device for blind users](https://github.com/KreutzM/owli-ai-landing/blob/main/public/podcasts/en/03-ahrus-acoustic-sonar-device-for-the-blind.mp3) |
| Git-Blob beim Abruf und lokal | `c9ffe24d8663081815094423ad6f76cdfd6614d0` |
| SHA-256 | `406d28bbdeb8642bf2fa1accb284c8250557cbf64429481461263ca6f4ff82da` |
| Laufzeit laut ffprobe | 32:22,491 (1 942 491 ms) |
| Format | MP3, 22 050 Hz, Mono |
| Größe | 8 225 580 Byte |
| Lokale Datei | `data/audio/03-ahrus-acoustic-sonar-device-for-the-blind.mp3` |

Die Audiodatei wurde direkt über den Git-Blob abgerufen. `git hash-object` bestätigt die Übereinstimmung. [Owli-AI Podcasts & Audio](https://owli-ai.com/en/podcasts/) führt die Folge als englische KI-generierte Audiozusammenfassung.

## Fachliche Prüfpunkte

Die [HCII-Originalpublikation von 2018](https://owli-ai.com/papers/AHRUS_HCII_final.pdf) ist die Referenz für den Prototyp und die Evaluation.

- Abschnitt 5 nennt für den Prototyp 19 Piezo-Sender, 40 kHz, etwa 8 mm Wellenlänge, bis zu 135 dB Ultraschallpegel und etwa 5° Öffnungswinkel. Der Vergleich in Abschnitt 8 rundet den Winkel auf etwa 6°. Die Modulation wird in der Luft selbst demoduliert, sodass das Ohr den hörbaren Anteil wahrnimmt.
- Abschnitt 6 gibt für geübte Personen bei Distanzen bis ungefähr 10 m eine Schätzgenauigkeit von etwa 0,5 bis 1,5 m an. Die Autoren führen dies als Erfahrung an. Die Entfernungen aus Abschnitt 7 betreffen konkrete Versuche mit Auto und Pfosten.
- Abschnitt 7 beschreibt eine erste Evaluation mit vier Personen im Alter von 25 bis 27 Jahren, darunter zwei blinde und zwei sehende mit Augenbinde. Die Ergebnisse beziehen sich auf die beschriebenen Versuchssituationen. Die Studie untersuchte die Wahrnehmung. Die Sicherheitsbewertung im Geräteabschnitt ist eine Einschätzung der Autoren.
- In der englischen Fassung behalten Abweichungen im Podcast ihren Wortlaut. Der fachliche Abgleich wird zeitcodiert dokumentiert und dient als Grundlage für Einordnungen im Bild.

## Zeitcodierte Einordnung

Die Zeitangaben beziehen sich auf den Originalpodcast. Die Einordnungen sind in der Transkript-Prüffassung mit Hörmarken versehen.

| Stelle | Einordnung für die Bildfassung |
| --- | --- |
| 01:02 | Die Moderation spricht vom Ersatz des Sehens. Die Publikation beschreibt AHRUS als Orientierungshilfe und Ergänzung zum Langstock. |
| 07:30–10:33 | 135 dB beziehen sich auf den Ultraschallpegel bei 40 kHz. Der hörbare Anteil entsteht durch Demodulation. Die Aussage zur Verträglichkeit für Führhunde ist eine Einschätzung aus Abschnitt 5. |
| 12:32–13:45 und 22:15–24:12 | Reichweite und diffuse Rückstreuung hängen unter anderem von Größe, Winkel und Oberfläche ab. Bei glatten Flächen in ungünstigem Winkel bleiben schwache Echos möglich. |
| 14:17 | Die Entfernungsschätzung bis etwa 10 m mit 0,5–1,5 m Genauigkeit ist eine Erfahrungsangabe aus Abschnitt 6. |
| 18:32–20:24 | Die Autoren unterscheiden Kopf-, Brust- und Handhaltung. Die zusätzliche Triangulation verwendet zwei Peilpositionen. |
| 21:13 | Etwa 6° im Vergleichsabschnitt und etwa 5° in der Gerätebeschreibung sind gerundete Öffnungswinkel. |
| 24:13–26:06 | Die Entfernungen für Mast und Auto stammen aus den Vergleichsfällen in Tabelle 1. Die Aufgaben der Vier-Personen-Studie sind in Abschnitt 7 beschrieben. |
| 26:20–29:28 | Beim Richtungstest wurde ein Busch mit dem gewünschten Ziel verwechselt. Beim Annähern hörten die beiden blinden Teilnehmenden die Säule früher. Alle vier erkannten die Grenze zwischen Gras und Schotter. |
| 29:29–30:09 | Drei von vier Personen ordneten die Aufgaben zu 1, 2 und 5 m gut ein. Eine Person wünschte sich mehr als fünf Minuten Übung. Ein längerfristiger Trainingseffekt wurde nicht gemessen. |

## Prüffassung

WhisperX transkribierte die MP3 lokal auf der CPU im INT8-Modus. Ein zweiter automatischer Durchlauf ausgewählter Ausschnitte half bei der redaktionellen Prüfung. 34 korrigierte Passagen wurden erneut am Originalton ausgerichtet. Die vollständige Prüffassung enthält 5 612 ausgerichtete Wörter und 542 Untertitel-Cues.

Drei Stellen bleiben zum Gegenhören markiert. Bei 04:23 ist das Adjektiv vor „sign“ unsicher. Bei 10:11 ist die kurze Antwort auf die Frage nach Führhunden schwer verständlich. Bei 16:13 ist das Verb vor „the guesswork“ unsicher. Die Prüffassung hält dort die automatisch erkannte Formulierung fest.

Die lokalen Dateien liegen in `data/alignment/03-ahrus-acoustic-sonar-device-for-the-blind-en/`. `AHRUS-EN-Transcript-Review.html` enthält den Originalton und anklickbare Zeitmarken. `AHRUS-EN-Transcript-Review.srt` verwendet denselben Podcast-Zeitbezug. `corrected.json` und `corrected.words.json` enthalten den korrigierten Text und seine Wortzeitmarken. Das Springen zu einer Passage und die Audiowiedergabe wurden in Chromium geprüft.

Text und Zeitmarken wurden im Chat freigegeben. Das englische Episodenmanifest bindet die freigegebenen Wortzeitmarken per SHA-256 an `data/alignment/03-ahrus-akustisches-sonar-geraet-fuer-blinde-en/03-ahrus-akustisches-sonar-geraet-fuer-blinde.json`.
