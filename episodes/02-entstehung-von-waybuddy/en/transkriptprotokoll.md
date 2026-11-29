# Creation of Way-Buddy · Englische Transkriptprüfung

Die englische Fassung verwendet den veröffentlichten englischen Podcast. Die [deutsche dritte Fassung](../de/storyboard.md) ist die visuelle Vorlage. Die englische Aufnahme hat eine eigene Gliederung und eigene Zeitmarken. Sie vertieft die automatisierte Annotation, den Vergleich der Segmentierungsmodelle und die Machbarkeit auf dem Smartphone.

| Merkmal | Geprüfter Wert |
| --- | --- |
| Originalaufnahme | [Creation of Way-Buddy](https://github.com/KreutzM/owli-ai-landing/blob/main/public/podcasts/en/02-creation-of-waybuddy.mp3) |
| Git-Blob im Quellrepository und lokal | `68554a22d0893154183ff9c7846450c6cc56fc71` |
| SHA-256 | `43b52ae528b2e202ed0c4cf7932b242a98cde253c5314c33bfdad26aa7b79959` |
| Laufzeit und Format | 16:38,217 · MP3 · 44,1 kHz · Mono |
| Lokale Datei | `data/audio/02-creation-of-waybuddy.mp3` |

Die Aufnahme wurde über den Git-Blob abgerufen. `git hash-object` bestätigt seine Übereinstimmung mit der lokalen Datei. Owli-AI führt die Folge als englische KI-generierte Audiozusammenfassung. [Englischer Podcastkatalog](https://owli-ai.com/en/podcasts/)

## Fachliche Prüfung

Die Zeitmarken beziehen sich auf den Originalpodcast. Die Bildfassung kann Aussagen anhand der nachstehenden Quellen einordnen, während das Transkript dem gesprochenen Wortlaut folgt.

| Podcastzeit | Prüfbefund |
| --- | --- |
| 01:04–01:23 | Cityscapes, A2D2 und KITTI sind die genannten Datensätze aus Fahrzeugperspektive. Das Workshop-Paper beschreibt die Folgen für Merkmale aus Fußgängerperspektive in Abschnitt 2.2. |
| 02:57–04:21 | Grounding DINO lokalisiert Regionen anhand von Textprompts. Die ermittelten Rahmen dienen SAM als Eingabe für die Masken. Die Publikation nennt SwinT_OGC und ViT-H. |
| 04:21–06:08 | Tabelle 3 weist für automatisch annotierte Gehwegpixel eine IoU von 79,2 % aus. Von 293 BGH-Bildern blieben 215 als BGH-A erhalten. Die 73 % messen die Annahmequote bei der Bildprüfung. Die 50 manuell annotierten Bilder dienten zur Prüfung der Labelqualität. |
| 06:39–09:32 | Der Podcast spricht über Stable Diffusion, ControlNet und ADE20K sowie Versuche mit synthetischen Daten. Das Workshop-Paper dokumentiert seine Bedingungen für Offline-Augmentation separat. Tabelle 4 bestätigt im binären BGH-A-Versuch 69,5 → 75,8 % mIoU für Fast-SCNN. Die U-Net-Werte 59,2 → 69,6 % aus dem Podcast sind einer anders beschriebenen Versuchsanordnung zugeordnet. Tabelle 5 gibt 59,2 → 66,6 % mIoU für U-Net bei der Trennung von Fahrbahn und Gehweg mit Offline-Augmentation an. |
| 09:44–10:00 und 15:30–15:44 | Die im Podcast genannte Marke von 70 % IoU ist ein Zielwert des Gesprächs. IoU beschreibt die Überdeckung von Masken. Die Veröffentlichung untersucht Segmentierung und benennt Navigation im realen Einsatz und Nutzerevaluation als Aufgaben für weitere Forschung. |
| 10:09–11:03 | Die 83,0 % für DeepLabV3+ und 81,1 % für U-Net sind mIoU-Werte für binäre Gehwegsegmentierung auf BGH-A ohne Augmentation. BBGH ergänzt BGH-A um Bilder aus Sidewalk Semantic. Für Zahlenvergleiche zeigen Tabellen 4 und 5 die zugehörigen Versuchsbedingungen. |
| 10:58–11:57 | Die 74,3 % für DeepLabV3+ stammen laut Tabelle 5 aus der Segmentierung von Fahrbahn und Gehweg mit Augmentation. Die 232,5 fps für Fast-SCNN werden im Podcast als eigener Benchmark genannt. |
| 12:09–13:22 | Für den Smartphone-Prototyp nennt der Podcast ein Samsung A52s, TorchScript, rund 420 ms für DeepLabV3+ und 230 ms für BiSeNetV2. Die deutsche Folge nennt dieselben Inferenzzeiten pro Bild. Die halbe Sekunde beschreibt im englischen Gespräch die Anforderung an die gesamte Kette bis zur Rückmeldung. Die frühere Machbarkeitsstudie dokumentiert einen getrennten Aufbau mit Jetson Nano und Sprachausgabe. |
| 13:37–16:30 | Die Moderation diskutiert Fehler bei der Wegführung, den Bedarf an weiterer Erprobung und mögliche Tiefensensoren. Die Projektseite beschreibt WayBuddy als ergänzende Orientierungshilfe und erläutert die Stereo-Rückmeldung. |

Quellen für diese Einordnung sind das [ECCV-Workshop-Paper zur Annotation und Segmentierung](https://owli-ai.com/papers/ECCV_Workshop_2026_Paper_web.pdf), die frühere Machbarkeitsstudie [An Electronic Guide Dog for the Blind based on Artificial Neural Networks](https://owli-ai.com/papers/electronic-guide-dog-neural-networks.pdf) und die [WayBuddy-Projektseite](https://owli-ai.com/en/apps/way-buddy/).

## Lokale Prüffassung

WhisperX 3.8.6 transkribierte das Audio auf der CPU in INT8. Eine zweite automatische Erkennung ausgewählter Originalpassagen half bei der Prüfung von Fachbegriffen, Zahlen und kurzen Sprecherwechseln. 70 bearbeitete Passagen wurden an der Originalaufnahme erneut ausgerichtet. Die Prüffassung enthält 2 744 ausgerichtete Wörter und 274 Untertitelabschnitte. Sie markiert drei schwer verständliche Stellen bei 03:55, 11:00 und 12:34.

Die Dateien liegen in `data/alignment/02-creation-of-waybuddy-en/`. `WayBuddy-EN-Transcript-Review.html` enthält die Originalaufnahme, anklickbare Hörmarken und das vollständige Transkript. `WayBuddy-EN-Transcript-Review.srt` nutzt dieselbe Zeitbasis. `corrected.json` und `corrected.words.json` enthalten den korrigierten Wortlaut und die Wortzeitmarken. Die Zeitmarken sind überschneidungsfrei und liegen innerhalb der Aufnahme. Chromium bestätigte das Springen zur Hörmarke und die Wiedergabe.

Text und Timing wurden im Chat freigegeben. Das [englische Episodenmanifest](episode.json) bindet die freigegebenen Wortzeitmarken per SHA-256 an `data/alignment/02-entstehung-von-waybuddy-en/02-entstehung-von-waybuddy.json`.
