# Technische Prüfung · 75-Sekunden-Demonstrator

## Film und Bildprüfung

Die abzugebende Fassung liegt im Produktions-Worktree unter `data/renders/industrierobotik-denavit-hartenberg/demonstrator-2/`. Die MP4, der Kontaktbogen mit Zeitcode und die Bildpaare in 1080p und 720p stammen aus demselben Renderstand.

| Prüfung | Nachweis |
| --- | --- |
| Video | 75,000 s, 2.250 Bilder, 1920 × 1080, 30 fps, eine H.264-Spur. Stumme Referenz mit separat reservierter Untertitelzone. FFprobe und vollständige FFmpeg-Dekodierung fehlerfrei. |
| Freifläche | Die unteren 16 % sind frei. Die verkleinerte RGB-Prüfung aller 2.250 Bilder ergab dort maximal 40 pro Farbkanal (Skala 0–255). |
| Sichtproben | 36 Kontaktbogenfelder aus der MP4 und dieselben Details in beiden Auflösungen. Insbesondere vor und nach den Kapitelschnitten, während der Bewegung und an den Endzuständen geprüft. |
| Beschriftung | Rz, Tz, Tx und Rx sind farblich und mit Unterstrich zugeordnet. Koordinatenachsen tragen Buchstaben, die Normalenfußpunkte eigene Namen. In der 2R-Draufsicht liegen die Achsenden und x-/y-Labels im Panel. Im CAD-Ausschnitt sind Sockel, Werkzeug, TCP-Label und z₀/A1 sichtbar. |
| Kontrast | Für die Originalfarben des Geometriepanels liegt das Verhältnis zum Panelhintergrund bei 5,13:1 (x), 6,43:1 (y), 5,52:1 (z) und 6,36:1 (Winkel und Maße). Aktive Zellen und Faktoren haben zusätzlich Unterstreichungen. |
| Betrieb | Remotion 4.0.544, Chrome for Testing 156.0.8078.4, H.264 mit libx264 bei CRF 18 und Preset fast. Zwei parallele Renderseiten. Ein separater WebGL-Test mit denselben ANGLE-Schaltern meldete AMD Radeon Graphics, radeonsi renoir ACO. |
| Renderaufwand | 2:44,04 min, 9.333.092 Byte, maximal gemeldeter RSS 900.532 KiB im gemessenen Prozesslauf und keine gemeldete Auslagerung. Der RSS-Wert ist keine Summe über die Browserprozesse. |
| Integrität | Rendercommit `a8cd7c0227104ae9faa2b73312b1a043e91c8ec0`. SHA-256 der MP4 `736cd987265be2ba3b2e6ff5886cc5e240d368931d62a9ddf1782730bced315b`. Prüfungen aus der lokalen `SHA256SUMS` bestanden. |

Der Tz-Ausschnitt erhielt nach der Einzelbildprüfung mehr Platz für die z-Beschriftung. Die zweite Vollfassung vergrößert den oberen Rand der 2R-Draufsicht und beschriftet den TCP am ABB-Modell. Die erste Vollfassung liegt als Vergleich im separaten Verzeichnis `demonstrator-1/`.

Die Sequenzen passen die Lesedauer an einen 75-Sekunden-Referenzfilm an. Beim Übertragen auf den Hauptfilm erhalten besonders die DH-Matrixzustände und das 2R-Produkt die im Storyboard vorgesehenen längeren Haltezeiten. Die Sonderfälle der Frame-Wahl und die Mehrgelenkpose des ABB sind Teil der vollständigen Szenenproduktion.

## Reproduktion und Tests

- Der Plan und das GLB wurden in einem zweiten Verzeichnis bytegleich erzeugt.
- Der 75-s-Render ist per Eingabefingerabdruck an den Git-Stand, das Manifest, die Renderquellen, die gestagte GLB-Datei, die Modelle und die Werkzeugversionen gebunden. Die Ausgabe und ihre Provenienz stehen in `SHA256SUMS`. Ein zweiter Aufruf auf identischem Stand hat den fertigen Render verifiziert und wiederverwendet. Die Reproduktion verwendet bei Änderungen einen eigenen Ausgabepfad.
- 82 Python-Tests, erweiterter Ruff, TypeScript und alle drei lokalen Remotion-Smokes bestanden. 21 eingecheckte Episodenmanifeste sowie das Demonstrator-Manifest validiert. Der zusätzliche Prüfer gleicht Renderer-Zwischenzustände und exportierte ABB-Gelenkspuren mit der numerischen Sollrechnung ab. [Mathematische Prüfungen](fachpruefung.md#mathematische-prüfung-des-demonstrators)

[Renderkommando und Eingabepfade](README.md#75-sekunden-demonstrator)
