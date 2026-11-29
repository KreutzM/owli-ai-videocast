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

Text und Zeitmarken werden vor der Storyboard-Arbeit zur Freigabe vorgelegt.
