# IncluLearn.ai · Zweitfassung mit Projektbranding

Die Grafikfolge und ihre Originalaufnahme stammen aus der deutschen Zweitfassung. Die sichtbare Schreibweise des Projektnamens im Variantenmanifest folgt dem Logo-Set V7. Die vollständige Montage umfasst bei 30 fps 150 Frames Vorspann, 30 478 Frames Fachfolge und 1 140 Frames Nachspann. Der Originalton beginnt bei 00:05,000, der Förderhinweis bei 17:00,933. Die Dauer beträgt 17:38,933.

## Bild und Ton

- Tafeln im Hintergrundfarbton des Mittelteils (`#F0E8D9`) mit dem horizontalen Logo für hellen Hintergrund aus dem bereitgestellten Archiv, Datei `SVG/02_Logo_horizontal.svg`. THM verwendet `assets/branding/thm-logo.png`, der Förderhinweis die horizontale positive deutsche JPEG-Datei aus `assets/branding/Efre/`. Die [Tafelherstellung](tafeln.py) bettet die Originaldateien proportional ein. Referenz für die Rollenbezeichnungen und die Einblendzeiten ist die deutsche PES-Förderfolie.
- Die 788 Originalpixel hohe Flagge erscheint bei 1920 × 1080 rund 157 Pixel hoch. Die Bildbereiche der beiden anderen Logos auf der Förderfolie sind 120 und 96 Pixel hoch.
- Die deutsche Förderansage wurde über den PES-Sprachadapter bei OpenRouter mit Google TTS erzeugt. Modell `google/gemini-3.8-flash-tts`, Stimme `Charon`, eine zusammenhängende Aufnahme mit 24 kHz in Mono. Die Aufnahme dauert 25,32 Sekunden, danach bleiben 12,68 Sekunden zum Lesen. Gemessene Lautheit der Ansage −17,6 LUFS, Originalpodcast −16,7 LUFS. SHA-256 der WAV-Datei: `3cc79d42ebc62a767473628548b5af646dc98b0bcbb157f5184cb3e1634ad24b`. [Sprechertext](foerdertext.txt).
- Keine eingebrannten Sprachuntertitel. Alle 43 Einstellungen nutzen die volle Bildhöhe. Die separat vorbereitete SRT der Fachfolge enthält den fünfsekündigen Vorspannversatz. Die SRT umfasst die Podcastaufnahme, der Fördertext steht separat bereit.

## Vorschau zur Freigabe

`data/renders/inclulearn-zweitfassung-branding/IncluLearn-ai-Zweitfassung-Branding-Vorschau.mp4` zeigt den Vorspann, Anfang und Ende der Fachfolge und die vollständige Fördertafel. Laufzeit 1:09,133 bei 960 × 540 und 30 fps. Nachspann ab 00:31,133. Zwei Tonvergleiche mit der Originalaufnahme und zwei mit der Förderansage ergaben jeweils 0 ms Versatz. Der Vorlauf und die Schlussruhe wurden auf Stille geprüft. Standbilder der beiden Tafeln und der Übergänge liegen neben der Vorschau.

## Lokal vorbereiten

Aus dem Repository-Stamm mit `uv run --locked owli prepare episodes/04-projekt-vorstellung-inclulearn-ai/de/varianten/zweitfassung-branding/episode.json` die Medien bereitstellen. Für Remotion verwendet die Komposition `OwliPodcast` die Datei `data/manifests/04-projekt-vorstellung-inclulearn-ai-de.zweitfassung-branding.json` als Props. Der vollständige Export wurde am 28. November 2026 im Chat freigegeben. Auf die anschließende Korrektur zum TTS-Verfahren hin wurde die Förderansage für Folge und Vorschau mit Charon neu eingesprochen.

## Geprüfte Folge

Die vollständige MP4 liegt unter `data/renders/inclulearn-zweitfassung-branding/folge/IncluLearn-ai-Zweitfassung-Branding.mp4`. Die Dateien `ffprobe.json` und `Endkontrolle.txt` im selben Ordner dokumentieren die Spuren und Messwerte. 157 decodierte Prüfbilder deckten alle Bildwechsel und die Abschnittsgrenzen des Exports ab. Der untere Bildrand wurde in allen Prüfbildern mit dem gemeinsamen Hintergrundfarbton abgeglichen. Die AAC-Spur stimmt per SHA-256 mit der Charon-Fassung überein. Zwölf Stichproben wurden mit der freigegebenen Vorschau verglichen. In 43 Tonfenstern der Originalaufnahme und vier der Förderansage lag der gemessene Versatz bei 0 ms. Manifestvalidierung, 19 Python-Tests, Ruff und TypeScript waren erfolgreich.
