# Abschließende visuelle Prüfung · Industrierobotik

Der Auftrag für die vier Restkorrekturen verwendet `6ecd87c` als Ausgangspunkt. Die Freigabe umfasst die korrigierten Referenzen und den vollständigen Full-HD-Prüfrender. Der Sprechertext, die Google-Charon-Aufnahme, die WhisperX-Wortzeiten, die SRT und die redaktionelle 19:30-Zeitachse wurden übernommen. Die visuelle Abnahme der fertigen Folge steht als eigener Prüfschritt an.

## Restkorrekturen

| Finding | Umsetzung und Commit | Nachweis und Grenze |
| --- | --- | --- |
| FQ-01 · DH | `modelle-web.mjs`, `framing.mjs` und `manifest.py` in `78209c8`, `ffc1e3d` und `1c48321`. Vier passend ausgerichtete Perspektiven mit separat berechneter Projektion. Kräftige, farbige Achsen am transformierten Frame, gestrichelte Referenzachsen, räumliche Drehbögen, Pfeile und Maßwerte am Modell. | Die Bilder bei 13:33,5, 13:38,5, 13:43 und 13:50 zeigen alle vier Operationen. Die ursprünglichen Beispielparameter θ = 35°, d = 0,38 m, a = 0,65 m und α = 65° bleiben erhalten. Die Perspektivwechsel verändern die projizierte Bildgröße unterschiedlich je Achse. Die geometrische Prüfung gilt für abgetastete Punkte in den verwendeten Viewports. |
| FQ-02 · Singularität | `modelle-web.mjs` und `model.tsx` in `78209c8`. Durchgehendes Overlay und obligatorisches Label „A4 / A6“ mit Priorität im jeweiligen Panel. Der Export vergleicht Richtungen und Lage der gemeinsamen Geraden in der gelösten Konfiguration. Die Einblendung beginnt als diskreter Animationsschritt nach Erreichen von q₅ = 0. | `03-singularitaet.mp4` überquert den Wechsel bei 12:23,441. Das gemeinsame Label ist auch im Handgelenkpanel sichtbar. Der Rangverlust wird weiterhin anhand gleicher Spalten des Jacobi-Modells erklärt. Das Overlay zeigt die Achsgerade durch verdeckende Geometrie hindurch. |
| FQ-03 · Faktor und Modell | `transform-product.tsx`, `video.tsx`, `manifest.py`, `modelle-web.mjs` und Schemaprüfung in `78209c8` und `ffc1e3d`. Ein gemeinsamer Akzent markiert den aktuellen Faktor, das zugehörige Gelenk beziehungsweise den TCP oder die aktive DH-Operation. Der DH-Akzent endet beim gesprochenen Rückblick. | `01-6r-faktoren.mp4`, `02-6r-werkzeug.mp4`, `04-dh-theta-d.mp4` und `05-dh-a-alpha.mp4`. Gemeinsame Szenenuhr für Einblendung und Geometrie. Das 6R-Produkt beschreibt die URDF-Kette. Die DH/URDF-Szene und der FK-Test erhalten den unabhängigen numerischen Abgleich. |
| FQ-04 · Eingabestand | `render_provenance.py`, `render_review.py`, `review_reference.py`, `full_review.py` und `test_render_provenance.py` in `0569be4` und `ffc1e3d`. Arbeitskopie, Git-Commit, Manifest, GLBs, Modelle, Renderquellen, Tool-Versionen, Charon-Master, SRT, Parameter und Renderoutput werden verglichen. Dateien werden ohne Ersetzung publiziert. | Regressionstests decken geänderten Arbeitskopie-Inhalt bei gleichem Commit, abweichende Frames, beschädigte Ausgaben, fehlende Provenienz und Wechsel der Eingaben während eines Renders ab. Ein anderer Eingabestand benötigt ein neues Review-Verzeichnis. Die Eingabefingerabdrücke sind reproduzierbar. Das Verfahren verspricht keine identischen Videobytes auf anderer Hardware oder mit anderer Systemsoftware. |

