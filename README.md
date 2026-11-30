# Owli-AI Videocast Studio

Reproduzierbare, wissenschaftlich sorgfältige Videos aus Owli-AI-Podcasts: WhisperX (Wort-Zeitmarken), Codex (Bildideen und Illustrationen) und Remotion (1080p-Rendering).

**Status:** Sechs redaktionelle Episodenfassungen (IncluLearn.ai, AHRUS und Way-Buddy, jeweils DE/EN). Finale Mediendateien liegen lokal unter `data/`. Veröffentlichungsmetadaten sind Entwürfe.

## Voraussetzungen (Ubuntu 24.04)

- Git, Git LFS und FFmpeg
- Node.js 22 LTS und npm
- Python 3.12 und [uv](https://docs.astral.sh/uv/)
- Codex mit Zugriff auf die gewünschte Bildgenerierung, falls verfügbar

## Schnellstart

~~~bash
git clone https://github.com/KreutzM/owli-ai-videocast.git
cd owli-ai-videocast
git lfs install
uv sync --locked --group dev
uv run owli validate episodes/example/de/episode.json
uv run owli prepare episodes/example/de/episode.json
cd video
npm ci
npm run typecheck
npm run dev
~~~

**Bei einem Headless-Ubuntu-Server:** Remotion Studio per SSH-Tunnel öffnen (lokal im Terminal: ssh -L 3000:127.0.0.1:3000 USER@SERVER; anschließend http://localhost:3000 im Browser). Studio nicht ungeschützt ins öffentliche Internet stellen.

Optional kannst du die aktuellen offiziellen Remotion-Skills für Codex installieren: npx -y skills@latest add remotion-dev/skills -g -y.

Remotion Studio zeigt die Demokomposition **OwliPodcast**. Das Rendern der vorbereiteten Episode erfolgt im Verzeichnis video:

~~~bash
npm run render -- --props=../data/manifests/example-de.json
~~~

Das Skript schreibt standardmäßig nach ../data/renders/video.mp4. Ohne echte Audiodatei ist die Demo stumm.

## Echte Podcast-Episode hinzufügen

1. Episode aus [templates/episode.json](templates/episode.json) in ein neues Sprachverzeichnis kopieren und ID, Dauer, Titel und Szenen anpassen.
2. Original-Audio lokal unter data/audio/ ablegen und in episode.json relativ zum Repository referenzieren.
3. Sprachversion mit WhisperX transkribieren (siehe docs/WORKFLOW.md), Text fachlich korrigieren und danach erneut alignieren.
4. Zeitcodierte Untertitel und Storyboard prüfen. Freigegebene Bilder in assets/approved/ ablegen (Git LFS).
5. Mit uv run owli prepare ... Medien bereitstellen, dann mit Remotion die Vorschau und das finale Video erzeugen.

## Architektur

- **episodes/**: Versionierte redaktionelle Metadaten und Storyboards
- **schemas/**: JSON-Schema der Episoden
- **pipeline/**: Python-CLI zur Prüfung, Asset-Vorbereitung und SRT-Erzeugung
- **video/**: React/TypeScript/Remotion
- **assets/approved/**: freigegebene Bilder unter Git LFS
- **data/**: Original-Audio, WhisperX-Ausgaben, gerenderte Videos (nicht versioniert)
- **docs/**: Workflow, Architektur, wissenschaftliche Leitlinien
- **AGENTS.md**: verbindliche Codex-Projektanweisungen

## Veröffentlichung (YouTube)

Die eigenständige Offline-Publishing-Schicht erstellt aus zugeordneter MP4 und SRT ein lokales Review-Paket mit sprachspezifischem Remotion-Thumbnail. Sie lädt nichts hoch und ändert keine vorhandenen Renderings. Siehe [Publishing-Workflow](docs/PUBLISHING.md).

## Qualitätsregeln

Das Originalaudio bleibt unverändert. Eine Illustration darf keine realen Versuchsergebnisse oder Messwerte vortäuschen. Untertitel werden anhand der tatsächlichen Sprachaufnahme synchronisiert; jedes Sprachpaar erhält eigene Zeitmarken. Veröffentlichung und kostenpflichtige API-Aufrufe brauchen explizite Freigabe.

Weitere Details: docs/ARCHITECTURE.md, docs/WORKFLOW.md, docs/VISUAL_STYLE.md.

## Lehrvideo Industrierobotik (Produktionsentwurf)

[Produktionsanleitung, MASTERPLAN, Storyboard und numerisch erzeugte 3D-Szenen](episodes/industrierobotik-grundlagen/de/README.md) (Epic #30). Keine fertigen oder freigegebenen Medien.
