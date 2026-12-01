# Lehrvideo Industrierobotik – Produktionsanleitung

Der [Sprechertext](sprechertext.md), das [Storyboard](storyboard.md), das redaktionelle Timing, das Bildkonzept und der 75-Sekunden-Demonstrator sind freigegeben. Für die Narration ist Google Charon freigegeben. Der [Masterplan](MASTERPLAN.md) beschreibt die Lernziele und die [Fachprüfung](fachpruefung.md) protokolliert die Abnahmen.

Die korrigierten Full-HD-Referenzen zur zweiten visuellen Prüfung liegen in `data/renders/industrierobotik-grundlagen/review-vq2/`. Die [Review-Dokumentation](visual-review-2.md) ordnet die Korrekturen den Findings und Issues zu und beschreibt ihre Reproduktion.

Die vollständige Full-HD-Prüffassung nach FQ-01 bis FQ-04 liegt lokal unter `data/renders/industrierobotik-grundlagen/review-final/Industrierobotik-Final-Review-DE.mp4`. Die [abschließende visuelle Prüfung](final-visual-review.md) enthält den Prüfbericht, die Pfade zur separaten SRT und zu den Kontaktbögen sowie die Reproduktionsanleitung.

## Vollständige Vorschau mit Charon

Die isolierte Fassung `review-barrierearm` dauert 19:30. Im lokalen Ordner `data/renders/industrierobotik-grundlagen/review-charon-2/` liegen die Vorschau, die separate deutsche SRT und die Bild- und Tonprüfungen. Die Vorschau nutzt 1280 × 720 Pixel bei 15 fps. Der niedrigere Bildtakt verkürzt den lokalen Software-Render. Der freizugebende Endexport behält die Zielvorgaben 1920 × 1080 und 30 fps. Das Lehrlayout reserviert unten 16 Prozent für optionale Untertitel des Players.

