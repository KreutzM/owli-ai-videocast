# Bildgeschichte · Bewegte Vorschau

Die Motive und das Storyboard wurden am 28. November 2026 im Chat freigegeben. Vier zusammenhängende Ausschnitte aus der deutschen Originalaufnahme bilden die lokale Datei `data/renders/inclulearn-bildgeschichte/vorschau/IncluLearn-ai-Bildgeschichte-Vorschau.mp4`.

| Vorschau ab | Zeitbereich in der gebrandeten Langfassung | Motiv |
|---|---|---|
| 00:00,000 | 00:07,600–00:28,000 | Hörsaal, Kurve und leere Abbildung |
| 00:20,400 | 03:39,800–04:01,300 | Elektrische Verbindung, R1 und 100 Ω |
| 00:41,900 | 05:12,400–05:31,300 | Kamerafahrt vom Plan zum Tastrelief und Hand an der Tastvorlage |
| 01:00,800 | 06:19,500–06:39,100 | Lehrkraft, Erstentwurf und korrigierter Anschluss |

Für die Montage wurden die gesprochenen Schlüsselwörter in der MP3 lokal abgeglichen. In der Vorschau beginnt die Handaufnahme bei „fühlen“ (00:57,433); die Korrektur von C zu B erscheint bei „korrigiert“ (01:16,233). Die neue 3D-Geometrieansicht wurde mit Three.js und Remotion bei 30 fps gerendert.

ffprobe bestätigt 2412 Bilder, 960 × 540, 30 fps, eine H.264-Spur, eine AAC-Spur und 1:20,400 Laufzeit. 40 decodierte Prüfbilder wurden mit den Remotion-Bildern verglichen. Vier Bildreihen dokumentieren die Einstellungen in `Bildkontrolle.jpg` im Vorschauordner. Der Vergleich mit der MP3 ergab an zwölf Prüfstellen einen maximalen absoluten Tonversatz von 0 ms. Manifestvalidierung, 19 Python-Tests, Ruff und TypeScript erfolgreich. Der vollständige Full-HD-Export wurde im Chat freigegeben.

## Vollständige Folge

Die fertige Datei liegt unter `data/renders/inclulearn-bildgeschichte/folge/IncluLearn-ai-Bildgeschichte.mp4`. Der Export umfasst 31 828 Bilder bei 30 fps, 1920 × 1080, H.264 und eine deutsche AAC-Tonspur mit 48 kHz. Laufzeit 17:40,933. Der Podcast und die Charon-Aufnahme sind durch eine zweisekündige Tonpause getrennt. Das letzte Bild des Mittelteils bleibt während der Pause sichtbar und blendet zur Fördertafel über. Die Titelkarte ist ein verlustfreies Full-HD-Standbild aus der freigegebenen Branding-Fassung.

349 decodierte Prüfbilder decken alle Bildwechsel ab. Weitere 20 Vergleichsbilder wurden gegen die freigegebene Vorschau geprüft. An 50 Tonstellen der Originalaufnahme und vier Stellen der Förderansage betrug der gemessene Versatz 0 ms. Der Exportordner enthält die ffprobe-Daten, die Bildkontrolle und den Prüfbericht einschließlich der SHA-256-Prüfsumme.
