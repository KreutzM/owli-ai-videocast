# Millimeter war gestern · IncluLearn.ai Dark Mode

Die Fassung mit THM-Logo und gesprochener EFRE-Fördertafel ist separat dokumentiert. [IncluLearn.ai-Projektbranding im Dark Mode](../inclulearn-dark-projektbranding/branding.md)

Die Variante verwendet die freigegebene Roboterfahrt als Grundlage. Der Podcast und die Szeneneinstellungen liegen auf derselben relativen Zeitachse. IncluLearn.ai ist die Projektmarke der Rahmung. Die Quellenzeile im Nachspann nennt Michael Kreutzer, das Jahr der Dissertation und die beiden Hochschulen. Der Nachspann enthält die Projektwebsite.

| Zeit der vollständigen Fassung | Inhalt |
| --- | --- |
| 00:00.000–00:05.000 | Vorspann mit horizontalem Dark-Logo, Owli-AI Videocast, Titel und bearbeiteter Messzellenillustration. |
| 00:05.000–20:03.433 | Originalpodcast und Roboterfahrt. Die externe SRT beginnt entsprechend fünf Sekunden später. |
| 20:03.433–20:05.433 | Zwei Sekunden Pause auf dem Schlussbild. |
| 20:05.433–20:13.433 | Nachspann mit Dark-Logo, Quellenzeile und Projektwebsite. |

Vor- und Nachspann sind stumm. An den beiden Übergängen werden die Titel jeweils über einen dunkelblauen Zwischenframe gewechselt. Das Original bleibt als Quelldatei erhalten. Der Export codiert den Podcast und die Pausen zusammen als eine durchgehende AAC-Spur. Die SRT liegt separat vor.

## Bildquellen

- Das horizontale `10_Logo_horizontal_DARK.svg` stammt unverändert aus dem bereitgestellten Archiv `assets/branding/IncluLearn_ai_LogoSet_Light_Dark_V7_komplett.zip`.
- Der Vorspann verwendet einen Ausschnitt der freigegebenen KI-Illustration `assets/approved/kreutzer-dissertation/01-messzelle.png` mit dunkelblauem Verlauf. Die Kennzeichnung steht im Bild. Der Prompt und die ursprüngliche Verwendung sind im [Bildprotokoll](../../bildprotokoll.md) erfasst.
- Die Quellenzeile stützt sich auf Michael Kreutzers Dissertation von 2016, *Entwurf, Simulation und Optimierung mehrkamerabasierter 6D-Pose-Messsysteme zur Verringerung der Positionsunsicherheit in der robotergestützten Koordinatenmesstechnik*, und die Quellenangaben der [freigegebenen Folge](../../storyboard.md).

## Vorschau

Die 49,233 Sekunden lange Vorschau verbindet den Vorspann und die erste Roboterfahrt mit den letzten 13,7 Sekunden des Podcasts, der Pause und dem Nachspann. Die Ausschnitte treffen sich bei 00:25.533. Sie enthalten den Originalton und eine entsprechend gekürzte SRT. Die Freigabe für den vollständigen Export erfolgte am 30. November 2026.

`ffprobe` bestätigt eine H.264-Videospur in 1920 × 1080 bei 30 fps und eine AAC-Tonspur. Der Vergleich der decodierten Tonspuren ergab in sechs Stichproben den erwarteten Versatz ohne Abweichung um ein Sample. Die Sichtprüfung von 16 Einzelbildern der MP4 umfasst die Tafeln, die Übergänge, die Roboterfahrt und den Schnitt zwischen den Ausschnitten. Manifestvalidierung, 31 Pytest-Tests, Ruff und TypeScript waren erfolgreich. Die lokalen Messergebnisse stehen in `pruefergebnisse-inclulearn-dark-vorschau.json`.

```bash
python3 episodes/kreutzer-dissertation/de/varianten/inclulearn-dark/tafeln.py
uv run --locked owli validate episodes/kreutzer-dissertation/de/varianten/inclulearn-dark/episode.json
uv run --locked owli prepare episodes/kreutzer-dissertation/de/varianten/inclulearn-dark/episode.json
node episodes/kreutzer-dissertation/de/folge-rendern.mjs --inclulearn-dark --vorschau
uv run --locked python episodes/kreutzer-dissertation/de/varianten/inclulearn-dark/untertitel.py --vorschau
```

Bei einer neuen Arbeitskopie werden die vorbereiteten Medien und die lokale, freigegebene SRT der [Roboterfahrt](../roboterfahrt/roboterfahrt.md) benötigt. Die letzten beiden Befehle ohne `--vorschau` erzeugen die Vollfassung und die zeitlich angepasste SRT.

## Vollständiger Export

Die Ausgaben `Millimeter-war-gestern-DE-IncluLearn-Dark.mp4` und `Millimeter-war-gestern-DE-IncluLearn-Dark.srt` liegen in `data/renders/kreutzer-dissertation/`. Die MP4 dauert 20:13,433 und enthält eine H.264-Videospur mit 1920 × 1080 bei 30 fps sowie eine AAC-Tonspur. Alle 358 SRT-Zeitmarken haben den Versatz von genau 5.000 ms.

264 dekodierte Einzelbilder aus allen 88 Szenen wurden mit der freigegebenen Roboterfahrt verglichen. Die Sichtprüfung der Vollfassung umfasst die beiden Tafeln, ihre Übergänge und die erste Roboterfahrt. Der Tonvergleich mit dem Original ergab in 25 Stichproben den vorgesehenen Versatz von fünf Sekunden. Die Ergebnisse und Prüfbilder stehen in `pruefergebnisse-inclulearn-dark.json` und `Bildpruefung-IncluLearn-Dark.jpg`.
