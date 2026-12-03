# Produktionsprüfung C · Denavit-Hartenberg verstehen

## Freigabestand

Fachtext, Zeitplanung und Storyboard (A) sowie der 75-Sekunden-Demonstrator (B) sind im Produktionschat freigegeben. Der Auftraggeber genehmigte auch die Generierung mit Google Charon über den vorhandenen PES-/OpenRouter-Runner. Die nachfolgenden Prüfungen betreffen die erste durchgehende vertonte Fassung für die Sicht-, Hör- und Fachabnahme (C). Der nächste Export nach dieser Abnahme ist der wissenschaftliche Hauptfilm in 1080p bei 30 fps. Die Reproduktion verwendet die archivierten WAVs und benötigt keine neue Synthese.

## Zeitachse und wissenschaftliche Prüfung

- Die 18 Szenen belegen die freigegebenen 19:00. Die stumme Animatic umfasst 6.840 Bilder bei 6 fps. Ihr vollständiger Dekodierlauf und Kontaktbogen decken alle 18 Szenen ab. Die Tonprüffassung verwendet dieselbe Szenenstruktur mit wortverankerten Rechenschritten.
- Punkt und freie Richtung, Produktreihenfolge, die bewegte Inverse, gerichtete Achsenfälle und klassische DH-Faktoren verwenden die aus dem Lehrdatensatz berechneten Geometrien und Matrizen. Die 2R-TCP-Pose ist über beide Rechenwege bestätigt und hat die Position x = 0,866025… m, y = 1,2 m, z = 0 m bei +90° um z.
- Der ABB-Abgleich vergleicht die Modellrechnungen einschließlich der festen Transformationen nach tool0 und zum Lehr-TCP. Er prüft die Nullpose, A1 = +90° und eine gültige mehrachsige Konfiguration. Die Abweichungen berichten über die numerische Konsistenz des Lehrmodells.
- Der Prüfer liest die exportierten GLB-Gelenkspuren für fünf CAD-Szenen. Die stärkste beobachtete Gelenkgeschwindigkeit beträgt 10,422°/s, sämtliche Grenzprüfungen bestehen. Die Feldausschnitte wurden an 1.108 Stützstellen geprüft. Die Float32-Rundung ändert die Zeitpunkte um höchstens 0,00181 ms. Die abgespielten Übergangskonfigurationen wurden gegen die URDF-Kinematik geprüft. Beleg in `CAD-Zeitachse.json` und [Fachprüfung](fachpruefung.md).

## Stimme, Wortanker und Untertitel

- Die Charon-Narration umfasst 48 Passagen und genau 1.970 gesprochene Wörter. Die zwei Denkpausen im Quiz dauern je acht Sekunden. Zwei Absätze wurden zeitlich komprimiert, um die freigegebenen Szenengrenzen und Denkpausen einzuhalten. Die Abspielgeschwindigkeit wurde bei der Montage ohne Tonhöhenänderung angepasst.
- WhisperX richtete den korrigierten Text lokal mit CPU/INT8 aus. Die homogene Zeile erhielt eine Neuaufnahme, nachdem die automatische Gegenerkennung „unverändert“ mehrdeutig erkannt hatte. Das CPU/INT8-Gegenmodell erkannte das Wort in der Neuaufnahme. Der Einsatz der Neuaufnahme wurde auf den vorhandenen Wortanker ausgerichtet. Gegenüber dem 720p-Bildrender bleiben 41 geprüfte Wortanker innerhalb von 20 ms. Der WAV-Master wurde gegen Übersteuerung nachbearbeitet und erreicht knapp −1,5 dBFS.
- Die separate deutsche SRT umfasst 201 Segmente. Sie hält den Wortlaut, maximal zwei Zeilen à 42 Zeichen, eine Mindestdauer von 1,281 s und maximal 19,16 Zeichen pro Sekunde ein. Die Intervalle sind sortiert und überschneidungsfrei. Die menschliche Hörabnahme ist Teil von C.

## Lokale Dateien

Alle Renderpfade beziehen sich auf `data/renders/industrierobotik-denavit-hartenberg/`.

| Pfad | Inhalt |
| --- | --- |
| `review-1/Denavit-Hartenberg-Review-Freigabe-DE.mp4` | Vertonte Prüffassung |
| `review-1/Denavit-Hartenberg-Review-Freigabe-DE.srt` | Separate deutsche Untertitel |
| `review-1/Kontaktbogen-18-Szenen.jpg` | Alle Lehrszenen |
| `review-1/Kontaktbogen-17-Schnitte.jpg` | Letztes und erstes Bild aller Szenenübergänge |
| `review-1/Raster-1.jpg` bis `Raster-4.jpg` | Bilder im 12-Sekunden-Raster |
| `review-1/Fachdetails.jpg`, `review-1/Details-1080p/` | 20 ausgewählte Rechenzustände und 98 Einzelbilder in Full HD |
| `review-1/Pruefprotokoll.json`, `ffprobe.json`, `SHA256SUMS`, `*.provenance.json` | Prüfwerte, Spurinfos, Prüfsummen und Eingabefingerabdrücke |
| `lehrmaterial/{formelsammlung,uebungen,musterloesungen}.pdf` | Getrennte, getaggte A4-PDFs mit zwei, einer und zwei Seiten |

