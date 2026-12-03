# Fachprüfung · Phase A

Basis ist der gemergte PR #53 bei `6a406718280b1c248d4e325ce72086ebf53718ff`. Geprüft wurden die numerische Grundlage, der neue Sprechertext und seine geplanten Bildanker. Der Auftraggeber hat Sprechertext, Timing und Storyboard am 2. Dezember 2026 freigegeben.

## Wissenschaftliche Nachrechnung

| Abschnitt | Tatsächlich abgeglichenes Ergebnis |
| --- | --- |
| Bezugssysteme und Rotation | Spaltenvektoren, rechtshändige Triaden, Orthonormalität und det R=+1. Rz(90°) bildet +x auf +y und +y auf −x ab. Bei passiver Rechnung bleibt p ortsfest. |
| Homogene Abbildung | T₀,₁=Tx(1 m) Rz(90°). Punkt (1;0;0;1)ᵀ → (1;1;0;1)ᵀ. Freie Richtung (1;0;0;0)ᵀ → (0;1;0;0)ᵀ. Rückweg mit Rᵀ und −Rᵀt. Rz·Tx und Tx·Rz haben verschiedene Ursprungslagen. |
| Klassische DH-Frames | Vier Baseline-Fälle mit Normalenfußpunkten und gerichteten Achsen, einschließlich Negativprüfungen. Für das gesprochene windschiefe Beispiel die Zeile (0°, 0,38 m, 0,65 m, +60°) aus Pᵢ und Oᵢ, der Normalenrichtung und der gerichteten Achsdrehung kontrolliert. Für gegenläufige parallele Achsen ergibt sich α=π bei unveränderter Normalenrichtung. |
| Geschlossene DH-Matrix | Faktorprodukt Rz(θ)·Tz(d)·Tx(a)·Rx(α) mit geschlossener Matrix geprüft. Teilprodukte beschreiben lokalen Frame-Aufbau durch Rechtsmultiplikation. R-Gelenk verwendet Winkeloffset, P-Gelenk Wegoffset. |
| 2R | A₁A₂ gegen direkte trigonometrische Projektion und explizite Sollmatrix. TCP=(√3/2;1,2;0) m, Orientierung +90° um z. Element (2,4) ergibt aus den ungerundeten Operanden 0,175+0,525+0+0,500=1,200 m. |
| ABB | Vollständige DH- und URDF-TCP-Matrizen aller drei Posen stimmen bis 4,90 · 10⁻¹² in der größten absoluten Elementdifferenz überein. Das ist ein gemischter Vergleich von Rotationsanteilen und Positionen in Metern. Nullpose (1,060;0;1,455) m, A1=90° (0;1,060;1,455) m, dritte Pose (0,790983;0,227409;1,101812) m. |
| ABB-Zwischenzustände | 25 Winkel einschließlich Zwischenpunkten auf der A1-Spur gegen die URDF-Kette gerechnet. Im GLB-Export drei vollständige Three.js-TCP-Matrizen abgeglichen. Der CAD-Plan prüft Gelenk- und Geschwindigkeitsgrenzen für Keyframes 0/4/8 s. Ein zweiter Export ergab denselben GLB. |
| ABB-Zeilen und Werkzeug | Alle sechs gerichteten Gelenkachsen im Bestandstest geprüft; Regie für Zeile 1 und 2 aus den Modellachsen und Nullrichtungen entwickelt. T₆,tool0=Rz(π) und T_tool0,TCP=Tz(0,12 m) sind getrennt gegen die URDF geprüft. Der TCP-Offset gehört zum Lehrwerkzeug. |
| Lehrmaterial | `python-beispiel.py` lief lokal. Neue windschiefe Aufgabe unabhängig über zwei kartesische Triaden und über das DH-Faktorprodukt nachgerechnet. θ=−90°, d=−0,2 m, a=+0,4 m, α=−90°. |

Die Modellvergleiche stützen die Vorwärtskinematik des versionierten Lehrmodells. Sie liefern keine Aussage über reale Robotergenauigkeit, Dynamik oder Sicherheit. Die 25 Zwischenproben und der GLB-Export beziehen sich auf die einachsige Referenzbewegung. Die übrigen vollständig animierten Spuren kommen nach der Demonstratorabnahme zur Prüfung.

## Redaktion und Timing

