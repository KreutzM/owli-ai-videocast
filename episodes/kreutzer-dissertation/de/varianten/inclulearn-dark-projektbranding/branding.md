# Millimeter war gestern · IncluLearn.ai-Projektbranding im Dark Mode

Visuelle und akustische Referenz ist die veröffentlichungsfertige deutsche Fassung im lokalen Paket `data/publishing/inclulearn-ai-de`. Im Vorspann stehen das horizontale IncluLearn.ai-Dark-Logo und das THM-Logo. Der Nachspann übernimmt die Projektrollen, den EFRE-Hinweis, die EU-Kofinanzierungsmarke und die freigegebene Förderansage. Die Förderung ist dem Projekt IncluLearn.ai zugeordnet. Die Quellenzeile zur Dissertation steht am Ende der Roboterfahrt vor der Fördertafel.

| Zeit der Vollfassung | Inhalt |
| --- | --- |
| 00:00.000–00:05.000 | Stummer Vorspann mit Projektsignet, Episodentitel und THM-Logo. |
| 00:05.000–20:03.433 | Originalpodcast und freigegebene Roboterfahrt. Die 358 Podcast-Zeitmarken beginnen jeweils fünf Sekunden später. |
| 20:03.433–20:05.433 | Zwei Sekunden Tonpause auf dem Schlussbild. |
| 20:05.433–20:43.433 | Dunkle Projekt- und Fördertafel. Die Ansagedatei umfasst 25,320 Sekunden. Anschließend steht die Tafel 12,680 Sekunden zum Lesen. |

## Bild und Ton

- Das IncluLearn.ai-Logo ist `SVG/10_Logo_horizontal_DARK.svg` aus `assets/branding/IncluLearn_ai_LogoSet_Light_Dark_V7_komplett.zip`. Daneben wird das Original `assets/branding/thm-logo.png` proportional eingebettet. Die Hochschulbezeichnung steht zusätzlich in heller Schrift auf dunkelblauem Grund.
- Der deutsche Negativsatz `assets/branding/Efre/eu-cofunded-de-horizontal-negative.png` stammt bytegleich aus dem benachbarten Repository `pes-lehrvideos`. SHA-256 `3709384db5244b9a9749f1d23ea49424fdf318e61a3955ba229bf5d5d561c7f4`. Die weiße Unterlegung am Flaggenrand entspricht dort `fundingLogoGeometry`. Die sichtbare Flagge misst hier rund 159 px in der Höhe. Die Bildbereiche von IncluLearn.ai und THM messen 120 bzw. 96 px. [EU-Originalarchiv](https://ec.europa.eu/regional_policy/sources/information-sources/logo-download-center/co-funded_de.zip)
- Die Förderansage ist `assets/approved/inclulearn-branding/foerderhinweis.wav`. SHA-256 `3cc79d42ebc62a767473628548b5af646dc98b0bcbb157f5184cb3e1634ad24b`. Die Vorlage wurde mit Google TTS über OpenRouter und der Stimme Charon erzeugt. Gemessene integrierte Lautheit −17,6 LUFS für die Ansage und −16,0 LUFS für den Originalpodcast. [Sprechertext und Herkunft](../../../../04-projekt-vorstellung-inclulearn-ai/de/varianten/zweitfassung-branding/branding.md)
- Die separate SRT ergänzt sechs bereits geprüfte Förder-Zeitmarken aus den [Veröffentlichungsmetadaten der Vorlage](../../../../04-projekt-vorstellung-inclulearn-ai/de/publishing.json).

## Vorschau

Die lokale Vorschau dauert 1:19,233. Sie zeigt beide Tafeln, die erste Roboterfahrt, das Ende des Podcasts und die vollständige Förderansage. Der Schnitt zwischen den Podcastausschnitten liegt bei 00:25.533. Die Fördertafel beginnt bei 00:41.233. Beide Übergänge gehen über einen dunkelblauen Zwischenframe. Die Freigabe für den vollständigen Export erfolgte am 30. November 2026.

Die Sichtprüfung umfasst 16 Einzelbilder aus der MP4. Die Tonprüfung bestätigt den erwarteten Versatz in sechs Podcastfenstern und vier Fenstern der Förderansage. Die sechs Förder-Zeitmarken stimmen nach der Verschiebung mit der SRT des Veröffentlichungspakets überein. `ffprobe` zeigt eine H.264-Videospur in 1920 × 1080 bei 30 fps und eine AAC-Audiospur. Die lokalen Ergebnisse liegen in `pruefergebnisse-inclulearn-dark-projektbranding-vorschau.json`. Manifestvalidierung, 31 Pytest-Tests, Ruff und TypeScript waren erfolgreich.

```bash
python3 episodes/kreutzer-dissertation/de/varianten/inclulearn-dark/tafeln.py --projektbranding
uv run --locked owli validate episodes/kreutzer-dissertation/de/varianten/inclulearn-dark-projektbranding/episode.json
uv run --locked owli prepare episodes/kreutzer-dissertation/de/varianten/inclulearn-dark-projektbranding/episode.json
node episodes/kreutzer-dissertation/de/folge-rendern.mjs --inclulearn-dark-projektbranding --vorschau
uv run --locked python episodes/kreutzer-dissertation/de/varianten/inclulearn-dark/untertitel.py --projektbranding --vorschau
```

## Vollständiger Export

Die letzten beiden Befehle ohne `--vorschau` erzeugen die Vollfassung und ihre separate SRT. Die Dateien `Millimeter-war-gestern-DE-IncluLearn-Dark-Projektbranding.mp4` und `Millimeter-war-gestern-DE-IncluLearn-Dark-Projektbranding.srt` liegen unter `data/renders/kreutzer-dissertation/`.

`ffprobe` bestätigt 20:43,433 Laufzeit, eine H.264-Videospur in 1920 × 1080 bei 30 fps und eine AAC-Audiospur in Mono mit 44,1 kHz.

Die Sichtprüfung umfasste beide Tafeln und Übergänge am fertigen Video. 264 dekodierte Einzelbilder aus allen 88 Szenen wurden mit der freigegebenen Roboterfahrt verglichen. 25 Tonstichproben aus dem Podcast und vier aus der Förderansage entsprachen samplegenau den geplanten Versätzen. Alle 358 Podcast- und sechs Förder-Zeitmarken wurden mit den freigegebenen SRTs abgeglichen. Die lokalen Ergebnisse und Prüfbilder stehen in `pruefergebnisse-inclulearn-dark-projektbranding.json` und `Bildpruefung-IncluLearn-Dark-Projektbranding.jpg`.
