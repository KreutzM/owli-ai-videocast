# Denavit-Hartenberg verstehen · Produktion

Epic #44, Arbeitspakete #45–#52. Der Hauptfilm ist für 19:00 geplant. Der [Fachentwurf](MASTERPLAN.md) liegt zur Freigabe A vor. [Prüfprotokoll und Medienpfade](phase-a-review.md) dokumentieren Baseline und Bewegungsstudie.

## Lokal: rechnerische Animatic und Referenz

Vom Repository-Stamm (gesperrte Umgebungen gemäß AGENTS.md):

```bash
EP=episodes/industrierobotik-denavit-hartenberg/de
ASSETS=data/scene-assets/industrierobotik-denavit-hartenberg
uv run --locked python "$EP/plan.py"
uv run --locked python "$EP/plan.py" --reference
uv run --locked owli validate "$ASSETS/episode-animatic.json"
uv run --locked owli prepare "$ASSETS/episode-referenz.json"
mkdir -p data/renders/industrierobotik-denavit-hartenberg/referenz-1
(cd video && node_modules/.bin/remotion render src/index.ts OwliPodcast ../data/renders/industrierobotik-denavit-hartenberg/referenz-1/Still-Animatic.mp4 --props=../data/manifests/industrierobotik-denavit-hartenberg-de.referenz.json --frames=0-59 --codec=h264 --concurrency=2)
```

Der kurze Test rendert zwei Sekunden. Für die gesamte stumme 75-s-Referenz anschließend einen neuen Ausgabepfad und keine --frames-Option verwenden. Für die vollständige stumme Animatic zunächst episode-animatic.json vorbereiten und deren eigene Props verwenden. Die 18 Szenen enthalten diskrete, numerisch berechnete Lehrzustände; sie sind keine fertige Animation. Keine bereits freigegebenen Medien überschreiben. Vor der Vollproduktion müssen die Boards zu kontinuierlichen, wortverankerten Motion Graphics ausgebaut und die CAD-/DH-Achsenansichten, geometrischen Sonderfallprüfungen, Text-/Tonfreigaben sowie Render-Provenienz vervollständigt werden.

## Weiterarbeit

MASTERPLAN.md, storyboard.md und sprechertext.md freigeben. Dann hochwertige 75-s-Referenz mit tatsächlich gerenderten 3D- und Matrixsequenzen; nicht mit der diskreten Animatic verwechseln. Bestehende Robotik- und GLB-Exportinfrastruktur modular wiederverwenden, mit eigenen Ausgabepfaden und Keyframe-/Framing-Prüfungen. Nach visueller Freigabe: gesamte Szenenproduktion, Narration/WhisperX und separate SRT, isolierte Review-Variante, vollständige QA, freigegebenes Branding und vorhandener Publishing-Builder. Veröffentlichung separat autorisieren.

## CAD-/Matrix-Prototyp (DH53-03)

```bash
CAD=data/scene-assets/industrierobotik-dh-cad-review
uv run --locked python "$EP/plan.py" --cad-reference --output-dir "$CAD"
ROBOTIK_OUT="$CAD" node episodes/industrierobotik-grundlagen/de/modelle.mjs
uv run --locked owli prepare "$CAD/episode-cad-referenz.json"
(cd video && node_modules/.bin/remotion render src/index.ts OwliPodcast ../data/renders/dh-cad-reference.mp4 --props=../data/manifests/industrierobotik-denavit-hartenberg-de.cad-referenz.json --codec=h264 --concurrency=2)
```

15 s, davon 8 s gemeinsame lineare A1-Bewegung (0→90°); die TCP-Matrix wird aus der analytischen Rotation der Nullpose berechnet, nicht elementweise interpoliert. Das echte CAD-Modell wird über den vorhandenen GLB-Exporter und eine separat berechnete Panel-Kamera gerendert. Drei vollständige TCP-Matrizen werden beim Export gegen den Three.js-Modellbaum geprüft. Keine Freigabe der restlichen CAD-Szenen; für diese allgemeine wortverankerte Gelenkspuren, stabile geometrische IDs, Nahansichten und vollständige DH-Achsenkonstruktion ergänzen.

## 2R-Bewegungsstudie mit Provenienz

Vom Repository-Stamm. `REMOTION_BROWSER_EXECUTABLE` auf den Pfad der lokalen Chrome- oder Chromium-Installation setzen.

