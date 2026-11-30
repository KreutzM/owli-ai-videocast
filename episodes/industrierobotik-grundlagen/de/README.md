# Lehrvideo Industrierobotik – Produktionsstart

**Status: Roh-Animatic / Draft, nicht freigegeben.** Das Modell liegt versioniert in `assets/models/abb-irb2400/`; kein externer Download erforderlich. Auf dem Zielsystem im Repository-Stamm:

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

Der numerische Plan ist geometrisch, keine Kollisions-/Dynamiksimulation. DLS-IK ist lokal und scheitert explizit bei Nichtkonvergenz. Die GLB-Animationen sind eine erste Produktionsbasis, nicht visuell abgenommene Endfassung. Schematischer Greifer, zwei Stationen, ein zwischen Greifen und Lösen gekoppeltes Werkstück und ein simultaner PTP/LIN/CIRC-Vergleich sind implementiert. Kollisionsprüfung, Gelenkplots, dynamische Formeln/Achsenlabels, Kamerasichtbarkeit und exakte Sprecher-Synchronität sind vor dem finalen Export weiter auszuarbeiten. Keine bestehenden Episoden oder Lockfiles verändert. Keine bezahlten Dienste vorausgesetzt.

## Publishing-Entwurf und CI

`publishing.draft.json` ist absichtlich noch kein veröffentlichungsfähiges Medienpaket. Nach Freigabe und finalem Export in `publishing.json` übernehmen, Manifest-Variante abgleichen, tatsächliche MP4/SRT-Hashes und freigegebenes Thumbnail ergänzen; KI-Audioangabe anhand der tatsächlichen Aufnahme prüfen. Keine Platzhalter-Hashes verwenden.

Der isolierte 3D-Smoke-Test `uv run --locked python scripts/robotics_smoke.py` generiert einen numerischen Plan, eine tatsächliche ABB-GLB-Szene und einen kurzen Remotion-Export in einem temporären Unterverzeichnis von data/. Er ist keine Sichtfreigabe. Die CI prüft die numerische Mathematik mit pytest unabhängig davon.

Für Rechner ohne geeignete GPU wird der Software-Renderer `swangle` verwendet (https://www.remotion.dev/docs/gl-options). Bei WebGL-Initialisierungsfehlern zuerst den 3D-Smoke-Test ausführen und Chromium/Renderer-Konfiguration prüfen.

## Review-Korrekturen

Die Lehrszenen verwenden eine eigene `teaching`-Darstellung mit getrenntem Text- und 3D-Bereich. In der Bahnvergleichsszene zeigen maßstabsgleiche XY-Draufsichten die tatsächlich berechneten TCP-Bahnen, mit 100-mm-Maßstab und maximalem räumlichem Abstand zum LIN-Segment. Start und Ziel liegen 0,60 m auseinander. Sichtfreigabe anhand neuer Renderstichproben weiterhin erforderlich.
