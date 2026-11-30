# Storyboard – Produktionsentwurf, nicht freigegeben

Ziel: 19:30 min einschließlich integrierter Titel-/Schlussszene. Die Bildzeit ist eine redaktionelle Vorgabe, keine gemessene Sprachzeit. Der tatsächliche Ton bestimmt die finalen Grenzen. Die generierten GLBs sind reproduzierbare geometrische Lehrillustrationen, keine Simulation der Dynamik, Kollisionsfreiheit oder Griffkräfte.

| Zeit | Szene | Bild / Regie |
|---|---|---|
| 00:00–00:45 | intro · Von sechs Achsen zur Bewegung | Wie wird aus einer Zielpose eine Roboterbewegung? |
| 00:45–02:10 | axes · Sechs Drehgelenke | A1 Basis · A2 Schulter · A3 Ellbogen · A4–A6 Handgelenk |
| 02:10–03:00 | chain · Kinematische Kette | Starre Glieder und Drehgelenke |
| 03:00–04:05 | frames · Koordinatensysteme | Basis · Gelenke · Werkzeug |
| 04:05–05:00 | tcp · Position und Orientierung | TCP: Werkzeugmittelpunkt |
| 05:00–06:15 | workspace · Erreichbarer Arbeitsraum | Numerische Stichprobe · ohne Kollisionsprüfung |
| 06:15–07:00 | limits · Gelenkgrenzen und Erreichbarkeit | Position erreichbar ≠ jede Orientierung erreichbar |
| 07:00–08:25 | fk2r · Vorwärtskinematik: 2R | x = L₁ cos q₁ + L₂ cos(q₁+q₂) |
| 08:25–10:00 | fk6r · Vorwärtskinematik: 6R | T₀,TCP = A₁ · … · A₆ · T₆,TCP |
| 10:00–11:10 | ik2r · Inverse Kinematik | Ein Zielpunkt, zwei Gelenkkonfigurationen (2R) |
| 11:10–12:15 | ik6r · Von der Zielpose zu Gelenkwinkeln | Numerische IK · Startwert und Gelenkgrenzen |
| 12:15–13:00 | singularity · Singularitäten | Rangverlust der Jacobi-Matrix |
| 13:00–14:45 | dh · Denavit–Hartenberg | Rz(θᵢ) · Tz(dᵢ) · Tx(aᵢ) · Rx(αᵢ) |
| 14:45–15:30 | dhchain · DH- und URDF-Modell | Gleiche TCP-Pose, unterschiedliche Zwischenframes |
| 15:30–16:25 | ptp · PTP: Gelenkinterpolation | Die TCP-Bahn ist nicht im Voraus geometrisch festgelegt |
| 16:25–17:20 | lin · LIN: Gerade TCP-Bahn | Kartesischer Sollpfad → inverse Kinematik |
| 17:20–18:15 | circ · CIRC: Kreisbahn | Start · Zwischenpunkt · Ziel |
| 18:15–18:30 | trajectory · Bahn und Trajektorie | Geometrischer Pfad + Zeitparametrisierung |
| 18:30–19:15 | finale · Von der Aufgabe zur Bewegung | Planung → IK → Trajektorie → Achsregelung |
| 19:15–19:30 | outro · Industrierobotik · Grundlagen | BSc Ingenieur-Informatik · Lehrentwurf |

## Regie und Weiterentwicklung

- Orange: Roboter, Türkis: mathematische Größen, Blau/Grün/Rot: lokale Achsen (zusätzlich X/Y/Z im Sprechertext erklären). Ruhige Kamerafahrt, kein hektischer Schnitt, keine dekorativen KI-Bilder.
- Intro/Fazit: geometrisch berechnete Pick-and-Place-Bewegung mit zwei Stationen, schematischem Parallelgreifer, Werkstück, Heben/Absenken und 60°-Drehung während des Transfers. Das Werkstück folgt dem TCP ausschließlich zwischen Greifen und Lösen. Keine Kontaktkraft-/Kollisionssimulation; Abstände und visuelle Greifzustände vor Freigabe prüfen.
- Achsen: sechs isolierte Bewegungen (jeweils Rückkehr zur Ausgangspose), mit hervorgehobener Drehachse und zeitgesteuertem Label. Vor Freigabe DAE-Orientierung, Joint-Pivots und Kamerasichtbarkeit am Render prüfen.
- 2R: zwei Längen 1 m / 0,7 m; abstraktes Ersatzmodell. IK zeigt zwei Positionslösungen, nicht zwei vollständige Orientierungsposen.
- 6R: numerische Trajektorie und feste TCP-Orientierung bzw. Rotation um einen festen TCP. TCP-Offset 0,12 m ist didaktisch gesetzt, keine Herstellerangabe. DH-Beispiel zeigt allgemeine vier Transformationen, DH-Kette am ABB separat numerisch vergleichen.
- Workspace: 3500 deterministisch gezogene Gelenkvektoren, ausschließlich Positionsarbeitsraum ohne Kollisionsprüfung. Keine Hüllfläche oder dexteren Arbeitsraum behaupten.
- PTP/LIN/CIRC: drei einzelne Szenen plus gleichzeitiger Vergleich der drei identischen Modelle. Gleiche Endposen; CIRC zusätzlich Zwischenpunkt; geplante Zeitlupe ohne Behauptung über Herstellerregler. Gelenkwinkelplots, dynamische numerische Labels und weitere Schnitte sind für den finalen Schliff offen.

## Review-Verbesserung

Text steht in reservierten Kopf- und Fußbändern statt vor dem Roboter. PTP/LIN/CIRC verwenden gemeinsame Endpunkte mit 0,60 m Abstand; der Dreifachvergleich ergänzt maßstabsgleiche XY-Draufsichten der berechneten Bahnen und den maximalen räumlichen Abstand zum LIN-Segment. Keine überzeichneten Kurven.
