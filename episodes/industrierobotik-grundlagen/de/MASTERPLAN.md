# MASTERPLAN · Industrierobotik – Von sechs Achsen zur Bewegung

Epic #30 · Teilaufgaben #31–#40 · **Entwurf zur Freigabe**

## Ziel und Lernziele

Deutschsprachige Kurzvorlesung für den BSc Ingenieur-Informatik an der THM. Vorkenntnisse sind Vektoren, Trigonometrie, Matrizenmultiplikation und Grundkenntnisse im Programmieren. Die 20 Szenen ergeben 19:30 einschließlich integrierter Titelsequenz und Abschlusskarte. Die absolute Exportgrenze beträgt 20:00 einschließlich eines gegebenenfalls später freigegebenen Brandings.

Die Pick-and-Place-Aufgabe eröffnet die Folge und kehrt als Anwendung der Konzepte wieder. Nach dem Video können Studierende

1. A1 bis A6 am ABB-Modell lokalisieren und für eine isolierte Gelenkdrehung vorhersagen, welche Glieder sich mitbewegen.
2. Den TCP im Bezug auf Basis und Werkzeug beschreiben und bei einer gezeigten Bewegung Position und Orientierung getrennt beurteilen.
3. Einen 2R-Endpunkt per Projektion berechnen und begründen, wann verschiedene Gelenkwinkel zu demselben Zielpunkt führen.
4. Die vier klassischen DH-Operationen in richtiger Reihenfolge nennen und erklären, warum verschiedene Frame-Zuordnungen zur selben TCP-Pose führen können.
5. Arbeitsraumstichprobe, geometrisch nachgewiesene Unerreichbarkeit und Rangverlust einer erreichbaren Pose unterscheiden.
6. PTP, LIN und CIRC an gleich skalierten Bahnen identifizieren und für Hub, Transfer und Ablage begründen, welche Vorgabe sie wählen würden.

Die Steuerungskette endet bei Sollwerten, Regelung und Rückmeldung. Antriebsdynamik, industrielle Steuerungsparameter und funktionale Sicherheit bleiben außerhalb der Vertiefung dieses Videos.

## Architektur und Datenvertrag

- `assets/models/abb-irb2400/`: versionierte URDF/DAE/STL; Lizenz/NOTICE dort belassen. ROS-Industrial-Modell, keine verifizierte reale Roboterkalibrierung.
- `pipeline/owli_pipeline/robotics.py`: URDF-FK, klassische DH-FK, geometrische Jacobi-Matrix, lokale DLS-IK, Planar-FK/IK, PTP, Workspace, Limits. Keine neue Dependency.
- `plan.py` liefert numerische Animationsdaten, Zielpunkte, Pfade und die reproduzierbare Punktwolke. Geometrie der Lehrzelle und Greifzustände werden für Export und Abstandsprüfung aus denselben Planwerten bezogen. Neue Referenzen und spätere Review-Fassungen nutzen eigene lokale Asset-Pfade.
- `modelle.mjs` / `modelle-web.mjs`: lokaler Chromium/Three.js-GLB-Export nach vorhandenem Muster, Kamera und Keyframes; `manifest.py`: Animatic/PoC und späteres Reviewmanifest aus freigegebenen Timings.
- Vorhandene Remotion-Komposition, Audio-/SRT-Pipeline und CI wiederverwenden. Keine Änderung der Dissertation. Keine neuen Netzwerk-/Cloud-/API-Abhängigkeiten.
- Die Modellrechnung verwendet Spaltenvektoren, rechtshändige URDF-Z-up-Frames, Meter und Radiant. Die Darstellung bildet (x, y, z) auf (x, z, −y) ab. `T_{a,b}` überführt Koordinaten aus b nach a. Winkel im Bild werden bei Bedarf in Grad umgerechnet. Der TCP liegt im Beispiel 0,12 m in positiver lokaler Z-Richtung von `tool0`. Die DH-Tabelle definiert eine eigene Frame-Zuordnung.
- Bei der Abstandsprüfung wird jedes STL im Link-Frame durch seine kleinste achsenparallele Box umschlossen. Im Welt-Frame testen wir deren Orientierung mit den Separationsachsen beider Boxen und ihren Kreuzprodukten. Ein positiver projizierter Abstand ist eine konservative Untergrenze an genau der geprüften Pose. Eine Überlappung solcher Boxen wäre für Meshes zunächst unentschieden.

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

1. **Fachfreigabe.** Sprechertext, redaktionelles Timing, Regie und visuelle Referenzstichproben zusammen prüfen. Provenienz, mathematische Nachweise und Grenzen stehen in der Fachprüfung. Institutionelle Logos und Wortmarken bedürfen einer eigenen redaktionellen Entscheidung.
2. **Gestaltungsfreigabe.** Den 75-s-Demonstrator aus Pick-and-Place, Achsfolge, IK, DH und Bahnvergleich auf der Zielhardware rendern. Abstände, Lesbarkeit, Bewegungsrhythmus und Diagramme sichten. Danach die übrigen Kapitel ausarbeiten.
3. **Vorschaufreigabe.** Vollständige Animatic sichten, Stimme auswählen und den freigegebenen Text einsprechen. WhisperX und Hörkontrolle liefern Tonmarken und separate Untertitel. Die Review-Fassung hat eigene Ausgabepfade.
4. **Exportfreigabe.** Vollständigen Export gegen Ton, Bild, SRT, Kapitelmarken, Thumbnail, Laufzeit, Spuren und Prüfsummen prüfen und vorlegen. Eine spätere Veröffentlichung braucht eine separate Zustimmung.

## Fachquellen

- Kevin M. Lynch und Frank C. Park, *Modern Robotics: Mechanics, Planning, and Control*, Cambridge UP 2017. Bezugssysteme, FK, Jacobi-Matrix, IK und Trajektorien in den Kapiteln 3–6 und 9. [Bezugssysteme](https://modernrobotics.northwestern.edu/chapters/chapter3/) · [FK](https://modernrobotics.northwestern.edu/chapters/chapter4/) · [Jacobi-Matrix](https://modernrobotics.northwestern.edu/chapters/chapter5/) · [IK](https://modernrobotics.northwestern.edu/chapters/chapter6/) · [Trajektorien](https://modernrobotics.northwestern.edu/chapters/chapter9/)
- J. Denavit, R. S. Hartenberg, *A Kinematic Notation for Lower-Pair Mechanisms Based on Matrices*, Journal of Applied Mechanics 22 (1955), 215–221. [Originalpublikation](https://doi.org/10.1115/1.4011045)
- ROS-Industrial ABB IRB 2400: Quelle, Commit, Lizenz und NOTICE im Modellordner.
- Herstellerbegriffe PTP/LIN/CIRC sind hier allgemeine Lehrbegriffe, nicht verbindliche Beschreibung eines konkreten ABB-Controllers.

## Freigabestatus

Die Fachfreigabe für Sprechertext, redaktionelle Zeitmarken, Storyboard und Bildkonzept wurde im Gespräch zum Stand `9c412ad` in PR #42 erteilt. Anschließend wurden der 75-Sekunden-Demonstrator zum Stand `13be239` und Charon als synthetische Sprecherstimme freigegeben. Die Freigabe der vollständigen Vorschau umfasst das Bild, die Narration und die separate SRT. Die [Fachprüfung](fachpruefung.md) dokumentiert die Nachweise. Die [Produktionsanleitung](README.md) verknüpft die reproduzierbaren Ausgaben.
