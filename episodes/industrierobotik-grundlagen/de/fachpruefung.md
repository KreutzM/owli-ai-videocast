# Fach- und Produktionsprüfung (offen)

| Gegenstand | Kriterium / Nachweis | Status |
|---|---|---|
| URDF/DH | 50 gültige zufällige Gelenkvektoren, max. Matrixabweichung 1e-8 | Test implementiert |
| FK/Jacobi | Nullstellung, finite Differenzen, Handgelenksingularität q5=0 | Test implementiert |
| IK | Roundtrip <2 µm / 20 µrad numerischer Modellfehler; kein realer Genauigkeitsnachweis | Test implementiert |
| Bahn | Stichproben LIN/CIRC <3 µm, Limits/Geschwindigkeit im Modell | Generator prüft |
| Workspace | Seed 2400, 3500 Punkte, ohne Kollisionen/Dexteritätsnachweis | Generator |
| GLB | Render auf Zielsystem, Mesh-Orientierung/Pivots, Tool0/TCP gegen Python vergleichen | offen |
| Pick-and-Place | Geometrische Greifzustände und Werkstücktrajektorie implementiert; Sichtprüfung und Kollisionsfreiheit offen | Teilweise implementiert |
| Didaktik | Lernziele, Text, Tempo, Formeln, fachliche Quellen, visuelle Reduktion | Freigabe offen |
| Barrierefreiheit | gesprochene Beschreibung, Kontrast, X/Y/Z-Labels, separate SRT | Freigabe offen |
| Audio/Timing | tatsächlicher Ton, korrigiertes Alignment, SRT und Dauer | offen |
| Branding | Logos/Marken, Förderbezug, Lizenz, ggf. KI-Offenlegung | offen |
| Export | max. 1200 s, 1920×1080/30, H.264/AAC, genau Bild+Ton, Hash, Stichproben | offen |

Nicht als reale Robotersteuerung einsetzen. Geometrische Demonstration berücksichtigt keine Dynamik, Getriebekopplungen außerhalb des URDF, Lasten oder Sicherheitszonen. Testausführung und Sichtprüfung dokumentieren; nicht aus implementierten Assertions auf erfolgreiche Tests schließen.
