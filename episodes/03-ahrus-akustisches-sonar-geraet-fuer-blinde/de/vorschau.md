# Vorschau zur Exportfreigabe

Lokal abspielbar unter `data/renders/ahrus-vorschau/index.html`. Drei Remotion-Teilrenders mit Originalton, 960 × 540, 30 fps, H.264 und AAC. Das Vorschau-Manifest enthält die für diese Fenster benötigten Szenen auf der Originalzeitachse.

| Datei | Frames der Folge (inklusive) | Bilddauer |
|---|---|---|
| flur.mp4 | 180–449 | 9,0 s |
| array.mp4 | 17100–17669 | 19,0 s |
| evaluation.mp4 | 33470–34060 | 19,7 s |

ffprobe bestätigt je eine Bild- und Tonspur. Die extrahierten Prüfbilder zeigen die KI-Kennzeichnung, das freigestellte Array, die Fachbeschriftungen und die beiden Ergebnisgrafiken. Sprachuntertitel sind ausgeschaltet. Das Array erscheint bei Vorschauframe 145, die Ergebniszeilen bei Frame 277 und 540 im Evaluationsclip. Die Wechsel liegen jeweils auf dem ersten Frame ab der entsprechenden Wortmarke.

An zwei Stellen pro Clip wurden je 1,5 Sekunden des decodierten AAC-Tons per Kreuzkorrelation mit der Original-MP3 verglichen. Bei 8 kHz Prüf-Abtastrate ergaben alle sechs Messungen 0 ms Versatz (normierte Korrelation 0,9985 bis 0,9992). Die Tonprüfung war messtechnisch. Die Hörabnahme erfolgt über die drei Clips.

Vorschau-Manifest validiert, 18 Tests erfolgreich, Ruff und TypeScript erfolgreich. Der vollständige Export wurde im Chat am 19. November 2026 freigegeben.
