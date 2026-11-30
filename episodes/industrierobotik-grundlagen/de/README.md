# Lehrvideo Industrierobotik – Produktionsanleitung

Der [Sprechertext](sprechertext.md), das [Storyboard](storyboard.md), das redaktionelle Timing und das Bildkonzept sind fachlich freigegeben. Der [Masterplan](MASTERPLAN.md) beschreibt die Lernziele. Die [Fachprüfung](fachpruefung.md) protokolliert die Freigabe und die noch ausstehenden Abnahmen.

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