```bash
EP=episodes/industrierobotik-denavit-hartenberg/de
ASSETS=data/scene-assets/industrierobotik-dh-studie
OUT=data/renders/industrierobotik-denavit-hartenberg/matrixstudie-repro
uv run --locked python "$EP/plan.py" --product-study --output-dir "$ASSETS"
uv run --locked owli validate "$ASSETS/episode-produkt-studie.json"
uv run --locked python "$EP/render_reference.py" "$ASSETS/episode-produkt-studie.json" "$OUT/2R-Produkt-Bewegungsstudie.mp4"
```

Die Studie rendert den numerischen Zeile-mal-Spalte-Schritt auf einer eigenen 20-s-Zeitachse. Der Bestandsschutz vergleicht Eingaben, Git-Stand, Renderparameter und Ausgabe-Hash. Bei einer Abweichung ein neues Ausgabeziel wählen. [Regie des vollständigen Demonstrators](demonstrator.md)

## 75-Sekunden-Demonstrator

```bash
EP=episodes/industrierobotik-denavit-hartenberg/de
ASSETS=data/scene-assets/industrierobotik-dh-demonstrator-v2
OUT=data/renders/industrierobotik-denavit-hartenberg/demonstrator-2
uv run --locked python "$EP/plan.py" --demonstrator --output-dir "$ASSETS"
ROBOTIK_OUT="$ASSETS" node episodes/industrierobotik-grundlagen/de/modelle.mjs
uv run --locked owli validate "$ASSETS/episode-demonstrator.json"
node --experimental-strip-types video/scripts/check-board-motion.mjs "$ASSETS/episode-demonstrator.json"
uv run --locked python "$EP/render_reference.py" "$ASSETS/episode-demonstrator.json" \
  "$OUT/Denavit-Hartenberg-Demonstrator-DE.mp4" --gl angle-egl
```

Der Rechenabgleich verwendet Node.js 22 mit TypeScript-Strip-Types. Der Chrome-Pfad steht in `REMOTION_BROWSER_EXECUTABLE`. Für Hosts ohne Hardware-OpenGL ein neues Ausgabeziel und `--gl swangle` verwenden. Der Renderer protokolliert die verwendete Einstellung und die Prüfsummen. [Regie und aktueller Freigabestand](demonstrator.md)

## 19-Minuten-Animatic und Prüfvideo

Das freigegebene Skript und die 18 ursprünglichen Szenengrenzen steuern die Produktion. Für die stumme Animatic rendern Python und Remotion dieselben animierten Panels bei 720p und 6 fps. Die isolierte Charon-Prüffassung verwendet 720p und 15 fps.

```bash
EP=episodes/industrierobotik-denavit-hartenberg/de
C=data/scene-assets/industrierobotik-dh-animatic-4
V=data/renders/industrierobotik-denavit-hartenberg/visuelle-animatic
uv run --locked python "$EP/production.py" --assets "$C"
ROBOTIK_OUT="$C" node episodes/industrierobotik-grundlagen/de/modelle.mjs
uv run --locked python "$EP/render_reference.py" "$C/episode-visuelle-animatic.json" \
  "$V/Denavit-Hartenberg-Visual-Animatic-DE.mp4" --preview --gl angle-egl
```

Der Reproduktionsweg der vertonten Vorschau verwendet die gespeicherten WAV-Eingaben mit ihren PES-Batchmanifesten. `narration.py` bereitet die 48 Passagen aus dem freigegebenen Skript vor. Für die ursprüngliche Generierung das freigegebene Modell und die Stimme im bestehenden PES-Runner verwenden. Ein Reproduktionslauf aus den gespeicherten Eingaben braucht keinen weiteren API-Aufruf. Änderungen am Renderstand oder an gerenderten Dateien benötigen ein frisches Ausgabeziel.

