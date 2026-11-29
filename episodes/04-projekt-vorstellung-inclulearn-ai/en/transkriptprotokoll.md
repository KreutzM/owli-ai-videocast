# IncluLearn.ai · Englische Originalaufnahme und Transkript

Grundlage für die englische Bildgeschichte aus [Issue #19](https://github.com/KreutzM/owli-ai-videocast/issues/19). Alle Transkriptzeiten beziehen sich auf den englischen Podcast ab Beginn der MP3. Der spätere Vorspann wird erst beim Vorbereiten des Films berücksichtigt.

## Geprüfte Quelle

| Merkmal | Wert |
| --- | --- |
| Original im Landing-Repository | [Project Presentation IncluLearn-AI](https://github.com/KreutzM/owli-ai-landing/blob/main/public/podcasts/en/04-project-presentation-inclulearn-ai.mp3) |
| Git-Blob beim Abruf | `df9dbf2aae7bf18fd857d120e3a89ca9f721cd5b` |
| Git-Blob der lokalen Datei | `df9dbf2aae7bf18fd857d120e3a89ca9f721cd5b` |
| SHA-256 | `0694fced84ed773f9148ec61228e9667e7f0157c8c91c801cca2b1dc61893ba7` |
| Dateigröße | 5 693 649 Byte |
| Laufzeit laut ffprobe | 12:52,206 (772 206 ms) |
| Ton | MP3, 44,1 kHz, Mono |
| Lokale Quelldatei | `data/audio/04-project-presentation-inclulearn-ai.mp3` |

Die MP3 wurde über die GitHub-API direkt vom verzeichneten Blob abgerufen und mit `git hash-object` abgeglichen. Auf [Podcasts & Audio](https://owli-ai.com/en/podcasts/) ist die Folge als KI-generierte Audiozusammenfassung ausgewiesen.

## Quellen für die redaktionelle Prüfung

- Projektziel, Rollen und Förderung. [Owli-AI-Projektprofil](https://owli-ai.com/en/research/projects/inclulearn-ai/), [Projektprofil bei LIDIA-Hessen](https://www.lidia-hessen.de/projekte-entdecken/inklulearnai-ki-fuer-barrierefreie-mint-lernmaterialien/)
- Stand der Entwicklung und fachliche Prüfung. [IncluLearn.AI-Projektseite](https://inclulearn.owli-ai.com/)
- Schreibweise und Bedeutung von SPICE. [Originalbericht der UC Berkeley](https://www2.eecs.berkeley.edu/Pubs/TechRpts/1973/22871.html)
- Wissenschaftlicher Bezug zur Umwandlung von Liniendiagrammen. [Chart4Blind, Originalpublikation](https://doi.org/10.1145/3640543.3645175)

## Aussagen für das Storyboard

Das Transkript gibt den Podcast wieder. Die folgenden Einordnungen gehören in die redaktionelle Prüfung und bei Bedarf ins Bild.

| Stelle im Originalton | Einordnung |
| --- | --- |
| 00:35 und 09:51 | Die Moderation bezieht sich auf einen Entwurf mit 36 Monaten. Öffentlich ausgewiesene Förderlaufzeit: 1. Oktober 2026 bis 30. September 2028. |
| 02:36–03:26 | Die Kritik an Screenreadern und SPICE bezieht sich auf unzugängliche grafische Inhalte. Im Bild den konkreten Fall einer Grafik ohne nutzbare Textalternative zeigen. |
| 04:38–04:42 | Beide automatischen Transkriptionsläufe geben „poor innovation“ und „grand proposal“ aus. Der Zusammenhang legt „core innovation“ und „grant proposal“ nahe. Die Prüffassung enthält die automatisch erkannte Formulierung und markiert die Stelle zum Abhören. |
| 04:58–08:02 | Semantische Extraktion, mehrere Ausgabeformen und Prüfung durch Lehrende bilden den vorgeschlagenen Ablauf. Die Texturen für verschiedene Spannungen sind ein Beispiel aus der Moderation. |
| 08:20–08:30 | Der Ton nennt ein Balkendiagramm als Chart4Blind-Beispiel. Die zitierte Arbeit untersucht die Umwandlung von Liniendiagrammen. |
| 09:51–10:54 | Arbeitspakete, Stellen und Sachmittel werden als Inhalt des Entwurfs besprochen. Pilot- und Hauptstudie sind dort vorgesehene Erprobungsschritte. |
| 11:20 | blista und Draeger Lienert sind im Projektprofil als assoziierte Praxispartner aufgeführt. |
| 12:17–12:52 | Das Brain-Computer-Interface ist eine hypothetische Schlussfrage der Moderation. |

## Prüffassung

WhisperX lief mit dem lokalen Modell `faster-whisper-small` auf der CPU in INT8. Ein zweiter Transkriptionslauf mit eigener Pausenerkennung diente als Textvergleich. Schreibweisen wie IncluLearn.ai, Technische Hochschule Mittelhessen, MINT, SPICE, BliZ, blista und TV-L wurden vereinheitlicht. Das korrigierte Transkript wurde mit dem englischen WhisperX-Alignmentmodell erneut am Originalton ausgerichtet. Der Wortlaut einzelner unsicherer Stellen ist Teil der menschlichen Freigabe.

Die lokalen Dateien liegen unter `data/alignment/04-project-presentation-inclulearn-ai-en/`.

- `IncluLearn-ai-EN-Transcript-Review.html` enthält das englische Transkript und die eingebettete unveränderte Originalaufnahme. Die Startzeit jeder Zeile springt zur passenden Tonstelle.
- `IncluLearn-ai-EN-Transcript-Review.srt` verwendet die Podcast-Zeitmarken ohne Vorspannversatz.
- `corrected.json` hält den korrigierten Text und die Suchfenster für das Alignment fest. `corrected.words.json` enthält das daraus berechnete Wort-Timing in Millisekunden.

Text und Timing wurden im Chat freigegeben. Das Episodenmanifest bindet den freigegebenen Wortlaut und die Wortzeitmarken über den SHA-256 des vorbereiteten Alignment-JSON unter `data/alignment/04-projekt-vorstellung-inclulearn-ai-en/04-projekt-vorstellung-inclulearn-ai.json`.
