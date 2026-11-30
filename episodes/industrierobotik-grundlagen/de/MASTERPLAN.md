# MASTERPLAN · Industrierobotik – Von sechs Achsen zur Bewegung

Epic #30 · Teilaufgaben #31–#40 · **Entwurf zur Freigabe**

## Ziel und Lernziele

Deutschsprachige BSc-Kurzvorlesung Ingenieur-Informatik (THM), max. 20:00 inkl. Branding; Soll 19:30. Nach dem Video können Studierende sechs Gelenke und serielle Kette benennen, Position/Orientierung/TCP unterscheiden, FK und IK an einem 2R-Modell erklären, homogene Transformationen und klassische DH-Konvention einordnen, Arbeitsraum und Singularität erklären und PTP/LIN/CIRC sowie Bahn/Trajektorie unterscheiden. Voraussetzung: Vektoren, Sinus/Cosinus, Matrizenmultiplikation. Kein Ersatz für die ausführliche Herleitung, Dynamik, Sicherheitsunterweisung oder Programmierpraktikum.

## Architektur und Datenvertrag

- `assets/models/abb-irb2400/`: versionierte URDF/DAE/STL; Lizenz/NOTICE dort belassen. ROS-Industrial-Modell, keine verifizierte reale Roboterkalibrierung.
- `pipeline/owli_pipeline/robotics.py`: URDF-FK, klassische DH-FK, geometrische Jacobi-Matrix, lokale DLS-IK, Planar-FK/IK, PTP, Workspace, Limits. Keine neue Dependency.
- `plan.py`: numerisch berechnete Animationsdaten, Zielpunkte, Pfade, reproduzierbare Punktwolke; schreibt nur `data/scene-assets/industrierobotik-grundlagen/`.
- `modelle.mjs` / `modelle-web.mjs`: lokaler Chromium/Three.js-GLB-Export nach vorhandenem Muster, Kamera und Keyframes; `manifest.py`: Animatic/PoC und späteres Reviewmanifest aus freigegebenen Timings.
- Vorhandene Remotion-Komposition, Audio-/SRT-Pipeline und CI wiederverwenden. Keine Änderung der Dissertation. Keine neuen Netzwerk-/Cloud-/API-Abhängigkeiten.
- Mathematisch: Spaltenvektoren, rechtshändige URDF-Z-up-Frames, Meter/Radiant; Darstellung mappt (x,y,z)→(x,z,-y). `tool0` ist feste Flanschtransformation, plus illustrativer TCP-Offset entlang lokaler z-Achse. Klassische DH-Konvention mit unabhängiger Tabelle, keine Gleichsetzung mit URDF-Frames.

## Klassische DH-Tabelle des versionierten Modells

| i | θ-Offset | d [m] | a [m] | α |
|---|---:|---:|---:|---:|
| 1 | 0 | 0,615 | 0,1 | −π/2 |
| 2 | −π/2 | 0 | 0,705 | 0 |
| 3 | 0 | 0 | 0,135 | −π/2 |
| 4 | 0 | 0,755 | 0 | π/2 |
| 5 | 0 | 0 | 0 | −π/2 |
| 6 | 0 | 0,085 | 0 | 0 |

Aᵢ = Rz(qᵢ + Offsetᵢ) Tz(dᵢ) Tx(aᵢ) Rx(αᵢ). Frame 6 → tool0 = Rz(π); anschließend Tz(0,12 m) im Beispiel. Tests vergleichen URDF-FK und DH-FK über zufällige gültige Gelenkvektoren. Tabelle bezieht sich ausschließlich auf das eingecheckte Modell, nicht auf alle IRB-2400-Varianten.

## Meilensteine

1. #31/#32: Entwurf, Modell und Quellen fachlich prüfen. Lizenz Apache-2.0 dokumentiert; Freigabe/Markenrechte vor Veröffentlichung gesondert beurteilen.
2. #33/#34: numerische Tests, Frame-Abgleich, IK-Rückprüfung, Arbeitsraum, Bahnfehler und Gelenkgrenzen. DLS ist lokal, Nichtkonvergenz kein Beweis der Nichterreichbarkeit. Keine Kollisions-/Sicherheitszertifizierung.
3. #35: 75-s-PoC ohne Ton als technische Vorschau. Auf Zielrechner tatsächlich rendern, Ressourcen und Sichtprüfung dokumentieren; danach Design freigeben.
4. #36–38: vollständige Animatic als Rohfassung, Storyboard und visuelle Regie schärfen. Geometrische Pick-and-Place-Handlung und Dreifachvergleich visuell prüfen; Gelenkplots vervollständigen.
5. #39: Sprechertextentwurf abnehmen, Sprecherwahl/Audio, tatsächliche Zeitmarken und SRT. Audio nicht synthetisieren ohne Entscheidung. Originalton erhalten.
6. #40: Rendering erst nach Freigabe; Laufzeit, ffprobe, SHA-256, Szenengrenzen, Untertitel, Barrierefreiheit, Rechte, CI und lokale Reproduzierbarkeit.

## Fachquellen

- Kevin M. Lynch, Frank C. Park, *Modern Robotics: Mechanics, Planning, and Control*, Cambridge UP 2017, insbesondere Kap. 3–6 und 9: https://modernrobotics.northwestern.edu/
- J. Denavit, R. S. Hartenberg, *A Kinematic Notation for Lower-Pair Mechanisms Based on Matrices*, Journal of Applied Mechanics 22 (1955), 215–221.
- ROS-Industrial ABB IRB 2400: Quelle, Commit, Lizenz und NOTICE im Modellordner.
- Herstellerbegriffe PTP/LIN/CIRC sind hier allgemeine Lehrbegriffe, nicht verbindliche Beschreibung eines konkreten ABB-Controllers.

## Freigabestatus

Dieses Dokument, Sprechertext und GLB-Szenen sind Vorschläge/Produktionscode, keine freigegebenen Lehrmedien. Keine öffentliche Veröffentlichung. Siehe storyboard.md, fachpruefung.md und README.md.