```bash
EP=episodes/industrierobotik-denavit-hartenberg/de
AUDIO=data/audio/industrierobotik-dh
DRAW="$AUDIO/charon-mix-2"
TAKE="$AUDIO/charon-mix-3"
FINAL="$AUDIO/charon-mix-4"
SAMPLES=data/scene-assets/industrierobotik-dh-review-1-v2
OUT=data/renders/industrierobotik-denavit-hartenberg/review-1
WHISPER_PY=../owli-ai-videocast/.venv-whisperx/bin/python
export TORCH_HOME="$(realpath ../owli-ai-videocast/data/models/torch)"

uv run --locked python "$EP/narration.py" "$AUDIO/charon-1" --assemble "$DRAW"
uv run --locked owli align "$DRAW/Denavit-Hartenberg-Charon-DE.wav" "$DRAW/corrected.json" --language de --python "$WHISPER_PY"
uv run --locked python "$EP/narration.py" "$DRAW" --review
uv run --locked python "$EP/production.py" --assets "$SAMPLES" \
  --audio "$DRAW/Denavit-Hartenberg-Charon-DE.wav" --captions "$DRAW/captions.json" --anchors "$DRAW/anchors.json"
ROBOTIK_OUT="$SAMPLES" node episodes/industrierobotik-grundlagen/de/modelle.mjs
uv run --locked python "$EP/render_reference.py" "$SAMPLES/episode-review-1.json" \
  "$OUT/Denavit-Hartenberg-Review-DE.mp4" --preview --gl angle-egl

uv run --locked python "$EP/pruefung/narration_patch.py" "$DRAW" "$AUDIO/charon-1/batch-korrektur" "$TAKE"
uv run --locked owli align "$TAKE/Denavit-Hartenberg-Charon-DE.wav" "$TAKE/corrected.json" --language de --python "$WHISPER_PY"
uv run --locked python "$EP/narration.py" "$TAKE" --review
uv run --locked python "$EP/pruefung/place_retake.py" "$TAKE" "$DRAW/anchors.json" "$FINAL"
uv run --locked python "$EP/narration.py" "$FINAL" --review
uv run --locked python "$EP/pruefung/reading_captions.py" "$EP/episode.json" "$FINAL/corrected.words.json" \
  "$OUT/Denavit-Hartenberg-Review-Freigabe-DE.srt"
mkdir -p "$OUT/Bilddiagnose"
(cd video && node_modules/.bin/remotion still src/index.ts OwliPodcastPreview \
  "../$OUT/Bilddiagnose/8964-neu.png" \
  --props=../data/manifests/industrierobotik-denavit-hartenberg-de.review-1.json \
  --frame=8964 --image-format=png --scale=0.6666666666666666 --gl=swangle \
  --browser-executable="$REMOTION_BROWSER_EXECUTABLE")
uv run --locked python "$EP/pruefung/mux_review.py" "$OUT/Denavit-Hartenberg-Review-DE.mp4" \
  "$FINAL/Denavit-Hartenberg-Charon-DE.wav" "$OUT/Denavit-Hartenberg-Review-Freigabe-DE.srt" \
  "$OUT/Denavit-Hartenberg-Review-Freigabe-DE.mp4" --frame 8964 --replacement "$OUT/Bilddiagnose/8964-neu.png"
"$WHISPER_PY" "$EP/pruefung/review_qa.py" "$OUT/Denavit-Hartenberg-Review-Freigabe-DE.mp4" \
  "$SAMPLES/episode-review-1.json" "$FINAL/Denavit-Hartenberg-Charon-DE.wav" \
  "$OUT/Denavit-Hartenberg-Review-Freigabe-DE.json"
uv run --locked python "$EP/pruefung/verify_cad.py" "$SAMPLES"
node video/scripts/dh-review-stills.mjs "$OUT/Details-1080p" \
  data/manifests/industrierobotik-denavit-hartenberg-de.review-1.json
```

Der gesicherte ursprüngliche Render enthielt einen fehlerhaften Chromium-Screenshot bei Frame 8964. Die gezeigten Befehle reproduzieren das geprüfte Ersatzbild und setzen es vor dem H.264-Encoding auf denselben Zeitpunkt. Bei einem neuen fehlerfreien Bildrender können Still-Befehl, `--frame` und `--replacement` entfallen. Der Mux übernimmt dann den vorhandenen H.264-Stream bitgenau. Es gibt keine Neuverschiebung der SRT oder des Charon-WAVs. Für die A4-Lehrmaterialien rendert der über `REMOTION_BROWSER_EXECUTABLE` gewählte Browser die drei getaggten PDFs lokal.

```bash
uv run --locked python "$EP/pruefung/lehrmaterial_pdf.py" "$EP" \
  data/renders/industrierobotik-denavit-hartenberg/lehrmaterial \
  --browser "$REMOTION_BROWSER_EXECUTABLE"
uv run --locked python "$EP/python-beispiel.py"
```

## Full-HD-Hauptfilm zur Freigabe D

Der reproduzierbare Render verwendet den vorhandenen Master `charon-mix-4`, die korrigierte WhisperX-Wortzeitachse und dieselbe Bildregie wie die abgenommene 720p-Vorschau. Die aus deren SRT übernommenen 201 Segmente werden separat ausgeliefert. Für Wiederholungen mit einem anderen Git-Stand frische Ausgabe- und Asset-Verzeichnisse wählen.