Die Formelsammlung, das Übungsblatt und die Musterlösungen liegen zusätzlich als Markdown vor. Das Python-Beispiel wurde mit der gesperrten Projektumgebung ausgeführt. Die ergänzende Achsenaufgabe nutzt eine windschiefe Geometrie und prüft sowohl die beiden Fußpunkte als auch die gerichteten Winkel. Sie lässt sich ohne Film bearbeiten. [Reproduktion](README.md#19-minuten-animatic-und-prüfvideo)

## Medienprüfung der vorgelegten Datei

Der 720p-Bildrender bei 15 fps und Parallelität 2 lief lokal mit ANGLE/EGL in 20:29 min. GNU time meldete maximal 1.232.784 KiB RSS und null Swaps für den gemessenen Aufruf. Die ursprüngliche MP4 zeigte in Frame 8964 (09:57,600) einen einzelnen gekachelten Chromium-Screenshot. Das Rohbild wurde archiviert. Ein PNG aus derselben Remotion-Komposition, denselben Eingaben und genau demselben Frame wurde mit Software-ANGLE neu gerendert. FFmpeg setzte das Bild unter Beibehaltung von Farbraum und Pegel ein und kodierte den H.264-Stream in 29 s bei CRF 14. Wortanker, Framezahl und Laufzeit folgen weiter der ursprünglichen Zeitachse. Der ursprüngliche Render und die Korrektur bleiben lokal nachvollziehbar. Die Mux-Provenienz bindet das Ersatzbild, seine Frame-Nummer, das archivierte Ausgangsvideo, den Charon-Master, die SRT und die verwendeten Parameter kryptografisch an die vorgelegte Ausgabe.

`ffprobe` meldet 1.280 × 720, 15 fps, 17.100 Bilder und exakt 1.140 s. Die MP4 hat eine H.264-Bildspur und eine AAC-Tonspur. Die separate SRT lässt sich unabhängig ein- und ausblenden. Bei 13:16 und 16:46 wurde die SRT testweise mit libass zugeschaltet. Mit der geprüften Einstellung beginnt der Text in Zeile 612 beziehungsweise 652 und lässt die oberen 606 Zeilen pixelgleich. Die Hintergrundprüfung deckt die reservierten unteren 114 Zeilen aller Frames ab. Schriftgröße und Position externer Untertitel hängen vom Player und seinen Einstellungen ab.

- MP4 mit 61.735.617 Byte · SHA-256 `470deb3dd914ceac9496b80337163d9aae60078e8c189bb921886c32ec144c8a`
- SRT · SHA-256 `c71eb9a7810224a86713252faeb4574481f262954926b3c25590770568332fe9`

Die gesperrte lokale Testumgebung meldete 83 bestandene Python-Tests. Ruff, TypeScript, beide Variantenmanifeste sowie die Render-Smokes für Ton/Untertitel, Robotik und DH/CAD bestanden. Nach dem Wechsel zur adaptiven Matrixanordnung erkannte der DH-Smoke in CI irrtümlich blaues Antialiasing als Achsgeometrie. Der korrigierte Prüfer misst Matrix und Achsen in ihren jeweiligen Bildbereichen und prüft das gerenderte Board mit positiven und negativen Kontrollen.

Die vorgelegte MP4 wurde über ihre gesamte Länge fehlerfrei dekodiert. Kontrolliert wurden 95 Bilder im 12-s-Raster, beide Seiten aller 17 Szenenschnitte, die Mitte jeder Lehrszene und 98 ergänzende Full-HD-Zustände. Die Bildprüfung nach der Korrektur fand in der Untertitelzone maximal RGB 40. Der höchste Wert der Prüfung auf isolierte Bildsprünge lag danach bei 0,537 bei einer Eingriffsschwelle von 4. In allen 18 Tonfenstern betrug der gemessene Versatz gegenüber dem Charon-Master bei 8 kHz null Samples. Die niedrigste normierte Korrelation lag bei 0,999415. Die Prüfsummen sämtlicher aufgeführter Dateien wurden rückgeprüft.

Die simultanen ABB-Vergleichsmatrizen sind die dichteste Stelle der 720p-Vorschau. Für die Fachabnahme ist der Full-HD-Detailbogen besonders bei 17:18 hilfreich. Aussprache, Erklärtempo und subjektive Hörbarkeit bleiben Teil der menschlichen Hörabnahme.
