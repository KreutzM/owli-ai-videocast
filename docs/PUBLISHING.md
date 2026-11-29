# Owli-AI Videocasts: Veröffentlichung

Ein Kanal, zwei sprachspezifische Podcast-Playlists (Owli-AI Videocasts – Deutsch / English). Weitere Projekt-Playlists bei Bedarf. DE und EN sind eigenständige Videos, keine synchronen Tonspuren. Owli-AI ist Dachmarke; Projekt- und Förderbranding werden pro Fassung freigegeben.

## Erste sechs Veröffentlichungen

In jedem Sprachverzeichnis liegt eine publishing.json als redaktioneller Entwurf. Der relative manifest-Pfad wählt die konkrete Fassung, id/language/variant müssen übereinstimmen. Die Auswahl der DE-Varianten 3d-branding und zweitfassung-branding ist ein Vorschlag, keine Freigabe. Way-Buddy DE verweist auf das vorhandene ungebrandete Manifest. Die EN-Fassungen haben eigene Varianten und Zeitachsen.

Die Kapitel sind redaktionell ausgewählte Szenen, nicht alle Schnitte. Zeitmarken werden aus den jeweiligen Szenen plus auf volle 30-fps-Frames gerundetem Vorspann abgeleitet. Final im Player prüfen.

## Lokales Paket

Vom Repository-Stamm (Pfade zu den **tatsächlich freigegebenen** lokalen Dateien einsetzen):

~~~bash
uv run owli publish-prepare episodes/02-entstehung-von-waybuddy/en/publishing.json \
  --video data/renders/waybuddy-en-v3/folge/WayBuddy-EN-v3.mp4 \
  --subtitles data/captions/waybuddy-en-v3-youtube.srt \
  --thumbnail data/thumbnails/waybuddy-en.png \
  --output data/publishing/waybuddy-en-v3
~~~

FFprobe muss verfügbar sein. Das Thumbnail wird als vorhandene PNG/JPEG-Datei übergeben; es wird nicht generiert. Empfohlen: 16:9, große kontrastreiche Titel, Owli-AI als Dachmarke, sprachspezifischer Text und eindeutige Illustration. Keine irreführenden Produktdarstellungen. Automatisierte Remotion-Thumbnail-Komposition ist eine spätere Erweiterung.

Das Paket enthält MP4, SRT, Thumbnail, description.txt (inklusive Kapitel und Hashtags), chapters.txt, youtube.json, transcript.html (Untertiteltranskript, keine vollständige Audiodeskription), release-checklist.md und SHA-256-Prüfsummen. Keine bestehende Ausgabe wird überschrieben. Die lokale Prüfung erkennt Dauerabweichungen, ungültige Kapitel und grundlegende SRT-Fehler; sie beweist nicht, dass Medien fachlich korrekt oder die richtigen Dateien sind. Das Paket bleibt Entwurf, privacyStatus ist private. Keine Netzwerkzugriffe.

## Freigabe und Upload

- Pro Projekt die Originalquellen und später die URL der anderen Sprachfassung ergänzen; keine internen Repo-Links veröffentlichen.
- Tatsächlich verwendete Fördertafeln und gesprochene Förderhinweise kontrollieren. AHRUS/Way-Buddy können nicht allein durch Metadaten korrigiert werden, wenn der Film irreführende IncluLearn.ai-Förderangaben enthält. Gegebenenfalls neuen Export freigeben. Bei IncluLearn.ai aktuelle THM/EFRE-Vorgaben und beide assoziierten Partner prüfen.
- Die SRT muss auch etwaige Förder-Narration enthalten; die automatisch vorbereitete SRT kann diese auslassen. Hörkontrolle und Prüfung der visuellen Zusatzinformation, ggf. beschreibendes Transkript.
- Rechte und Herkunft aller Materialien, KI-Kennzeichnung im YouTube-Dialog, Thumbnail, Links, Kapitel prüfen. Keine automatisierte Entscheidung über die Kennzeichnung.
- Zunächst privat hochladen, Plattformprüfungen abwarten, Untertitel und Player prüfen; danach ausdrücklich öffentlich freigeben. Kategorie Wissenschaft & Technik, allgemeine Zielgruppe (nicht speziell für Kinder), Einbetten erlauben, moderierte Kommentare.
- Veröffentlichung in beiden Sprach-Playlists und später ggf. Projekt-Playlists; gegenseitige Sprachlinks nach Upload nachtragen. URLs, Freigaben, Commit und Prüfsummen für die Dokumentation festhalten.

Automatischer Upload, Kanaländerungen, verbindliche Förderfreigabe, neue Renderings und finale Medienprüfung gehören nicht zu diesem PR.
