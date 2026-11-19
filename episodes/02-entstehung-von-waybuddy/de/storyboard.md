# Wie WayBuddy entstand · Storyboard der dritten Fassung

17:37 Minuten · Deutsche Originalaufnahme · Bildschirmgrafiken und Illustrationen, separate Untertiteldatei.

Die Erzählung folgt einer Gehwegfläche vom Kamerabild über die Maske bis zur akustischen Rückmeldung. Die sechs freigegebenen KI-Illustrationen verorten die Technik im Alltag. Farbflächen und Schraffuren in den gezeichneten Schemata erklären die Schritte. Alle Zeitpunkte beziehen sich auf das Originalaudio.

| Beginn | Einstellung | Aussage |
|---|---|---|
| 00:00,000 | Wie WayBuddy entstand | Orientierung auf dem Gehweg |
| 00:18,184 | Wo verläuft der Gehweg? | Eine Assistenz für Fußwege braucht den Blick auf den Boden, den Bordstein und den Raum davor. |
| 00:33,776 | Eine Forschungsfrage aus dem Alltag | Wie lassen sich Trainingsdaten für die visuelle Assistenz gewinnen? |
| 00:52,100 | Vom Straßenbild zur beschrifteten Fläche | Das Modell soll im Kamerabild erkennen, welche Bereiche zum Gehweg gehören. |
| 01:09,500 | Welche Bilder braucht die Assistenz? | Der Blick aus Fußgängerhöhe zeigt, welche Details für die Orientierung wichtig sind. |
| 01:22,800 | Was die Kamera lernen muss | Der spätere Einsatz bestimmt, welche Bilder im Training gebraucht werden. |
| 01:34,352 | Ein Gehweg kann sich verändern | Abgestellte Gegenstände und tief hängende Äste |
| 01:50,000 | Was der Langstock ertastet | An der Spitze wird ein Höhenwechsel unmittelbar spürbar. |
| 02:04,000 | Hindernisse in Kopfhöhe | Ein Ast kann über einer gut begehbaren Bodenfläche liegen. |
| 02:15,192 | Unterwegs mit einem Blindenführhund | Orientierung im Alltag |
| 02:33,836 | Die Umgebung erfassen | Die Arbeit untersucht, welche Information eine Kamera liefern kann. |
| 02:50,000 | Was ein Assistenzsystem zum Lernen braucht | Mit jedem Trainingsbild wird eine Zuordnung zwischen Bildinhalt und Klasse benötigt. |
| 03:03,000 | Wer sieht welche Details? | Fahrbahn und Fußweg aus unterschiedlichen Blickwinkeln |
| 03:21,000 | Was vom Fahrzeug aus leicht untergeht | Ein kleines Hindernis am Rand kann für den Fußweg entscheidend sein. |
| 03:40,000 | Wo endet die vorhergesagte Gehwegfläche? | Für die Auswertung zählt, wie gut die Vorhersage die tatsächliche Fläche trifft. |
| 03:58,000 | Treffen sich Vorhersage und Referenz? | Eine Überdeckung beschreibt die Maskenqualität. Sie ist keine Sicherheitsgarantie. |
| 04:13,000 | Aufnahmen aus Fußgängerhöhe | Ein spezialisierter Datensatz zeigt die Umgebung aus dem späteren Blickwinkel. |
| 04:27,000 | Ein Gehweg bei anderem Wetter | Trainingsbilder müssen Unterschiede in Licht, Sicht und Umgebung abdecken. |
| 04:42,000 | Wie kommen die Klassen ins Bild? | Von Hand jede Fläche zu markieren kostet Zeit. |
| 04:53,363 | Vom Straßenbild zum Maskenvorschlag | Die Trainingsbilder sollen weitgehend automatisch beschriftet werden. |
| 04:59,000 | Vom Bild zur Karte | Dieselbe Straßenszene bleibt für die nächsten Schritte im Bild. |
| 05:11,937 | Vom Bild zur Karte | Ein Raster macht die Ebene einzelner Pixel sichtbar. |
| 05:18,281 | Vom Bild zur Karte | Die Schraffur markiert zusammenhängende Gehwegpixel. |
| 05:21,500 | Vom Bild zur Karte | Die zweite Farbe kennzeichnet ein Hindernis auf dem Gehweg. |
| 05:35,000 | Viele Bilder, viele Einzelentscheidungen | Bei einer neuen Szene müssen die Konturen erneut festgelegt werden. |
| 05:50,000 | Vortrainierte Modelle als Ausgangspunkt | Ein Grundmodell hat bereits an vielen Beispielen Bildmerkmale gelernt. |
| 06:07,000 | Eine neue Aufgabe für vorhandenes Wissen | Die Arbeit nutzt große Modelle, um Bilder für eine spezielle Aufgabe zu beschriften. |
| 06:20,000 | SAM zeichnet eine Maske | Ein Hinweis im Bild hilft dem Modell, eine Fläche einzugrenzen. |
| 06:34,000 | Ein Rahmen als Hinweis | Der Rahmen bezeichnet den Suchbereich für die Kontur. |
| 06:46,000 | Grounding DINO sucht nach einem Begriff | Gesucht wird hier der Gehweg in der gesamten Straßenszene. |
| 06:59,715 | Zwei Modelle teilen sich die Arbeit | Das eine findet den Bereich zum Textbegriff. Das andere zeichnet die Maske. |
| 07:12,097 | Schritt 1 · Den Gehweg finden | Grounding DINO liefert einen umschließenden Rahmen. |
| 07:27,854 | Schritt 2 · Die Kontur verfeinern | SAM erhält den Rahmen als Hinweis auf die gesuchte Fläche. |
| 07:41,000 | Was beim Zuschneiden verloren geht | Ein isolierter Bildausschnitt enthält weniger Hinweise auf seine Umgebung. |
| 08:00,000 | Die Umgebung hilft beim Zuordnen | Im Gesamtbild sind Gehweg, Bordstein und Bebauung gemeinsam sichtbar. |
| 08:15,000 | Wenn die Maske über den Bordstein läuft | Zwei gezeichnete Beispiele verdeutlichen, warum Vorschläge geprüft werden. |
| 08:30,000 | Eine Person sichtet die Vorschläge | Fehlerhafte Masken werden vor dem Training ausgesondert. |
| 08:48,000 | Welche Bilder dürfen ins Training? | Geprüfte Paare aus Straßenbild und Klassenmaske bilden den Trainingsbestand. |
| 09:08,332 | Welche Arbeit übernimmt das Telefon? | Für die Nutzung unterwegs verlagert sich die Aufgabe von der Datenerstellung zur Erkennung. |
| 09:21,251 | Rechenzeit auf dem Gerät | Ein großes Modell benötigt auf dem Smartphone wertvolle Zeit und Energie. |
| 09:32,159 | Ein kleineres Modell für unterwegs | Die vorbereiteten Daten dienen zum Training spezialisierter Modelle. |
| 09:46,449 | Vier Modelle im Vergleich | Die Arbeit betrachtet U-Net, Fast-SCNN, DeepLabV3+ und BiSeNet V2. |
| 10:03,749 | Wie gut passen die Masken? | Die schraffierte Schnittfläche gehört zur Referenz und zur Vorhersage. |
| 10:15,883 | Intersection over Union | IoU = Schnittfläche / Vereinigungsfläche. |
| 10:25,979 | Aus einem Bild werden Varianten | Dieselbe Szene ist zweimal zu sehen. Rechts wurde nur die Helligkeit verändert. |
| 10:45,703 | Synthetische Trainingsbilder | Eine Bildszene lässt sich gezielt für bestimmte Bedingungen entwerfen. |
| 10:55,711 | Seltene Bedingungen ergänzen | Am gleichen Straßenabschnitt lässt sich der Einfluss von Wetter erklären. |
| 11:05,000 | Zwei Trainingsbestände im Vergleich | Im berichteten Versuch erzielten Modelle mit beiden Beständen ähnlich gute Ergebnisse. |
| 11:25,540 | Was der erweiterte Bestand enthält | Zusätzlich fließen manuelle Annotationen und Beispiele aus dem Sidewalk Semantic Dataset ein. |
| 11:43,633 | Qualität über mehrere Klassen | DeepLabV3+ wird im Podcast für seine Ergebnisse bei mehreren Klassen hervorgehoben. |
| 12:04,589 | Wie schnell läuft die Erkennung? | Im besprochenen Versuch war BiSeNet V2 tendenziell schneller. |
| 12:16,097 | Wann helfen zusätzliche Varianten? | Der Nutzen der Augmentation unterschied sich zwischen den getesteten Modellen. |
| 12:29,000 | Variation gezielt einsetzen | Die Kombination mehrerer Verfahren brachte im Versuch teils schlechtere Ergebnisse. |
| 12:50,461 | WayBuddy im Alltag | Konzept eines am Körper getragenen Smartphones |
| 13:02,425 | Die Analyse läuft auf dem Gerät | Die Kamerabilder werden lokal ausgewertet. |
| 13:14,000 | Die Hände bleiben frei | Der Brustgurt hält die Kamera in Gehrichtung. |
| 13:28,000 | Was die Kamera erkennen soll | Das mobile Modell unterscheidet Gehweg und Hindernisse im Bild. |
| 13:40,000 | Richtung hören | Der linke oder rechte Kanal übermittelt die Richtung des Korrekturhinweises. |
| 13:52,000 | Wie dringend ist die Korrektur? | Im Konzept signalisiert die Lautstärke das Ausmaß der Abweichung. |
| 14:06,000 | Bilder im Trainingsmodus sammeln | Die App kann Bilder und erkannte Masken lokal ablegen. |
| 14:21,000 | Eine Szene und ihre Vorhersage | Solche Bildpaare können für die weitere Entwicklung ausgewertet werden. |
| 14:36,337 | Eine Oberfläche für den Screenreader | Sprachausgabe und Kontraste sind Teil des Bedienkonzepts. |
| 14:51,000 | Wie lange braucht ein Kamerabild? | Die Verarbeitungsgeschwindigkeit hängt vom eingesetzten Modell ab. |
| 15:07,000 | Vom Kamerabild zum hörbaren Hinweis | Bildverarbeitung und Rückmeldung haben unterschiedliche Taktungen. |
| 15:23,000 | Vom Textbegriff zum Trainingsmaterial | Die Forschungsarbeit verbindet Objektsuche und Maskenerzeugung. |
| 15:38,000 | Vom Datensatz zum Prototyp | Ein spezialisiertes Modell bringt die Erkennung auf das Smartphone. |
| 15:51,000 | Wie robust ist die Wegführung? | Auch bei brauchbaren Masken bleibt die Berechnung eines geeigneten Wegs eine eigene Aufgabe. |
| 16:09,000 | Wenn ein Hinweis in die falsche Richtung führt | Die Abzweigung zur Fahrbahn zeigt ein mögliches Fehlerszenario. |
| 16:24,643 | Ein geplanter Test mit Nutzenden | Wie verständlich sind die Hinweise auf einem echten Weg? |
| 16:47,392 | Mehr Vielfalt in den Trainingsdaten | Weitere Städte, Jahreszeiten und Wetterbedingungen erweitern die Bildsammlung. |
| 16:52,455 | Was weitere Sensoren beitragen könnten | Zusätzliche Tiefeninformation ist eine im Gespräch genannte Forschungsrichtung. |
| 16:56,897 | Welche Szenen fehlen im Training? | Als weitere Forschungsrichtung nennt die Folge verbesserte synthetische Trainingsbilder. |
| 17:10,000 | Könnte man eine Richtung auch fühlen? | Haptische Signale sind hier ein Ausblick auf mögliche Rückmeldungen. |
| 17:24,000 | Wer kann die Assistenz im Alltag nutzen? | Kosten und Bedienbarkeit entscheiden mit über den Zugang. |

Audioquelle und Zeitbasis: KreutzM/owli-ai-landing, public/podcasts/de/02-entstehung-von-waybuddy.mp3, Git-Blob 9c004ffd85e7c71f34730367a99557c2646f8b58. Die Vektorgrafiken sind didaktische Schemata. Herkunft und Freigabe der generierten Bilder stehen im bildprotokoll.md.

## Lokale Vorschau

~~~bash
uv run --locked owli prepare episodes/02-entstehung-von-waybuddy/de/episode.json
cd video
npm run dev -- --props=../data/manifests/02-entstehung-von-waybuddy-de.json
~~~
