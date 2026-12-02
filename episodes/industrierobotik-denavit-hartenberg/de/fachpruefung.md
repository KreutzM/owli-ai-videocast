# Wissenschaftliche Prüfliste · Entwurf

- [ ] Fachfreigabe der endgültigen Narration und Frames.
- [ ] Abgleich aller symbolischen und numerischen Beispiele mit dem Rechenkern.
- [ ] Achsgeraden und gemeinsame Normale bei vier Achslagen geometrisch prüfen; nicht eindeutige Frame-Wahlen dokumentieren.
- [ ] ABB-DH-Zwischenframes gegen echte Gelenkachsen prüfen; vollständige DH/URDF-TCP-Matrix bei identischer Basis und Tool vergleichen.
- [ ] Bewegte Robotermodelle gegen tatsächliche GLB-Zeiten und Gelenkgrenzen prüfen.
- [ ] Sichtprüfung bei 1080p und 720p, notwendige Labels, Untertitelzone, vollständige Narrations-/Bildsynchronität.
- [ ] Provenienz, Prüfsummen, Rechte, Förderzuordnung und Freigabe der Publikation.

Der neue Rechenkern enthält eine geschlossene klassische DH-Matrix, unabhängige Faktormultiplikation, Prüfung von SE(3), Inverse und Punkt/Richtungsabbildung. Tests in tests/test_transforms.py. Bestehende Tests der ABB-Kette bleiben erhalten. Automatisierte Checks sind keine visuelle oder fachliche Freigabe.
