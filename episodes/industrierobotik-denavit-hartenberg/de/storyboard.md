# Storyboard · Entwurf (nicht freigegeben)

Die exakten Szenenintervalle und numerischen Zustände entstehen aus plan.py. Die folgenden Regieaufträge sind Ergänzungen zur zunächst stummen mathematischen Animatic.

| Kapitel | Visueller Ablauf | Prüfkriterium |
|---|---|---|
| Motivation | ABB in bekannter Lehrzelle, sechs Gelenkwinkel, TCP-Frage; Gehäuse zu Kette überblenden | tatsächliches versioniertes Modell; keine fiktiven Daten |
| Frames/R | Fester Punkt, zwei Frames, dann Rotation mit Achsenprojektionen und Matrixspalten | gleiche physische Punktlage, rechtshändiges R |
| Homogen | 3×3-Problem, w=1/0, 4×4-Block, Punkt/Richtung gleichzeitig, 90°-Rechnung | Translation wirkt nur bei Punkt |
| Komposition | zwei gleich skalierte Darstellungen Rz Tx und Tx Rz; Indizes und Rückweg | lokale vs. globale Achse, T T⁻¹=I |
| DH-Frames | zwei Gelenkachsen, Normalen konstruieren; parallel, schneidend, windschief, koaxial | echte 3D-Geometrie, senkrechte Normale; Sonderfälle korrekt |
| DH-Matrix | vier Schritte mit jeweils großer Matrix, Ghost-Frame und Maß; R/P-Wechsel | Zwischenframes aus Faktoren, symbolische Matrix ohne falsche Vorzeichen |
| 2R | Tabelle aus zwei Gliedern, relative q2, A1/A2, Produkt und trigonometrischer Abgleich | exakt gleiche Endpose, Leserichtung der Faktoren |
| ABB | DH-Achsen und Maße am CAD, Zeile 1/2/3/4 exemplarisch konstruieren, alle sechs Zeilen, Tool-Offset, Nullpose/A1=90°/nichttriviale Pose | numerischer URDF-Abgleich; DH-Frames nicht mit URDF-Pivots verwechseln |
| Quiz | Fehlerkarten, Aufgabe Framewechsel, Denkpause, Lösung | Antwort aus T-Richtung ableiten |
| Ende | Kette von Achsgeometrie zu TCP, Verweis auf Übungen | klare Merksätze, keine neuen Inhalte |

Regie: Wechsel durch Inhalt statt bloßer Kamerafahrt, mindestens 720p-Lesbarkeit, 1080p-Abnahme. Neue obligatorische Labels nicht ausblenden. Prüfe Schnitte und Zwischenframes. Die 75-s-Referenz soll Punkt/Richtung, DH-Schrittfolge und 2R abdecken; später ABB-CAD-Referenz zusätzlich prüfen.
