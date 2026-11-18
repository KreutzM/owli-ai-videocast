# Wie WayBuddy entstand

Deutsche Folge 02 · 17:37,123 · Storyboard fachlich freigegeben

Der Wortlaut des automatischen Transkripts ist redaktionell freigegeben. Die Zeitmarken unten beziehen sich auf die Originalaufnahme. Jede Szene läuft bis zum Beginn der nächsten. Die Untertitel und ihre Lesbarkeit werden in der Vorschau geprüft.

| Beginn | Thema | Vorgesehene Darstellung |
|---|---|---|
| 00:00,000 | Kann eine Handykamera bei der Orientierung auf Gehwegen helfen? | Titelkarte mit der Leitfrage. Beim Übergang zur Bachelorarbeit erscheint der Hinweis „Forschungsprototyp“. |
| 01:34,352 | Hindernisse im Alltag | Eine Seitenansicht zeigt einen Gehweg mit abgestelltem Fahrrad und tief hängendem Ast. Beide sind direkt beschriftet. |
| 03:00,420 | Warum die Kameraperspektive zählt | Zwei schematische Ansichten derselben Bordsteinkante aus Fahrzeug- und Fußgängerperspektive. Die Ausschnitte verdeutlichen, welche Details im jeweiligen Bild liegen. |
| 04:44,582 | Was semantische Segmentierung bedeutet | Eine vereinfachte Gehwegszene geht in ein Pixelraster über. Beschriftete Muster kennzeichnen Gehweg, Gebäude und Hindernis. |
| 05:49,477 | Wie aus einem Bild eine Trainingsmaske wird | Dasselbe Fahrrad bleibt im Bild. Beim besprochenen Arbeitsschritt markiert Grounding DINO es anhand eines Textbegriffs mit einem Rechteck. SAM erzeugt daraus eine Maske entlang seiner Kontur. Die Darstellung trägt die Kennzeichnung „Schema“. |
| 08:52,404 | Von Trainingsdaten zum mobilen Modell | Zwei beschriftete Stationen trennen die Datenerstellung vom Einsatz. Die erzeugten Masken dienen als Trainingsmaterial. Auf dem Smartphone verarbeitet ein spezialisiertes Modell neue Bilder. |
| 09:57,783 | Wie die Masken bewertet werden | Zwei schraffierte Flächen stellen Vorhersage und Referenz dar. Erst erscheint die Schnittfläche, dann die Vereinigungsfläche. Einblendung: „IoU = Schnittfläche / Vereinigungsfläche“. |
| 11:03,817 | Was der Modellvergleich untersucht | Eine Kapitelkarte führt durch die drei Fragen des Gesprächs: Wie gut passen die Masken? Wie schnell arbeitet das Modell? Wann helfen zusätzliche Trainingsbilder? |
| 12:50,461 | Wie WayBuddy Rückmeldung gibt | Ein Funktionsschema verbindet Kamera am Brustgurt, lokale Bildauswertung und Kopfhörer. Während der Erklärung erscheinen „links“ und „rechts“ am jeweiligen Hörer. Das Schema beschreibt den Prototyp. |
| 14:36,337 | Bedienbarkeit und Reaktionszeit | Eine Zeitleiste unterscheidet Bildaufnahme, Verarbeitung und akustische Rückmeldung. Begleittext nennt Screenreader und kontrastreiche Bedienung. |
| 15:50,660 | Was vor einem Alltagseinsatz zu prüfen ist | Schlusskarte mit drei Prüffragen: Wie zuverlässig ist die Wegführung? Was geschieht bei einem Fehler? Wie erleben blinde und sehbehinderte Menschen die Rückmeldung im Alltag? |
| 17:37,123 | Ende | Ausblende mit dem Ende der Aufnahme. |

Die Diagramme sind redaktionell erstellte SVG-Schemata auf Basis der freigegebenen Szenen. Für exakte Messwerte, Ranglisten oder eine originalgetreue App-Ansicht wäre die zugrunde liegende Arbeit beziehungsweise freigegebenes Originalmaterial erforderlich. Die aktuelle Fassung verwendet qualitative Darstellungen. Insbesondere beschreibt IoU die Überdeckung der Masken und liefert für sich allein keine Aussage zur Sicherheit der Wegführung.

Audioquelle: KreutzM/owli-ai-landing, public/podcasts/de/02-entstehung-von-waybuddy.mp3, Git-Blob 9c004ffd85e7c71f34730367a99557c2646f8b58.

## Freigegebene Illustrationen und Einblendungen

Die fünf KI-Illustrationen führen in die Baustellenszene, die Hindernisse im Alltag, den Perspektivwechsel, das Tragekonzept und die Planung eines möglichen Nutzertests ein. Die letzte Illustration setzt bei 16:24,643 mit der Frage nach den nächsten Schritten ein. Die Kennzeichnung erscheint im Bild. Prompt und Bildfreigabe stehen im bildprotokoll.md.

Das Pixelraster zeigt die Klassen schrittweise. Beim Modellvergleich kommen die Themen Laufzeit und Trainingsdaten bei ihren Stichworten hinzu.

## Vorschau prüfen

Im Repository-Stamm das freigegebene Episodenmanifest vorbereiten:

~~~bash
uv run --locked owli prepare episodes/02-entstehung-von-waybuddy/de/episode.json
cd video
npm run dev -- --props=../data/manifests/02-entstehung-von-waybuddy-de.json
~~~

Remotion Studio öffnet die vollständige Folge in der Komposition OwliPodcast. Der kurze Prüfausschnitt beginnt bei 07:25,500 und zeigt den Übergang vom Rechteck zur Maske. Er lässt sich aus dem Verzeichnis video rendern:

~~~bash
npx --no-install remotion render src/index.ts OwliPodcast ../data/renders/waybuddy-review.mp4 --props=../data/manifests/02-entstehung-von-waybuddy-de.json --frames=13365-13514 --codec=h264 --audio-codec=aac --concurrency=2
~~~

Für einen frischen Checkout werden zwei lokale Eingaben benötigt. Die MP3 unter data/audio/02-entstehung-von-waybuddy.mp3 stammt aus dem oben angegebenen Git-Blob. Das geprüfte WhisperX-JSON unter data/alignment/02-entstehung-von-waybuddy-de/02-entstehung-von-waybuddy.json aus dem Medienbestand übernehmen. prepare prüft dessen SHA-256 gegen episode.json und erzeugt daraus die Untertitel und SRT. Beide Eingaben liegen auf dem vorbereiteten Arbeitsplatz.
