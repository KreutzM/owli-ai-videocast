# Bildprotokoll zur Zweitfassung

**Storyboard und Motive am 19.11.2026 freigegeben.** Alle 43 Einstellungen sind neu für diese Fassung gezeichnete SVG-Tafeln. Die Quelldateien in [assets/approved/inclulearn-zweitfassung](../../../assets/approved/inclulearn-zweitfassung/) enthalten die sichtbaren Texte, Formen und Verbindungen. Im [Storyboard](storyboard.md) ist jede Tafel mit ihrem Einsatz im Originalton verknüpft. Die Grafiken entstanden als Vektorcode ohne Bildgenerator oder externe Bildvorlagen.

R1 mit 100 Ω zwischen A und B ist ein redaktionelles Lehrbeispiel. Die Reliefskizze veranschaulicht eine Ausgabeform. Ihre taktile Nutzbarkeit müsste an einem realen Modell geprüft werden. Beim Schwingkreis zeigt das Bild ausdrücklich einen Ausschnitt mit R und L. Der Kondensator wird im Begleittext genannt.

Die Tafel zu Chart4Blind zeigt die in der Veröffentlichung untersuchten Liniendiagramme. Die Laufzeittafel beim ersten Hinweis auf drei Jahre setzt der Angabe im Originalton den bewilligten Zeitraum gegenüber. [Chart4Blind](https://arxiv.org/abs/2403.06693) · [IncluLearn.AI-Projektseite](https://owli-ai.com/research/projects/inclulearn-ai/)

## Stand der Abnahme

| Schritt | Nachweis |
|---|---|
| Original und Transkript | Git-Blob der MP3 gemäß Epic `4afa2a73c5debed74775f2ac69514b744b347e25`. Das freigegebene Alignment ist im Manifest per SHA-256 gebunden. |
| Storyboard und Bildmaterial | Freigabe im Chat für alle 43 Tafeln und ihre Einsätze. Die SVG-Dateien wurden unverändert in den Freigabeordner übernommen. |
| Vorschau | Vier Ausschnitte gerendert und geprüft. Die Sichtung durch die Redaktion steht aus. |
| Export | Freigabe nach Sichtung der Vorschau offen. Zielformat 1920 × 1080, 30 fps, H.264/AAC mit Originalton und separat ladbarer deutscher SRT. |

## Sichtprüfung der Vorschau

Die lokale Datei `data/renders/inclulearn-zweitfassung/Vorschau.mp4` enthält 65,2 Sekunden bei 960 × 540 und 30 fps. Die vier Ausschnitte stammen aus der Remotion-Komposition mit dem vorbereiteten Folgenmanifest und der Original-MP3. Die nebenliegende `Vorschau.de.srt` ist auf den Zusammenschnitt getaktet. `IncluLearn-AI.de.srt` enthält die ganze Folge.

| Bildwechsel in der Originalfolge | Frame in der Vorschau (ab 0) | Beobachtung am gerenderten Bild |
|---|---:|---|
| 00:14,301 | 430 | Zur Frage nach der fehlenden Grafik wechselt die Lehrfolie zur Gegenüberstellung von Kurve und Leerstelle. |
| 09:26,420 | 802 | Beim Wechsel vom Katzenbeispiel zum Schaltplan erscheint der Ausschnitt mit Widerstand und Spule. Die Erläuterung nennt den Kondensator für den vollständigen RLC-Schwingkreis. |
| 11:47,501 | 1424 | Zur gesprochenen Angabe von drei Jahren erscheinen Anfangs- und Enddatum der bewilligten Laufzeit. |
| 16:27,869 | 1698 | Beim Wortwechsel zum UML-Beispiel wechselt das elektrische Schaltzeichen zur Beziehung zwischen Modul und Kurs. |

In allen vier Fällen liegt der sichtbare Wechsel auf dem ersten vorgesehenen Frame. An je zwei Stellen pro Ausschnitt wurde die dekodierte AAC-Spur per Kreuzkorrelation mit der Original-MP3 verglichen. Bei 8 kHz Abtastrate betrug die größte gemessene Abweichung eine Probe (0,125 ms).

Im ersten Testbild berührten zugeschaltete Untertitel die Bildunterschrift. Die Zweitfassung reserviert unten 16 % der Bildhöhe für die Wiedergabe der Sprachuntertitel. An drei Stellen der korrigierten Vorschau blieb die Darstellung mit zugeschalteter Spur auf diesen Bereich beschränkt. Die deutsche MP4-Textspur ist weder als Standard noch als erzwungen markiert.
