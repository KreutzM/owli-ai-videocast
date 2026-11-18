# Arbeitsablauf auf Ubuntu 24.04

## 1. Installation

Git LFS und ffmpeg installieren (Ubuntu apt). Für die Entwicklung Node.js 22, Python 3.12, uv und Codex installieren. Im Repository:

~~~bash
git lfs install
uv sync --group dev
cd video && npm install && npm run typecheck && cd ..
~~~

WhisperX separat installieren, um seine schweren PyTorch-Abhängigkeiten vom schlanken CLI zu trennen:

~~~bash
uv venv .venv-whisperx --python 3.12
uv pip install --python .venv-whisperx/bin/python whisperx
~~~

Bei Aufruf der CLI muss das Programm whisperx im PATH liegen, beispielsweise:

~~~bash
PATH="$PWD/.venv-whisperx/bin:$PATH" uv run owli transcribe data/audio/episode.mp3 --language de --model small
~~~

Beim ersten Start werden ASR- und Alignmentmodelle heruntergeladen. Für den Ryzen 5600G ist die CPU/INT8-Verarbeitung bewusst langsam, aber ohne NVIDIA-Karte möglich. Optionales Diarization-Setup nur bei Bedarf.

## 2. Transkript und wissenschaftliche Freigabe

WhisperX erzeugt data/alignment/episode-de/episode.json mit Zeitmarken.
Vor Weiterverarbeitung wissenschaftliche Eigennamen, Abkürzungen, Formeln und Zahlen mit Originalaudio vergleichen. In einem zweiten Entwicklungsschritt wird ein expliziter Forced-Alignment-Befehl für korrigierte Transkripte ergänzt. Die aktuell enthaltene CLI transkribiert und aligniert im WhisperX-Standardablauf.

## 3. Storyboard

Neue Episode durch Kopie von episodes/example/de/episode.json anlegen, id und Sprachkürzel festlegen, durationMs aus der Audiodauer bestimmen und Szenen definieren. Alle Zeitmarken in Millisekunden. Kein Szenenende nach durationMs. Optional captions als Abschnitte hinzufügen. Wissenschaftlich präzise Diagramme als echte Remotion-Komponenten vorsehen.

## 4. Bildfreigabe und SRT

Bildgenerierung durch Codex nach Freigabe des Storyboards. Bilder und ihre Herkunft prüfen, freigegebene Dateien nach assets/approved/ legen; korrekte Szene.asset-Pfade in JSON angeben. Git LFS verwaltet diese Bilddateien. Untertitel im JSON als captions übernehmen. owli prepare schreibt eine SRT nach data/captions/.

## 5. Rendering

~~~bash
uv run owli validate episodes/example/de/episode.json
uv run owli prepare episodes/example/de/episode.json
cd video
npm run render -- --props=../data/manifests/example-de.json
~~~

Bei großen Videos zuerst wenige Sekunden als Test rendern; Bildqualität und SRT manuell prüfen. Original-Audiodateien nie überschreiben. Der Upload nach YouTube erfolgt in der Startphase ausdrücklich manuell.
