# Arbeitsabstand · Millimeter war gestern

Die 3D-Messzelle zeigt 220 mm vom Laseraustritt zur oberen Werkstückfläche und 265 mm zur unteren Fläche. Die Schräge überbrückt 45 mm auf einem 175 mm breiten Werkstück. Der Messtisch ist höher und quer zur Scanrichtung um 9 mm versetzt. Der Versatz zentriert das Profil während der Roboterfahrt. Die Nahaufnahme zeigt Scanner, freien Raum und Lichtschnitt gleichzeitig.

Der Modell-Export prüft die Schnittpunkte der Laserebene mit dem Werkstück bei jedem Schritt der Animation. Die Profilbreite im Modell folgt einer linearen Näherung des veröffentlichten Messfelds. Bei der Prüfung des exportierten GLB blieben mindestens rund 8 mm Abstand zur seitlichen Messfeldgrenze. Die Maßangaben beziehen sich auf die visualisierte Messzelle. Die Dissertation nutzt den Lichtschnittscanner in Abb. 12 als Beispiel für die Pose-Erfassung. [wenglor MLWL222](https://www.wenglor.com/de/Machine-Vision/2D-3D-Sensoren/MLWL/2D-3D-Profilsensor/p/MLWL222) · [Messfeld, Abb. 14](https://www.wenglor.com/medias/MLSL-MLWL.pdf?attachment=true&context=bWFzdGVyfHJvb3R8OTE3NjI5N3xhcHBsaWNhdGlvbi9wZGZ8aGI2L2hlNi85MTc5NDg1OTI5NTAyLnBkZnxhM2MwZWFmNzUwMmI5OWE4MDFhOTM1ZjZhYjQwMWYxYTUxNzZlYmEyYmRlMzk2OTRmODdiM2IwNTQ2OTUxZDc4#page=26)

## Lokaler Export

Die Ausgangsdateien und die Chromium-Einstellung folgen der [vorigen Fassung](../messgeometrie/messgeometrie.md).

```bash
REMOTION_BROWSER_EXECUTABLE=/usr/local/bin/chromium node episodes/kreutzer-dissertation/de/modelle.mjs --arbeitsabstand
python3 episodes/kreutzer-dissertation/de/varianten/messgeometrie/messgeometrie.py --arbeitsabstand
uv run --locked owli validate episodes/kreutzer-dissertation/de/varianten/arbeitsabstand/episode.json
uv run --locked owli prepare episodes/kreutzer-dissertation/de/varianten/arbeitsabstand/episode.json
node episodes/kreutzer-dissertation/de/folge-rendern.mjs --arbeitsabstand --stichproben
node episodes/kreutzer-dissertation/de/folge-rendern.mjs --arbeitsabstand
```

Die MP4 liegt unter `data/renders/kreutzer-dissertation/Millimeter-war-gestern-DE-Arbeitsabstand.mp4`. Die gleichnamige separate SRT übernimmt die freigegebenen Untertitel der vorigen Fassung bytegenau.

Der Export hat eine H.264-Videospur mit 1920 × 1080 bei 30 fps und eine AAC-Tonspur. Laufzeit und Ton stimmen mit der vorigen Fassung überein. Die Stichproben aus dem fertigen Video bestätigen den neuen Bildausschnitt der Messzelle. Der technische Vergleich hat 227 Einzelbilder einschließlich aller 87 Szenengrenzen geprüft. Die Ergebnisse stehen in `pruefergebnisse-arbeitsabstand.json`.
