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