## Prüfung vor dem Vollrender

- Fünf Full-HD-Referenzclips mit 1.410 Bildern, ohne Fehler dekodiert. In den fünf Tonstichproben wurde auf dem 8-kHz-Raster kein Versatz zur Charon-Aufnahme gemessen. Der Lehrbereich blieb in zwölf Proben mit zugeschalteter SRT in 1080p und 720p unverändert.
- Der Vorher/Nachher-Bogen und die Bewegungsstichproben zeigen alle vier DH-Schritte, das gemeinsame Handgelenk und aktive 6R-Faktoren. Die beiden Rotationen profitieren besonders von der neuen Perspektive. Bei Rz wächst die vertikale Ausdehnung der farbigen Triadenelemente von rund 221 auf 398 Pixel. Bei Rx wächst sie von 330 auf 558 Pixel. Bei den Translationen liegen die Maßwerte neben den freigestellten Verschiebungspfeilen.
- Ausgelesene GLB-Keyframes der vier DH-Faktoren stimmen mit den Einblendezeiten auf weniger als 0,005 ms überein. Die abschließende DH-Translation weicht in den drei Komponenten höchstens 1,5 · 10⁻⁸ m von der analytischen Komposition ab. Die größte Abweichung einer Quaternion-Komponente beträgt 2,4 · 10⁻⁸. Das gemeinsame Handgelenk-Overlay beginnt bei seinem geprüften Nullwinkel von q₅.
- Szenenplan, alle 19 GLBs und die deutsche SRT sind bytegleich reproduzierbar. Manifestvalidierung, 46 pytest-Tests, Ruff, TypeScript, beide Render-Smoke-Tests und die CI des Renderstands sind grün.

## Prüfung der fertigen Full-HD-Datei

Lokales Ausgabeziel ist `data/renders/industrierobotik-grundlagen/review-final/`. Dort liegen `Industrierobotik-Final-Review-DE.mp4`, die gleichnamige separate SRT, `Pruefprotokoll.json`, `ffprobe.json` und `SHA256SUMS`. Die begleitenden `*.provenance.json` verzeichnen den exakten Renderstand und die geprüften Eingaben.

| Prüfung | Ergebnis |
| --- | --- |
| Bild und Ton | 1.170,000 s und 35.100 Bilder. Eine H.264-Spur mit 1920 × 1080 bei 30 fps und eine AAC-Spur mit 24 kHz mono. Beide beginnen bei 0 s. Die Untertitel liegen separat vor. Die Reservierung am unteren Bildrand ist in der fertigen Datei sichtbar. |
| Vollständige Dekodierung | FFmpeg dekodierte Bild und Ton vollständig und fehlerfrei. Dateigröße 203.136.016 Byte. |
| Synchronität des Tons | In je einer Vergleichsstichprobe aus allen 20 Szenen betrug der gemessene Versatz zur Charon-Aufnahme 0 Samples auf dem 8-kHz-Raster. Kleinster Korrelationskoeffizient 0,999918. Die AAC-Spur entstand beim Zusammenfügen in einem Durchgang aus dem bisherigen Charon-Master. |
| Sichtprüfung | 20 Szenenmitten, beide Seiten aller 19 Schnitte, 98 Bilder im 12-Sekunden-Raster und 23 zusätzliche Fachdetails aus der fertigen MP4 geprüft. Die vier DH-Schritte, das gemeinsame Handgelenk und der Werkzeugfaktor waren in den Detailstichproben sichtbar. Die Achsgerade erscheint im geprüften Bild nach dem Wechsel zur koaxialen Stellung. |
| Untertitel | SRT bytegleich mit der vorherigen vollständigen Prüffassung. In 40 Pixelvergleichen der fertigen MP4 mit zugeschalteter SRT in 1080p und 720p blieb der Lehrbereich unverändert. `SRT-DH-1080p.png` und die weiteren SRT-Spielerproben zeigen Schrift und Layout im Zusammenhang. Player können bei abweichenden Einstellungen andere Schriftgrößen und Positionen verwenden. |
| Renderaufwand | Zehn Abschnitte mit je sechs parallelen Remotion-Seiten, Chromium und `swangle` auf einem Ryzen 5 5600G unter Ubuntu 24.04. Gemessene Summe der Renderabschnitte 63:08,01 min. Höchster RSS-Wert eines gemessenen Renderaufrufs 954.252 KiB. Der RSS-Wert ist keine Summe über alle Browserprozesse. |
| SHA-256 · MP4 | `5c0123657e2f427c02bfae568ebd4fa402aaac72d016844ef907f4f63869221e` |
| SHA-256 · SRT | `99f406052eda780c9d1cfb6d63bc77ce9c12af82af47d8706c64228ac224803a` |

