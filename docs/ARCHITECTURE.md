# Architektur und Zuständigkeiten

## Datenfluss

Podcast-MP3 (data/audio, lokal) → WhisperX (data/alignment) → fachlich korrigiertes Transkript und Alignment → redaktionelles Storyboard (episodes, Git) → Codex-Bildgenerierung (assets/approved, Git LFS) → owli prepare (data/manifests + video/public/generated) → Remotion → MP4 und SRT in data/.

Das JSON in episodes/ ist die versionierte **Quelle der Wahrheit**. Die gerenderte Props-Datei in data/manifests ist eine Ableitung. Alle Zeitangaben sind integer Millisekunden. Ein Sprachwechsel erzeugt eine eigene Episode und neue Zeitmarken. Bilder ohne Sprache können zwischen Sprachversionen geteilt werden.

## Laufzeitumgebung

- Kein CUDA auf Ryzen 5 5600G; CPU/INT8 für WhisperX.
- Render mit Remotion/Chromium und maximal 2 parallelen Frames beginnen.
- Python- und Remotion-Abhängigkeiten isolieren: WhisperX kann in einem zweiten virtuellen Environment installiert werden.
- Zunächst keine Background-Jobs, keine externen Datenbanken und keine YouTube-API-Credentials.

## Rendering-Vertrag

Eine Szene enthält id, type, heading, startMs und endMs. Bilder benötigen asset, das ausschließlich auf freigegebene Dateien unter assets/approved/ verweist. Audio verweist auf data/audio/. owli prepare kopiert freigegebene Medien in den ignorierten Remotion-Public-Bereich und erstellt ein vollständiges Render-Manifest.

## Designentscheidungen

- Globale Projektregeln: AGENTS.md.
- Bildgenerierung interaktiv mit Codex; keine API-Automatisierung voraussetzen.
- Wissenschaftliche Diagramme vorzugsweise als prüfbare Vektorgrafiken / React-Komponenten.
- Git LFS für freigegebene Bild-Binärdateien; große Ausgangsmedien und MP4 bleiben lokal.
- GitHub Actions testen Code und Schemas, rendern keine langen Videos.

## Noch zu implementieren

Das Projekt enthält zunächst ein funktionales Demo-Rendering und eine WhisperX-CPU-CLI, aber noch keinen korrigierten-Transkript-Aligner, keine semantische Storyboard-Automatik, keine echten KI-Bilder, keine Thumbnails und keinen YouTube-Upload. Diese Erweiterungen sollten in separaten, testbaren Pull Requests erfolgen.
