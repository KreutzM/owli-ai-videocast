# Denavit-Hartenberg verstehen · Produktion

Epic #44, Arbeitspakete #45–#52. Der Hauptfilm ist für 19:00 geplant. Der versionierte Entwurf ist nicht freigegeben. Keine neue Modellkopie und keine kostenpflichtige API.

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
