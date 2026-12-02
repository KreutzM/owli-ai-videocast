# Demonstrator · Regie und Technik

Geplant sind 75 Sekunden in 1920 × 1080 bei 30 fps. Die Zeiten sind vorläufige Regieanker. Der neue 20-s-Clip erprobt das animierte Skalarprodukt. Die bestehende 15-s-CAD-Referenz erprobt die gemeinsame Bewegung von Modell und rechnerischer TCP-Matrix.

| Zeit | Sequenz | Kopplung und Abnahme |
| --- | --- | --- |
| 00:00–00:15 | Punkt und freie Richtung | Ein Frame und dieselbe T-Matrix. Drehanteil zuerst, Translation aus w ableiten. Die Zeile des Matrixprodukts, der gerichtete Pfeil und die sichtbare Ergebnisspalte verwenden dieselbe numerische Transformation. Für w=0 bleibt die Richtung von t unbeeinflusst. |
| 00:15–00:35 | Klassischer DH-Frame und Faktoren | Bei der windschiefen Konstruktion veränderliche Kandidatenpunkte auf beiden Geraden bis zu den beiden Fußpunkten. Anschließend die vier Operationen des zweiten Zahlenbeispiels mit eigenen Blickrichtungen und einem durchgehenden Produkt. Rotationsbögen, Normale und Fußpunkte mit stabilen Referenzen kennzeichnen. Sichtprüfung besonders vom positiven x-Achsenende beim Rx-Schritt. |
| 00:35–00:55 | 2R-Rechnung | Die animierten Zellenpaare führen zu (2,4) der Produktmatrix. Danach dasselbe Ergebnis in der gemeinsamen, von den Gelenkwinkeln abgeleiteten 2R-Geometrie zeigen. Zeile, Spalte, Summanden und Zielzelle halten ihre Position im jeweiligen Lehrschritt. |
| 00:55–01:15 | ABB IRB 2400 | Gleicher Szenentakt für CAD-Animation und TCP-Board. A₁ und z₀ mit Akzent, Unterstrich und eigenem Label. Durchgehende Fahrt vom Nullwinkel bis +90°, deutlicher Zielhalt. Frame, Sockel und Werkzeug müssen auch während der Bewegung sichtbar bleiben. |

## Umsetzung auf dem Bestand

- Matrixdarstellung, 2R-Projektionen, Transformationsprodukt, GLB-Exporter und Framing-Pfad aus dem vorhandenen Renderer verwenden. Der Pilot ergänzt den generischen MathBoard-Vertrag um einen ausgewählten numerischen Zeile-mal-Spalte-Schritt und seine Zeitanker.
- Numerische Operanden und Keyframes werden in Python vorbereitet. Der Renderer wertet analytische Zwischenwinkel und lineare Wege aus. Keine Matrixelemente als Rotation interpolieren. Für die CAD-Spur GLB-Keyframes, Python-FK und Three.js-Auswertung auf der gemeinsamen Uhr vergleichen.
- Den 75-s-Render in einer eigenen Variante mit Hash-gebundenen Manifesten, Geometrie, Quellen und Werkzeugversionen erstellen. Der Produktpilot nutzt bereits `render_provenance.py`. Sein Nachweis gilt für die separate Studienvariante.
- Der Zweig basiert auf dem gemergten PR #53. Optional kann der bestehende explizite Remotion-Schalter `--gl=angle-egl` nach lokalem Hardwarecheck für die 3D-Abschnitte eingesetzt werden. Die Baseline und der 2R-Pilot liefen mit `swangle`. [GPU-Konfiguration in PR #54](https://github.com/KreutzM/owli-ai-videocast/pull/54)

## Review

Sichtproben vor, während und nach jeder Bewegung aus dem tatsächlich dekodierten Demonstrator entnehmen. Zusätzlich alle vier DH-Endzustände, den 2R-Zielwert und CAD-Zwischenposen in 1080p und 720p prüfen. Untertitelzone, Pflichtlabels, Größenverhältnisse und Bewegungslesbarkeit über den gesamten Clip prüfen. Laufzeit, Bildanzahl, Renderdauer, Prüfsummen und bekannte Grenzen dokumentieren. Freigabe B vor der vollständigen Szenenproduktion.