Sprechertext, Storyboard und Baseline-Manifest stimmen in allen 18 Szenengrenzen überein. Geprüft wurden die wörtlichen Anker, ihre Reihenfolge und ihre Zuordnung zur jeweiligen Szene. Der Text enthält 1.970 gesprochene Wörter nach Leerzeichenzählung. Bei einem Planwert von 140 Wörtern pro Minute ergibt das rund 14:04 min Sprecherzeit und 4:56 min für Sprechpausen, stumme Rechenschritte, Bewegungen und Lesepausen. Die Reserve reicht je Szene von etwa 4 bis 35 s. Beim Quiz sind zweimal acht Sekunden explizite Denkzeit vorgesehen. Vor dem 2R-Ergebnis sind sechs Sekunden vorgesehen. Zahlen, Formeln und Pausen werden beim tatsächlichen Charon-Timing nachgemessen.

## Referenzen

- Lynch und Park, *Modern Robotics*, §§ 3.2.1 und 3.3.1. [Rotationsmatrizen](https://modernrobotics.northwestern.edu/nu-gm-book-resource/3-2-1-rotation-matrices-part-1-of-2/) · [Homogene Transformationsmatrizen](https://modernrobotics.northwestern.edu/nu-gm-book-resource/3-3-1-homogeneous-transformation-matrices/)
- Spong, Vidyasagar und Hutchinson, *Forward Kinematics*, klassische DH-Faktorisierung und geometrische Frame-Wahl. [Lehrbuchauszug](https://www.cs.columbia.edu/~allen/F19/NOTES/forwardspong.pdf)
- ABB IRB 2400, versionierter ROS-Industrial-Modellstand und Lizenz. [Modellquelle](../../../assets/models/abb-irb2400/README.md)

## Offene Prüfungen

- [x] Menschliche Freigabe des Fachtextes, Timings und Storyboards (A).
- [x] Freigegebener Demonstrator mit bewegter Normalenkonstruktion, DH-Teilprodukten und 2R/CAD-Kopplung. Sichtprüfung in 1080p und 720p sowie tatsächliche Zwischenframes (B).
- [x] Freigabe C der vollständigen Vorschau mit drei gezielten Restkorrekturen und Auftrag zum Full-HD-Export. [Visuelle Endprüfung](final-visual-review.md)
- [x] Schlussabnahme D der geprüften Full-HD-MP4 mit Google Charon und separater SRT erteilt. [Freigabe und Master](final-visual-review.md#freigegebener-hauptfilm)

## Mathematische Prüfung des Demonstrators

- Der JavaScript-Abgleich ruft dieselbe Auswertung wie die Remotion-Komponente auf. 225 Zustände wurden anhand unabhängiger Formeln geprüft. Darunter sind 25 Zustände je Elementarbewegung oder Fußpunktkonstruktion, jeweils einschließlich Anfang und Ende.
- Für Punkt und Richtung wurden der gesamte Rotationsblock, die homogene Zeile und beide Ergebnisvektoren geprüft. Nach der Translation lautet das Ergebnis für den Punkt (1;1;0;1)ᵀ und für die freie Richtung (0;1;0;0)ᵀ.
- Die bewegten Kandidaten bleiben auf ihren windschiefen Achsgeraden. Das Schema- und Semantikmodell verwirft falsch versetzte Fußpunkte, degenerierte Achsen und eine Normale, die am Ziel schräg auf einer Achse steht. Die Zieldistanz beträgt 0,65 m.
- Die vier analytischen Zwischenprodukte wurden gegen die klassische DH-Matrix mit θ=35°, d=0,38 m, a=0,65 m und α=65° geprüft. Jeweils nur der aktive Parameter ändert sich. Der Rx-Schritt lässt die Translationsspalte und die Richtung von xᵢ unverändert.
- Die 2R-Dynamik wurde gegen die unabhängige trigonometrische Projektion für festes q₁=30° geprüft. Die Zielzelle y=1,2 m stimmt mit dem Skalarprodukt überein. Alle angezeigten Rundungen erfolgen nach der Rechnung.
- Am exportierten GLB wurden die sechs Gelenkspuren bei allen 600 ABB-Bildzeiten gegen die Matrixuhr geprüft. A1 bewegt sich in acht Sekunden von 0° auf 90°. Die maximale Geschwindigkeit beträgt 11,25°/s, die URDF erlaubt rund 150°/s. A2 bis A6 bleiben auf null. Der Prüfer liest die Float32-Zeiten und Quaternionen aus dem GLB. Die drei vollständigen TCP-Posen werden zusätzlich beim Export gegen die Three.js-Modellhierarchie geprüft. Der Demonstrator spricht damit über die Modellkinematik.