Die WAV-Dateien für die 57 Passagen kamen aus dem OpenRouter-Workflow von `../pes-lehrvideos` mit `google/gemini-3.8-flash-tts` und Charon. `narration.py` zerlegt den freigegebenen Sprechertext, überspringt schriftliche Regieanweisungen und baut die geprüften WAV-Passagen mit Lehrpausen zusammen. Die Audioquelle bleibt lokal mit Manifest und Hashes erhalten. [OpenRouter-Modell](https://openrouter.ai/google/gemini-3.8-flash-tts)

Reproduktion mit den vorhandenen WAV-Caches. Die Befehle laufen aus dem Repository-Stamm:

```bash
export REMOTION_BROWSER_EXECUTABLE="$(command -v chromium)"
export TORCH_HOME="$PWD/data/models/torch" NLTK_DATA="$PWD/data/models/nltk" HF_HUB_OFFLINE=1
EP=episodes/industrierobotik-grundlagen/de
SOURCE=data/audio/industrierobotik-charon-1
MIX="$SOURCE/abmischung-2"
ASSETS=data/scene-assets/industrierobotik-review-charon-2
OUT=data/renders/industrierobotik-grundlagen/review-charon-2
mkdir -p "$MIX" "$OUT/teile"
uv run --locked python "$EP/narration.py" "$SOURCE" --assemble "$MIX/Industrierobotik-Charon-DE.wav"
uv run --locked owli align "$MIX/Industrierobotik-Charon-DE.wav" "$MIX/corrected.json" --language de
uv run --locked python "$EP/narration.py" "$MIX" --cues
uv run --locked python "$EP/narration.py" "$MIX" --subtitles "$OUT/Industrierobotik-Vorschau-Charon.srt"
ffmpeg -v error -n -i "$MIX/Industrierobotik-Charon-DE.wav" -af 'volume=0.3dB,alimiter=limit=0.7499:attack=5:release=45:level=false:latency=true' -ar 24000 -ac 1 -c:a pcm_s16le "$MIX/Industrierobotik-Charon-DE-Review.wav"
uv run --locked python "$EP/plan.py" --production --timings "$MIX/timings.json" --cues "$MIX/cues.json" --output-dir "$ASSETS"
ROBOTIK_OUT="$ASSETS" node "$EP/modelle.mjs"
uv run --locked python "$EP/manifest.py" --assets-dir "$ASSETS" --audio "$MIX/Industrierobotik-Charon-DE-Review.wav" --captions "$MIX/review-captions.json"
jq '.variant = "review-barrierearm"' "$ASSETS/episode-review.json" > "$ASSETS/episode-review-barrierearm.json"
uv run --locked owli validate "$ASSETS/episode-review-barrierearm.json"
uv run --locked owli prepare "$ASSETS/episode-review-barrierearm.json"
cd video
parts=(0-2699 2700-6299 6300-10049 10050-13949 13950-17549)
for idx in "${!parts[@]}"; do
  npx --no-install remotion render src/index.ts OwliPodcast "../$OUT/teile/teil-$((idx+1)).mp4" --props=../data/manifests/industrierobotik-grundlagen-de.review-barrierearm.json --fps=15 --duration=17550 --frames="${parts[$idx]}" --scale=0.6666666666666666 --concurrency=5 --codec=h264 --x264-preset=fast --muted --gl=swangle --browser-executable="$REMOTION_BROWSER_EXECUTABLE"
done
printf "file 'teil-%s.mp4'\n" 1 2 3 4 5 > "../$OUT/teile/concat.txt"
ffmpeg -v error -n -safe 0 -f concat -i "../$OUT/teile/concat.txt" -i "../$MIX/Industrierobotik-Charon-DE-Review.wav" -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 128k -movflags +faststart "../$OUT/Industrierobotik-Vorschau-Charon.mp4"
```

Für eine neue Iteration eignen sich eigene Ausgabeordner. Das freigegebene Quellaudio, die stumme Demonstrator-MP4 und die zugehörigen Veröffentlichungsdateien bleiben bei der Prüfung separat.

## Demonstrator zur visuellen Freigabe

Die stumme 75-Sekunden-Fassung liegt lokal unter `data/renders/industrierobotik-grundlagen/demonstrator-1/Industrierobotik-Demonstrator-75s.mp4`. Die fünf Szenen verwenden dieselbe Modell- und Rendering-Pipeline wie die geplante Folge.

| Zeit | Bildschwerpunkt |
| --- | --- |
| 00:00–00:20 | Pick-and-Place in Totale und synchroner Nahansicht |
| 00:20–00:35 | Sechs isolierte Gelenkdrehungen mit Winkel und Intervallgeschwindigkeit |
| 00:35–00:47 | Zwei gültige Handgelenkstellungen, eine TCP-Pose. Die rechte Kamera wechselt nach der gemeinsamen Perspektive in eine zweite Blickrichtung. |
| 00:47–01:00 | Vier Schritte der klassischen DH-Transformation |
| 01:00–01:15 | PTP/LIN/CIRC in maßstäblichen Draufsichten mit TCP-Markern. Ab 01:06 zeigen die Panels Winkel und Winkelgeschwindigkeit von A1 mit Zeitcursor. |

Die Diagramme verwenden gemeinsame Achsenskalierungen für alle drei Bewegungsarten. Winkel kommen aus den Gelenk-Keyframes. Die Geschwindigkeitskurven zeigen die abschnittsweise Änderung `Δq / Δt` an den exportierten Float32-Zeitwerten. Nach dem Ende der Gelenkbewegung hält der Zeitcursor am letzten Zeitpunkt. Die TCP-Marker in der Draufsicht interpolieren die berechneten kartesischen Stützstellen.

Reproduktion aus dem Repository-Stamm. Für weitere Versionen eigene Asset-, Varianten- und Ausgabeordner wählen:

```bash
export REMOTION_BROWSER_EXECUTABLE="$(command -v chromium)"
EPISODE=episodes/industrierobotik-grundlagen/de
ASSETS=data/scene-assets/industrierobotik-demonstrator-1
OUTPUT=data/renders/industrierobotik-grundlagen/demonstrator-1
mkdir -p "$OUTPUT"
uv run --locked python "$EPISODE/plan.py" --timings "$EPISODE/timings.referenz.json" --output-dir "$ASSETS"
for scene in intro axes ik6r dh trajectory; do
  ROBOTIK_OUT="$ASSETS" ROBOTIK_SCENE="$scene" node "$EPISODE/modelle.mjs"
done
uv run --locked python "$EPISODE/manifest.py" --reference --assets-dir "$ASSETS"
jq '.variant = "demonstrator"' "$ASSETS/episode-referenz.json" > "$ASSETS/episode-demonstrator.json"
uv run --locked owli validate "$ASSETS/episode-demonstrator.json"
uv run --locked owli prepare "$ASSETS/episode-demonstrator.json"
cd video
/usr/bin/time -v -o "../$OUTPUT/render-ressourcen.txt" npx --no-install remotion render src/index.ts OwliPodcast "../$OUTPUT/Industrierobotik-Demonstrator-75s.mp4" --props=../data/manifests/industrierobotik-grundlagen-de.demonstrator.json --codec=h264 --concurrency=3 --gl=swangle --browser-executable="$REMOTION_BROWSER_EXECUTABLE"
```

## Referenz zum ersten Freigabepunkt

Der lokale Ordner `data/renders/industrierobotik-grundlagen/fachreview-1/` enthält den Kontaktbogen, sechs Full-HD-Stills und `greifclip.mp4`. Zu sehen sind Totale und Nahansicht der Greifbewegung, der Winkel und die Intervallgeschwindigkeit eines isoliert animierten Gelenks, eine zweite validierte Handgelenkstellung, die DH-Schritte und der Bahnvergleich.

Die vorbereitete Referenzachse umfasst 75 s. Sie kombiniert Greifen (20 s), sechs Achsen (15 s), 6R-IK (12 s), DH (13 s) und Bahnvergleich (15 s). Der gerenderte Bewegungstest umfasst die ersten 16 s bei 1280 × 720, 30 fps und einer H.264-Bildspur, ohne Audio. Auf Ubuntu 24.04 und dem Ryzen 5 5600G mit Chromium/`swangle` brauchten 480 Frames bei drei parallelen Renderseiten 51,6 s. FFprobe meldet 3.479.912 Byte. `/usr/bin/time -v` meldet 1.029.204 KiB maximale Resident-Set-Größe, keine Summe über alle Browserprozesse.

Im Repository-Stamm mit gesperrten Abhängigkeiten ausführen. Bei einer neuen Iteration einen eigenen Asset- und Renderordner wählen:

```bash
export REMOTION_BROWSER_EXECUTABLE="$(command -v chromium)"
EPISODE=episodes/industrierobotik-grundlagen/de
REFERENCE_ASSETS=data/scene-assets/industrierobotik-referenz-1
OUTPUT=data/renders/industrierobotik-grundlagen/fachreview-1
mkdir -p "$OUTPUT"
uv run --locked python "$EPISODE/plan.py" --timings "$EPISODE/timings.referenz.json" --output-dir "$REFERENCE_ASSETS"
ROBOTIK_OUT="$REFERENCE_ASSETS" node "$EPISODE/modelle.mjs"
uv run --locked python "$EPISODE/manifest.py" --reference --assets-dir "$REFERENCE_ASSETS"
uv run --locked owli prepare "$REFERENCE_ASSETS/episode-referenz.json"
cd video
npx --no-install remotion still src/index.ts OwliPodcast "../$OUTPUT/transfer.png" --frame=240 --props=../data/manifests/industrierobotik-grundlagen-de.referenz.json --gl=swangle --browser-executable="$REMOTION_BROWSER_EXECUTABLE"
npx --no-install remotion render src/index.ts OwliPodcast "../$OUTPUT/greifclip.mp4" --frames=0-479 --scale=0.6666666666666666 --concurrency=3 --codec=h264 --props=../data/manifests/industrierobotik-grundlagen-de.referenz.json --gl=swangle --browser-executable="$REMOTION_BROWSER_EXECUTABLE"
```

Weitere Still-Frames des ersten Zwischenstands sind 140 für das Anheben, 755 für A3, 1310 für die Handgelenkalternative, 1725 für DH und 1980 für den Bahnvergleich. Dessen Ausgaben bleiben für die Nachvollziehbarkeit erhalten. Die Vorschau mit echter Narration verwendet später die isolierte Review-Variante.

## Technische Basis

Das Modell liegt versioniert in `assets/models/abb-irb2400/`. Auf dem Zielsystem im Repository-Stamm:

```bash
uv sync --locked --group dev
npm --prefix video ci
uv run --locked pytest tests/test_robotics.py -q
uv run --locked python episodes/industrierobotik-grundlagen/de/plan.py
# Alle 19 GLB-Szenen (letzte Szene ist Remotion-Titelkarte):
node episodes/industrierobotik-grundlagen/de/modelle.mjs
uv run --locked python episodes/industrierobotik-grundlagen/de/manifest.py --poc
uv run --locked owli prepare data/scene-assets/industrierobotik-grundlagen/episode-poc.json
mkdir -p data/renders/industrierobotik-grundlagen
cd video
npx --no-install remotion render src/index.ts OwliPodcast ../data/renders/industrierobotik-grundlagen/poc-smoke.mp4 --props=../data/manifests/industrierobotik-grundlagen-de.poc.json --frames=0-59 --concurrency=2 --gl=swangle
```

Danach zunächst 75-s-PoC mit gleichem Kommando ohne `--frames` rendern (anderer Dateiname); auf Zielrechner visuell prüfen und Leistung protokollieren. Für einzelne GLB-Iterationen: `ROBOTIK_SCENE=axes node episodes/industrierobotik-grundlagen/de/modelle.mjs` im Repo-Stamm. `REMOTION_BROWSER_EXECUTABLE` kann für den GLB-Generator den lokalen Chromium-Pfad setzen. Keine vollständige Folge ohne Vorschau- und fachliche Freigabe rendern.

## Vollständige stumme Animatic

Im Repo-Stamm:

```bash
uv run --locked python episodes/industrierobotik-grundlagen/de/manifest.py
uv run --locked owli prepare data/scene-assets/industrierobotik-grundlagen/episode-animatic.json
```

Props: `data/manifests/industrierobotik-grundlagen-de.animatic.json`. In Remotion Studio laden bzw. einzelne Framebereiche rendern. `episode.json` ist ein versionierter Entwurf; der Generator ergänzt die dynamischen Annotationen. Die Animatic enthält 20 Szenen, 19:30 min, absichtlich keinen Ton oder erfundene Untertitel. Keine Veröffentlichung.

## Sprechertext, Timing und finaler Review

1. `MASTERPLAN.md`, `storyboard.md`, `sprechertext.md`, `fachpruefung.md` freigeben und die offenen Animationsdetails ausarbeiten. Sprecher auswählen und einsprechen. Audio unverändert unter `data/audio/` speichern, SHA-256 und Dauer dokumentieren. WhisperX gemäß docs/WORKFLOW.md verwenden, korrigieren, alignieren, captions erzeugen.
2. `timings.example.json` lokal kopieren, pro Szene tatsächliche Dauer in ganzzahligen ms aus der überprüften Aufnahme einsetzen. Summe max. 1 200 000 ms, inklusive Intro/Outro, und auf ±33 ms gleich der Audiodauer. Die nominelle Mindestdauer von 3 s ist keine physikalische Freigabe: Der Plan prüft die tatsächlichen float32-Keyframe-Zeiten für jede Gelenkbewegung, einschließlich aller drei Roboter in der Vergleichsszene. Zu kurze Szenen werden mit Szene, Gelenk und Geschwindigkeit abgewiesen; Timings verlängern. Alte GLBs und Pläne neu erzeugen. Keine automatische lineare Streckung des Tons.
3. Mit den überprüften Timings Szenen neu generieren, GLBs neu exportieren und Reviewmanifest erzeugen:
```bash
REVIEW_ASSETS=data/scene-assets/industrierobotik-grundlagen-review
uv run --locked python episodes/industrierobotik-grundlagen/de/plan.py --timings data/robotik-timings.json --output-dir "$REVIEW_ASSETS"
ROBOTIK_OUT="$REVIEW_ASSETS" node episodes/industrierobotik-grundlagen/de/modelle.mjs
uv run --locked python episodes/industrierobotik-grundlagen/de/manifest.py --assets-dir "$REVIEW_ASSETS" --audio data/audio/industrierobotik-grundlagen-de.wav --captions data/alignment/industrierobotik-grundlagen-de/corrected.words.captions.json
uv run --locked owli prepare "$REVIEW_ASSETS/episode-review.json"
```
4. Review-Props: `data/manifests/industrierobotik-grundlagen-de.review.json`, Medien: `video/public/generated/industrierobotik-grundlagen-de.review/`, SRT: `data/captions/industrierobotik-grundlagen-de.review.srt`. Den Review-Render als `industrierobotik-review.mp4` ausgeben. Die unqualifizierten finalen Ausgaben bleiben unangetastet. Kurze Vorschau mit echtem Ton, Bildwechsel und SRT kontrollieren. **Erst nach ausdrücklicher Freigabe** Reviewmanifest in den Episodenordner übernehmen, `variant: "review"` bewusst entfernen, die referenzierten GLB-/Audioquellen in einen unveränderlichen freigegebenen lokalen Assetstand kopieren (Asset-Pfade im Manifest aktualisieren; keine Review-Dateien referenzieren), Hashes prüfen, finale Render-Props erneut vorbereiten und expliziten Ausgabeort wählen:
```bash
cd video
npx --no-install remotion render src/index.ts OwliPodcast ../data/renders/industrierobotik-grundlagen/industrierobotik-de.mp4 --props=../data/manifests/industrierobotik-grundlagen-de.json --codec=h264 --concurrency=2 --gl=swangle
```
5. ffprobe, SHA-256, Sichtung aller Szenen, SRT (nicht eingebrannt), Transkript, Kapitelmarken, Reproduktionskommandos dokumentieren. Keine YouTube-Veröffentlichung ohne separate Freigabe.

## Bekannte Grenzen

Der numerische Plan modelliert Kinematik. Die geometrische Stichprobenprüfung verwendet die STL-Hüllen und die tatsächlich gerenderten Quader der Greifzelle. Dauer und Auswahl der Paare stehen in der [Fachprüfung](fachpruefung.md). Die Referenzen zeigen den schematischen Greifer, beide Stationen und die gekoppelte Bewegung des Werkstücks zwischen Greifen und Lösen. Vollständige Gelenkplots, Projektionslabels und der Abgleich mit der aufgenommenen Stimme folgen den Freigaben.

## Publishing-Entwurf und CI

`publishing.draft.json` ist absichtlich noch kein veröffentlichungsfähiges Medienpaket. Nach Freigabe und finalem Export in `publishing.json` übernehmen, Manifest-Variante abgleichen, tatsächliche MP4/SRT-Hashes und freigegebenes Thumbnail ergänzen; KI-Audioangabe anhand der tatsächlichen Aufnahme prüfen. Keine Platzhalter-Hashes verwenden.

Der isolierte 3D-Smoke-Test `uv run --locked python scripts/robotics_smoke.py` generiert einen numerischen Plan, eine tatsächliche ABB-GLB-Szene und einen kurzen Remotion-Export in einem temporären Unterverzeichnis von data/. Er ist keine Sichtfreigabe. Die CI prüft die numerische Mathematik mit pytest unabhängig davon.

Für Rechner ohne geeignete GPU wird der Software-Renderer `swangle` verwendet (https://www.remotion.dev/docs/gl-options). Bei WebGL-Initialisierungsfehlern zuerst den 3D-Smoke-Test ausführen und Chromium/Renderer-Konfiguration prüfen.

## Review-Korrekturen

Die Lehrszenen verwenden eine eigene `teaching`-Darstellung mit getrenntem Text- und 3D-Bereich. In der Bahnvergleichsszene zeigen maßstabsgleiche XY-Draufsichten die tatsächlich berechneten TCP-Bahnen, mit 100-mm-Maßstab und maximalem räumlichem Abstand zum LIN-Segment. Start und Ziel liegen 0,60 m auseinander. Sichtfreigabe anhand neuer Renderstichproben weiterhin erforderlich.
