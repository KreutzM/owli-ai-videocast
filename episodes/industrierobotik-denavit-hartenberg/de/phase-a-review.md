# Produktionsprüfung · Phase A

Die Produktion liegt im separaten Worktree `../owli-ai-videocast-dh` auf `production/industrierobotik-dh`. Ausgangspunkt ist `origin/main` bei `6a40671`. Der bestehende Publishing-Worktree und die freigegebenen Medien blieben erhalten. [Draft-PR #55](https://github.com/KreutzM/owli-ai-videocast/pull/55)

## Nachweise

| Prüfung | Ergebnis |
| --- | --- |
| Genaue Basis | Gesperrte Umgebungen installiert. 73 pytest-Tests, erweiterter Ruff, TypeScript und alle drei Smoke-Skripte bestanden. PR #53 samt Review, Builder-Kommentar und Re-Review sowie Epic und Issues #44–#52 abgeglichen. |
| Arbeitsstand | 78 pytest-Tests, erweiterter Ruff, TypeScript und drei lokale Render-Smokes bestanden. Die DH-Smokes umfassen fehlende Matrix, gelöschte Geometrie, belegte SRT-Zone und drei gerenderte CAD-Posen. Animatic-, Referenz-, CAD- und Studienmanifest validiert. |
| 19:00-Baseline | Alle 43 diskreten Zustände der 18 Szenen aus Remotion als Full-HD-Stills gerendert. 720p-Ansicht als Standbildfolge auf der exakten redaktionellen Uhr, H.264, 34.200 Frames bei 30 fps. Vollständig dekodiert. |
| Bestehende Referenzen | Stumme 75-s-Animatic mit 2.250 Frames und 15-s-CAD-/Matrix-Prototyp mit 450 Frames jeweils bei 1080p/30 fps. Beide H.264-Videos vollständig fehlerfrei dekodiert. Der CAD-Export ist bytegleich reproduzierbar. |
| Neue 2R-Bewegungsstudie | Stumme 20-s-Studie mit 600 Frames, 1920 × 1080, 30 fps, H.264, vollständig dekodiert. Der reservierte Untertitelstreifen blieb in allen 600 Bildern frei. Kopplung der vier Zellenpaare an ihre Summanden auch in der Bewegung geprüft. |
| Aufwand 2R-Studie | 47,83 s Renderzeit mit Chrome, `swangle`, Concurrency 2 und libx264. 366.196 Byte. Gemeldeter maximaler RSS 904.224 KiB für den gemessenen Prozesslauf; die Zahl ist keine Summe über alle Chromium-Prozesse. Keine Auslagerung im gemessenen Lauf gemeldet. |
| Reproduzierbarkeit 2R-Studie | Render-Provenienz mit Commit, SHA-256 der Eingaben und Parametern. Zweiter Aufruf auf identischem Stand hat die bestehende Studie geprüft und wiederverwendet. `SHA256SUMS` für die Videos und die Studienprovenienz lokal geprüft. |

Die npm-Installation meldete Audit-Hinweise für den bestehenden Lockfile-Stand. Es gab in Phase A keine Abhängigkeitsänderungen. Die gesperrte Build- und Renderumgebung war funktionsfähig.

## Sichtbefunde

- Alle 43 Zustände auf den drei Kontaktbögen betrachtet und DH-Rx, CAD-Zwischenpose und 2R-Studie in höherer Auflösung geprüft. Die 19-Minuten-Baseline bestätigt die Reihenfolge der Lehrtafeln und die räumlich freien Untertitelstreifen.
- Statische DH-Frames nutzen zu wenig Höhe. Die vorher/nachher-Box beim Rx verdeckt im Baseline-Still einen Teil des Achsverlaufs. Das finale Teil-I-Video zeigt kräftige Maßpfeile und verständliche Perspektiven. Der Demonstrator übernimmt pro Operation eine eigene Perspektive und setzt Labels mit Abstand zur Geometrie.
- In der CAD-Referenz bleiben Sockel, Werkzeug und `z₀ / A1` bei 0°, 45° und 90° sichtbar. Der Roboter ist im Panel noch relativ klein. Die Referenz beweist die gemeinsame Uhr von Bewegung und TCP-Matrix. Für die geometrische Herleitung werden Nahansichten von Basis, Schulter und Ellbogen und größere transparente Achs-Overlays benötigt.
- Die 2R-Studie belegt die Bildfläche jetzt durch zwei große 4×4-Matrizen und kennzeichnet aktive Zellen mit Akzent und Unterstreichung. Die Operanden und das Ergebnis bleiben auch in der 720p-Ansicht lesbar. Das Ergebnisbild greift noch auf die statische 2R-Ansicht der Baseline zurück. Der Demonstrator soll den Zielmatrixeintrag und die unabhängig animierten Projektionen innerhalb derselben Erklärung sichtbar verbinden.

## Lokale Dateien

Unter `data/renders/industrierobotik-denavit-hartenberg/phase-a/` im Produktions-Worktree:

- `Animatic-Baseline-19min.mp4`, `75s-Animatic-Baseline.mp4`, `CAD-Matrix-Baseline.mp4` und `CAD-Kontaktbogen.jpg`
- `Baseline-Kontaktbogen-1.jpg` bis `Baseline-Kontaktbogen-3.jpg`, `baseline-states.json` und 43 Einzelbilder
- `produkt-v2/2R-Produkt-Bewegungsstudie.mp4` mit Provenienzdatei, `Produkt-Kontaktbogen.jpg` und Detailbildern in 1080p/720p
- `SHA256SUMS`

Die Baseline-Renders stammen von den Animatic- und CAD-Props des gemergten Stands. Die Bewegungsstudie gehört zur technischen Vorbereitung für B. Die Fachfreigabe A betrifft den [Sprechertext](sprechertext.md), das [Storyboard](storyboard.md) und die [Fachprüfung](fachpruefung.md).