Der beschriftete Kontaktbogen aller 20 Szenen, die vier Rasterbögen, die zwei Schnittbögen und `Fachdetails.jpg` liegen neben der MP4. `referenzen/Vorher-Nachher.jpg` zeigt die Restkorrekturen mit passenden Zeitmarken. Empfohlen ist die fachliche und visuelle Abnahme der fertigen Prüffassung. Ein vollständiger menschlicher Hör- und Sichtdurchlauf bleibt Teil dieser Abnahme.

## Reproduktion

Der verwendete Renderstand ist `1c48321`. Für einen neuen Render wird ein leeres Ausgabeziel verwendet. Die vorhandenen Referenzen aus `review-vq2` sind die Bildquelle für die Vorher-Hälfte des Vergleichsbogens. Der ursprüngliche Audio- und Untertitelstand liegt in `data/audio/industrierobotik-charon-1/abmischung-2/` und `data/renders/industrierobotik-grundlagen/review-charon-2/`.

```bash
export REMOTION_BROWSER_EXECUTABLE="$(command -v chromium)"
EP=episodes/industrierobotik-grundlagen/de
MIX=data/audio/industrierobotik-charon-1/abmischung-2
ASSETS=data/scene-assets/industrierobotik-review-final
OUT=data/renders/industrierobotik-grundlagen/review-final-reproduktion
uv run --locked python "$EP/plan.py" --production --final-visual --timings "$MIX/timings.json" --cues "$MIX/cues.json" --visual-review "$MIX/corrected.words.json" --output-dir "$ASSETS"
ROBOTIK_OUT="$ASSETS" node "$EP/modelle.mjs"
uv run --locked python "$EP/manifest.py" --variant review-final --assets-dir "$ASSETS" --audio "$MIX/Industrierobotik-Charon-DE-Review.wav" --captions "$MIX/review-captions.json"
uv run --locked owli validate "$ASSETS/episode-review-final.json"
uv run --locked owli prepare "$ASSETS/episode-review-final.json"
for stage in stills clips verify; do
  uv run --locked python "$EP/review_reference.py" "$stage" --variant review-final --out "$OUT/referenzen"
done
uv run --locked python "$EP/full_review.py" render --out "$OUT" --concurrency 6
uv run --locked python "$EP/full_review.py" verify --out "$OUT"
```

Der zusätzliche Kontaktbogen mit Zeitmarken in eigenen Kopfstreifen lässt sich aus derselben MP4 erzeugen.

```bash
SELECT=$(jq -r '.scenes[]|((.startMs+.endMs)*30/2000|floor)|"eq(n,\(.))"' data/manifests/industrierobotik-grundlagen-de.review-final.json | paste -sd +)
ffmpeg -v error -n -threads 4 -i "$OUT/Industrierobotik-Final-Review-DE.mp4" -filter_threads 1 -vf "select='$SELECT',scale=320:180,pad=320:204:0:24:color=0x102331,drawtext=text='%{pts\:hms}':x=8:y=4:fontsize=16:fontcolor=white,tile=5x4:padding=4:margin=4:color=0x07121b" -frames:v 1 -q:v 2 -update 1 "$OUT/Kontaktbogen-20-Szenen-beschriftet.jpg"
```
