# GPU-Rendering auf dem lokalen Ubuntu-Server

Für Three.js- und WebGL-Szenen kann Remotion die integrierte Radeon-GPU des Ryzen 5 5600G über Chromium und ANGLE-EGL nutzen. Die Auswahl erfolgt pro lokalem Aufruf. `swangle` ist der Software-Renderer für den bestehenden Robotik-Smoke-Test, Review-Aufrufe ohne Profil und den Rückfallpfad. Die CI braucht keinen Zugriff auf die Vega-GPU. Für den H.264-Master bleibt die bisherige libx264-Kodierung maßgeblich. GLB-Export, Robotikberechnungen und WhisperX bleiben auf der CPU. [Remotion-Backend-Dokumentation](https://www.remotion.dev/docs/gl-options)

## Zugriff prüfen

Der Ubuntu-Host nutzt den Kernel-Treiber `amdgpu` und Mesa. Der Renderknoten auf dem Produktionsserver ist `/dev/dri/renderD128` mit der Gruppe `render`. Der Benutzer `owli` wurde dieser Gruppe hinzugefügt. Auf einem neuen Host den Benutzer bei Bedarf mit `sudo usermod -aG render owli` hinzufügen. Eine neue Login-Sitzung übernimmt die Gruppenliste. In einer bestehenden Shell startet `newgrp render` eine Shell mit der zusätzlichen Gruppe.

```bash
id
test -r /dev/dri/renderD128 && test -w /dev/dri/renderD128
vulkaninfo --summary
```

`vulkaninfo` ist optional und sollte auf dem Referenzhost `AMD Radeon Graphics (RADV RENOIR)` aufführen. Der Vulkan-Bericht bestätigt den Gerätezugriff. Für die tatsächliche Wahl des Chromium-WebGL-Treibers zählt der Rendererstring mit AMD bzw. RadeonSI. Ein grüner GPU-Status allein kann auch bei SwiftShader erscheinen. Für den ersten Export ein kurzes Stück mit echter Roboterbewegung rendern und Modellkanten, Bodengitter, Achsenlabels und Nahansichten ansehen.

## Lokalen 3D-Render wählen

Die Beispiele setzen eine bereits mit `owli prepare` bereitgestellte Episode und das lokal installierte Chrome/Chromium voraus. Auf dem Referenzserver ist der Browser unter `/usr/local/bin/chromium` erreichbar. Der Prüfclip erhält ein eigenes Ausgabeziel.

```bash
export REMOTION_BROWSER_EXECUTABLE=/usr/local/bin/chromium
export OWLI_RENDER_GL=angle-egl
mkdir -p data/renders/vega-review
(
  cd video
  node_modules/.bin/remotion render src/index.ts OwliPodcast ../data/renders/vega-review/ABB-Test.mp4 \
    --props=../data/manifests/industrierobotik-grundlagen-de.review-final.json \
    --frames=180-239 --concurrency=2 --codec=h264 --muted \
    --browser-executable="$REMOTION_BROWSER_EXECUTABLE"
)
```

`video/remotion.config.ts` übernimmt `OWLI_RENDER_GL` für Aufrufe im `video/`-Verzeichnis. Ein explizites `--gl` hat Vorrang. Die beiden Python-Review-Werkzeuge der ersten Robotikfolge übernehmen dieselbe Einstellung und speichern den GL-Modus in der Render-Provenienz. Bei Wechsel zwischen den Backends ein eigenes Ausgabeziel verwenden und dieselbe Einstellung beim Aufruf von `verify` beibehalten. Die geprüften bestehenden Exporte behalten ihre historische Provenienz. Bei einem GPU- oder Darstellungsproblem den Prüfclip in einem frischen Verzeichnis mit `OWLI_RENDER_GL=swangle` wiederholen.

## Separate H.264-Vorschau mit VA-API

Dieser Schritt transkodiert eine vorhandene gerenderte MP4. Der Befehl erzeugt eine separate Datei und kopiert die erste Tonspur, sofern vorhanden. Eine vorhandene SRT wird separat zum gleichen Zeitbezug verwendet. Die Vorschau verwendet den begrenzten Farbbereich des VA-API-Pfads. Der Standard sind 3.000 kbit/s Zielbitrate und `/dev/dri/renderD128`. Mit `--bitrate-kbps` und `--device` lassen sich beide einstellen. FFmpeg muss `h264_vaapi` unterstützen und der Treiber den Encoder bereitstellen. [FFmpeg VA-API-Encoder](https://www.ffmpeg.org/ffmpeg-codecs.html#VAAPI-encoders)

```bash
uv run --locked owli preview-vaapi data/renders/vega-review/ABB-Test.mp4 \
  --output data/renders/vega-review/ABB-Test-VAAPI.mp4
ffprobe -v error -show_streams data/renders/vega-review/ABB-Test-VAAPI.mp4
```

## Messung auf dem Ryzen 5 5600G

Auf Ubuntu 24.04 mit zwei parallelen Renderseiten, Chrome for Testing 156 und Mesa 25.2.8 wurden Frames 180–1079 der Pick-and-Place-Eröffnung der ersten Industrierobotik-Folge getestet. Beide Wege lieferten 900 Bilder in 1920 × 1080 bei 30 fps. Die Kodierung war jeweils libx264 fast mit CRF 18. Die Zeit umfasst Rendern, Kodieren und Muxing nach dem Bundling.

| Prüfung | CPU | Vega | Zeitersparnis |
| --- | ---: | ---: | ---: |
| 30 Sekunden Three.js-Render | 110,6 s mit `swangle` | 65,1 s mit `angle-egl` | 41 % |
| FFmpeg-Transcode von 30 Sekunden bei 3 Mbit/s Zielrate | 8,1 s mit libx264 | 4,4 s mit VA-API | 46 % |

Chrome meldete `AMD Radeon Graphics (radeonsi renoir ACO)` für ANGLE-EGL und `SwiftShader` für den CPU-Lauf. Die frühere Bodengitter-Störung im ABB-/DH-Prototyp war bei einem erneuten 60-Bilder-Render mit echter GPU nicht sichtbar. Bei annähernd gleicher Dateigröße (11,22 bzw. 11,23 MB) lag libx264 im SSIM-Vergleich geringfügig näher an der Quelle (0,99836 gegenüber 0,99765). Alle Probevideos ließen sich vollständig dekodieren. Während der kurzen Läufe wurde kein Swap belegt. Die Zahlen gelten für diese Szene und Einstellungen.
