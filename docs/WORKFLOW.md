# Arbeitsablauf auf Ubuntu 24.04

## 1. Installation

Git LFS und ffmpeg installieren (Ubuntu apt). Für die Entwicklung Node.js 22, Python 3.12, uv und Codex installieren. Im Repository:

~~~bash
git lfs install
uv sync --locked --group dev
npm --prefix video ci
npm --prefix video run typecheck
~~~

WhisperX separat installieren, um seine schweren PyTorch-Abhängigkeiten vom schlanken CLI zu trennen:

~~~bash
uv venv .venv-whisperx --python 3.12
uv pip install --python .venv-whisperx/bin/python --torch-backend cpu whisperx==3.8.6
~~~

Bei Aufruf der CLI muss das Programm whisperx im PATH liegen, beispielsweise:

~~~bash
PATH="$PWD/.venv-whisperx/bin:$PATH" uv run owli transcribe data/audio/episode.mp3 --language de --model small
~~~

Beim ersten Start werden ASR- und Alignmentmodelle heruntergeladen. Für den Ryzen 5600G ist die CPU/INT8-Verarbeitung bewusst langsam, aber ohne NVIDIA-Karte möglich. Optionales Diarization-Setup nur bei Bedarf.

Auf dem vorbereiteten Arbeitsplatz liegen die Modelle unter data/models/. Für die lokale Transkription aus dem Repository-Stamm:

~~~bash
export TORCH_HOME="$PWD/data/models/torch"
PATH="$PWD/.venv-whisperx/bin:$PATH" uv run owli transcribe data/audio/episode.mp3 --language de --model "$PWD/data/models/faster-whisper-small"
~~~

## 2. Transkript und wissenschaftliche Freigabe

WhisperX erzeugt data/alignment/episode-de/episode.json mit Zeitmarken.
Vor Weiterverarbeitung wissenschaftliche Eigennamen, Abkürzungen, Formeln und Zahlen mit Originalaudio vergleichen.

Eine Arbeitskopie des WhisperX-JSON in demselben Verzeichnis als corrected.json speichern. In segments die Texte korrigieren und die zugehörigen Start-/Endzeiten in Sekunden am Audio prüfen. Alte Wortzeitmarken werden beim Alignment neu berechnet.

~~~bash
uv run owli duration data/audio/episode.mp3
uv run owli align data/audio/episode.mp3 data/alignment/episode-de/corrected.json --language de
uv run owli captions data/alignment/episode-de/corrected.words.json
~~~

Die Befehle erzeugen corrected.words.json mit ganzzahligen Millisekunden, corrected.words.captions.json und eine SRT daneben. Nach Text- und Timingfreigabe die Liste aus der Caption-Datei in das Feld captions des Episodenmanifests übernehmen. Längere Pausen trennen Untertitel. Fachwörter, ausgeschriebene Zahlen, Eigennamen und überlappende Sprecher benötigen Hörkontrolle. Bei fehlenden Wortzeiten das Segment korrigieren und erneut alignieren. Die Sprachauswahl steuert das Alignmentmodell. INT8 gilt für die ASR, das Alignment läuft separat auf der CPU.

## 3. Storyboard

Neue Episode durch Kopie von episodes/example/de/episode.json anlegen, id und Sprachkürzel festlegen, durationMs aus der Audiodauer bestimmen und Szenen definieren. Alle Zeitmarken in Millisekunden. Kein Szenenende nach durationMs. Optional captions als Abschnitte hinzufügen. Wissenschaftlich präzise Diagramme als echte Remotion-Komponenten vorsehen.

Die Produktionsvorlage enthält bewusst kein automatisches Projekt-Branding. Für neue Episoden den passenden freigegebenen Vor- und Nachspann einschließlich Sprachfassung und Förderhinweis ausdrücklich auswählen. Bestehende Manifeste bleiben unverändert. Die Zeitmarken der Fachfolge beziehen sich auf ihren Originalton; die externe SRT erhält beim Vorbereiten den Vorspannversatz. Die Untertitel der Förder-Narration müssen für den finalen Export gesondert geprüft und gegebenenfalls ergänzt werden.

Weitere Bildfassungen derselben Episode liegen unter `episodes/<id>/<sprache>/varianten/<variant>/`. Ihr Manifest ergänzt das Feld `variant`, etwa `zweitfassung`. Die Fassungen teilen sich die Audioquelle und das geprüfte Alignment. Für Varianten verwendet `owli prepare` den Namen `<id>-<sprache>.<variant>` für Render-Manifest, SRT und Medienordner. Die Erstfassung verwendet weiterhin `<id>-<sprache>`. Beim Rendern jeder Fassung einen eigenen MP4-Ausgabepfad angeben.

## 4. Bildfreigabe und SRT

Bildgenerierung durch Codex nach Freigabe des Storyboards. Bilder und ihre Herkunft prüfen, freigegebene Dateien nach assets/approved/ legen; korrekte Szene.asset-Pfade in JSON angeben. Git LFS verwaltet diese Bilddateien. Untertitel im JSON als captions übernehmen. owli prepare schreibt eine SRT nach data/captions/.

## 5. Rendering

~~~bash
uv run owli validate episodes/example/de/episode.json
uv run owli prepare episodes/example/de/episode.json
cd video
npx --no-install remotion render src/index.ts OwliPodcast ../data/renders/vorschau.mp4 --props=../data/manifests/example-de.json --frames=0-59 --concurrency=2
~~~

Bildqualität, Untertitel und Ton in der Vorschau prüfen. Nach Freigabe des finalen Exports im Verzeichnis video mit `npm run render -- --props=../data/manifests/example-de.json` vollständig rendern.


Für lokale Three.js-Szenen auf dem AMD-Server lässt sich ANGLE-EGL über `OWLI_RENDER_GL` wählen. Der [GPU-Workflow](GPU_RENDERING.md) beschreibt Gerätezugriff, Render-Provenienz und den separaten VA-API-Vorschau-Transcode.

## Technischer Test ohne Podcast

Im Repository-Stamm `uv run --locked python scripts/render_smoke.py` ausführen. Der Test erzeugt einen 1,5-sekündigen Testton mit Stille, rendert 45 Bilder und prüft im MP4 Bildgröße, Bildrate, Codecs sowie Beginn und Ende von Ton und Untertitel. Für ein vorhandenes Chromium den Pfad in REMOTION_BROWSER_EXECUTABLE setzen.

## Backup und Wiederherstellung

Originalaudio und die lokalen redaktionellen Zwischenstände unter data/ separat auf ein zweites Medium sichern. Bei der Übergabe SHA-256-Prüfsumme festhalten und nach dem Rückkopieren vergleichen. Zum Wiederherstellen den freigegebenen Git-Commit in einem eigenen Arbeitsverzeichnis auschecken, Git-LFS-Dateien mit `git lfs pull` holen, gesicherte Medien an ihre relativen Pfade kopieren und die gesperrten Abhängigkeiten installieren. Anschließend prepare und den kurzen Vorschau-Render erneut ausführen.

## Veröffentlichung

Siehe [PUBLISHING.md](PUBLISHING.md) für Metadaten, Paketierung und Freigabe. Kein automatischer Upload.
