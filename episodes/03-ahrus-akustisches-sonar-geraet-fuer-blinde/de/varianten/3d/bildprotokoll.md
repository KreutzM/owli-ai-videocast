# Bildprotokoll · AHRUS in 3D

Die zehn Modelle und ihre Bewegungen sind redaktionelle Eigenzeichnungen. Die Bildtafel zeigt Standbilder aus der Remotion-Komposition. Das Originalfoto des Prototyps führt weiterhin zum realen Array. Die anschließende Modellansicht hebt dessen 19 Elemente hervor. Die zehn Motive und das Storyboard (Stand b63f627) wurden am 27. November 2026 im Chat freigegeben.

| Motiv | Fachliche Grundlage und Darstellung |
|---|---|
| Durchgang | Räumliches Alltagsbeispiel für die Passage über passive Ortung. Grundriss und Proportionen sind frei gestaltet. |
| Echo und Reflexion | Hinweg durchgezogen, Rückweg gestrichelt. Bei Drehung der glatten Wand um einen Winkel dreht sich der reflektierte Strahl um den doppelten Winkel. Bewegung und Laufzeit sind zur Erklärung verlangsamt. |
| Streuung | Wenige ausgewählte Streuwege veranschaulichen die Wirkung der Rauheit relativ zur Wellenlänge. Die Pfeillängen codieren keine Intensität. Abschnitt 8 des Papers. |
| Array | 19 schematische Piezo-Elemente nach Abschnitt 5 und dem Detail der Abb. 3. Gehäusemaße und Einzelelemente sind idealisiert. |
| Scan | Der Fächer um die Strahlachse hat 5° vollen Öffnungswinkel. Der Schwenk vor Busch und Wand zeigt, wie verschiedene Ziele in den erfassten Bereich kommen. Abschnitte 5, 6 und 8. |
| Kopf, Brust und Hand | Drei schematische Senderpositionen nach Abschnitt 6. Der türkise Strich kennzeichnet die Zeigerichtung. |
| Triangulation | Zwei Peilpositionen mit gemeinsamem Ziel. Die Basislinie steht für den seitlichen Versatz beim Ausstrecken des Arms. Abschnitt 6. |

[Originalpublikation](https://owli-ai.com/papers/AHRUS_HCII_final.pdf) · [Originalmaterial und Prompts der übernommenen Motive](../../bildprotokoll.md)

## Lokal reproduzieren

Aus dem Repository-Stamm mit installiertem Node.js und dem gesperrten Videopaket:

~~~bash
npm --prefix video ci
node episodes/03-ahrus-akustisches-sonar-geraet-fuer-blinde/de/varianten/3d/modelle.mjs
uv run --locked owli prepare episodes/03-ahrus-akustisches-sonar-geraet-fuer-blinde/de/varianten/3d/episode.json
~~~

Der Generator schreibt die animierten GLB-Dateien nach `data/scene-assets/ahrus/`. Remotion übernimmt Kamera und Animationsspuren aus den GLBs. Die Zeit wird für jedes Bild aus der lokalen Szenenzeit berechnet. Die Standbilder wurden mit dem WebGLRenderer und Chromiums Software-WebGL (`--gl=swangle`) erzeugt. Der Ausgabe-Slug endet auf `.3d`.
