# AHRUS 3D · Deutscher Vor- und Nachspann

Die gebrandete Variante übernimmt die 86 Einstellungen, die deutschen Transkriptzeiten und den Originalton der [freigegebenen 3D-Fassung](../3d/vorschau.md) aus [PR #16](https://github.com/KreutzM/owli-ai-videocast/pull/16). Das [3D-Storyboard](../3d/storyboard.md) und das [Bildprotokoll](../3d/bildprotokoll.md) gelten auch für diese Montage.

## Gestaltung und Ton

- Der fünfsekündige Vorspann verwendet das freigegebene helle Serienlayout mit IncluLearn.ai und THM. Der AHRUS-Titel wurde in den Titelbereich der Serienvorlage gesetzt. Die Karte liegt als verlustfreies Full-HD-PNG in `assets/approved/ahrus/vorspann-de.png`.
- Die Fördertafel und die deutsche Google-/Charon-Ansage stammen aus dem [freigegebenen IncluLearn.ai-Branding](../../../../04-projekt-vorstellung-inclulearn-ai/de/varianten/zweitfassung-branding/branding.md). Der gesprochene Förderhinweis benennt das Projekt IncluLearn.ai. Der AHRUS-Beitrag selbst weist auf die HCII-Publikation von 2018 hin.
- Die 25,32 Sekunden lange Charon-Aufnahme hat SHA-256 `3cc79d42ebc62a767473628548b5af646dc98b0bcbb157f5184cb3e1634ad24b`. Originalpodcast und Ansage liegen bei −16,5 beziehungsweise −17,6 LUFS.
- Das letzte Bild der 3D-Fassung steht während der zweisekündigen Tonpause. Während der letzten acht Frames der Pause blendet die Fördertafel ein. Nach der Ansage sind 12,68 Sekunden zum Lesen vorgesehen.

| Zeitpunkt im Film bei 30 fps | Einstellung |
| --- | --- |
| 00:00,000 | Heller AHRUS-Vorspann |
| 00:05,000 | Deutscher Originalpodcast und 3D-Bildfolge |
| 24:19,900 | Ende des Hauptteils, Beginn der Tonpause |
| 24:21,900 | Fördertafel und Charon-Ansage |
| 24:59,900 | Ende des Films |

## Geprüfte Vorschau

Die Vorschau zeigt 00:00,000–00:14,000 und 24:12,000–24:59,900 der gebrandeten Zeitachse. Im Zusammenschnitt beginnt der zweite Ausschnitt bei 00:14,000. Die Tonpause liegt bei 00:21,900–00:23,900.

- MP4 `data/renders/ahrus-3d-branding/vorschau/AHRUS-DE-3D-Branding-Vorschau.mp4` · 61,9 Sekunden · 960 × 540 bei 30 fps · eine H.264-Bildspur und eine AAC-Tonspur.
- 32 decodierte Prüfbilder decken Vorspann, Übergänge und Fördertafel ab. In zehn Tonfenstern lag der gemessene Versatz bei 0 ms. Die Pause wurde im decodierten AAC geprüft. `Bildkontrolle.jpg`, `ffprobe.json` und `Pruefung.txt` liegen im Vorschauordner.
- `burnCaptions` ist false. Die MP4 hat keine Untertitelspur. Prüffassung mit 12 Cues unter `data/captions/ahrus-de-3d-branding-preview-review.srt` und YouTube-SRT der gesamten Folge mit 368 Cues unter `data/captions/ahrus-de-3d-branding-youtube.srt`.
- Manifestvalidierung, 19 Python-Tests, Ruff und TypeScript sind lokal bestanden.

Die gebrandete Vorschau steht zur Freigabe des vollständigen Exports aus.