```bash
EP=episodes/industrierobotik-denavit-hartenberg/de
ROOT_RENDERS=data/renders/industrierobotik-denavit-hartenberg
BASE="$ROOT_RENDERS/review-1/Denavit-Hartenberg-Review-Freigabe-DE"
OUT="$ROOT_RENDERS/review-final"
ASSETS=data/scene-assets/industrierobotik-dh-review-final-v2
AUDIO=data/audio/industrierobotik-dh
MASTER="$AUDIO/charon-mix-4"
WHISPER_PY=../owli-ai-videocast/.venv-whisperx/bin/python
PICTURE="$OUT/Denavit-Hartenberg-Full-HD-Bildrender"
TARGET="$OUT/Denavit-Hartenberg-Final-Review-DE"
export REMOTION_BROWSER_EXECUTABLE=/usr/local/bin/chromium

uv run --locked python "$EP/production.py" --assets "$ASSETS" --variant review-final \
  --audio "$MASTER/Denavit-Hartenberg-Charon-DE.wav" --captions "$BASE.json" \
  --anchors "$AUDIO/charon-mix-2/anchors.json"
ROBOTIK_OUT="$ASSETS" node episodes/industrierobotik-grundlagen/de/modelle.mjs
MANIFEST="$ASSETS/episode-review-final.json"
uv run --locked owli validate "$MANIFEST"
node --experimental-strip-types video/scripts/check-dh-final-motion.mjs "$MANIFEST"
uv run --locked python "$EP/pruefung/verify_cad.py" "$ASSETS"

mkdir -p "$OUT"
cp --update=none "$BASE.srt" "$TARGET.srt"
cmp "$BASE.srt" "$TARGET.srt"
/usr/bin/time -v -o "$OUT/Renderressourcen.txt" uv run --locked python "$EP/render_reference.py" \
  "$MANIFEST" "$PICTURE.mp4" --gl angle-egl --evidence "$TARGET.srt" --evidence "$BASE.json" \
  --evidence "$AUDIO/charon-mix-2/anchors.json" --evidence "$MASTER/corrected.words.json"
uv run --locked python "$EP/pruefung/mux_review.py" "$PICTURE.mp4" \
  "$MASTER/Denavit-Hartenberg-Charon-DE.wav" "$TARGET.srt" "$TARGET.mp4"
OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 "$WHISPER_PY" "$EP/pruefung/review_qa.py" \
  "$TARGET.mp4" "$MANIFEST" "$MASTER/Denavit-Hartenberg-Charon-DE.wav" "$BASE.json" \
  --full-hd --subtitle "$TARGET.srt" > "$OUT/QA-Auswertung.txt"
```

Die Korrekturclips für DH-FQ-01 bis DH-FQ-03 wurden aus derselben Komposition separat gerendert. Ihre Intervalle in 30-fps-Frames lauten `12570–12659`, `13005–13094`, `20970–21059`, `21645–21734`, `21165–21254` und `21960–22049`. Ein Beispiel für die Neuprüfung des Vorher-Nachher-Bogens steht unten.

```bash
CLIPS="$OUT/Restkorrekturen"
for sample in Normalen-Konstruktion:12570-12659 Normalen-Loesung:13005-13094 \
  Winkel-q1:20970-21059 Winkel-q2:21645-21734 Ziel-q1:21165-21254 Ziel-q2:21960-22049
do
  uv run --locked python "$EP/render_reference.py" "$MANIFEST" "$CLIPS/${sample%:*}.mp4" \
    --gl angle-egl --frames "${sample#*:}"
done
uv run --locked python "$EP/pruefung/fq_evidence.py" "$BASE.mp4" "$CLIPS"
```

Die [visuelle Endprüfung](final-visual-review.md) dokumentiert, welche Bilder, Tonfenster, Quellen und Ausgabedateien dem Abnahmestand zugrunde liegen.

## Freigegebener Hauptfilm und Publishing

Freigabe D ist dokumentiert. Die bytegleiche Übernahme der abgenommenen MP4 und SRT liegt lokal in `data/renders/industrierobotik-denavit-hartenberg/master/`. [Master-Freigabe](final-visual-review.md#freigegebener-hauptfilm)

Die lokale Publishing-Fassung mit dem IncluLearn.ai-/THM-Branding der Grundlagenfolge, die Reproduktion aus dem freigegebenen Hauptfilm und die Medienprüfung sind im [Publishing-Protokoll](publishing.md) dokumentiert.
