# Sprechertext – redaktioneller Entwurf, nicht aufgenommen

**Hinweis:** Die Abschnitte entsprechen den Szenen-IDs und sind keine Untertitel. Pausen für Animationen und Formeln beim Einsprechen festlegen. Der Text ist ein inhaltlicher Entwurf; erst nach Animatic-Sichtung und fachlicher Freigabe auf das tatsächliche Zeitbudget ausarbeiten.

## intro
Ein Industrieroboter soll ein Werkstück von einer Station zu einer anderen bewegen und dabei seine Orientierung verändern. Von außen erscheint die Bewegung selbstverständlich. Im Inneren muss die Steuerung jedoch eine präzise räumliche Aufgabe in die Bewegung von sechs Antrieben übersetzen. An diesem virtuellen ABB IRB 2400 verfolgen wir diesen Weg. Das Modell dient dazu, geometrische Zusammenhänge zu erklären. Es ist keine Simulation einer sicherheitsgeprüften Fertigungszelle.

## axes
Der Roboter besteht aus einer Basis, mehreren starren Gliedern und sechs Drehgelenken. Wir betrachten zunächst jedes Gelenk einzeln. Achse eins dreht den gesamten Aufbau um die Basis. Achse zwei verändert die Schulterstellung. Achse drei bewegt den Ellbogen. Die letzten drei Achsen verändern vor allem die Orientierung des Werkzeugflansches: Drehung des Unterarms, Neigung des Handgelenks und Drehung des Flansches. Die türkise Markierung zeigt jeweils die räumliche Drehachse. Wenn sich ein Gelenk bewegt, ändern sich auch die Positionen aller nachfolgenden Glieder. Das ist der entscheidende Unterschied zu sechs unabhängigen kartesischen Schlitten. Die sechs Gelenkwinkel bilden gemeinsam einen Vektor q.

## chain
Für die geometrische Beschreibung müssen wir nicht jede Schraube und jede Oberfläche des Roboters kennen. Wir ersetzen die Mechanik durch eine serielle kinematische Kette. Jedes Glied besitzt eine feste Geometrie, jedes Drehgelenk eine Achse und einen Winkel. Die Anordnung der Gelenke bestimmt, wie sich die Bewegung entlang der Kette fortsetzt. Die Modellierung trennt also zwei Aufgaben: die geometrische Berechnung der Bewegung und ihre anschauliche Darstellung mit CAD-Netzen.

## frames
Um Positionen und Richtungen eindeutig anzugeben, benötigen wir Bezugssysteme. Das Weltkoordinatensystem beschreibt die Umgebung. Das Basiskoordinatensystem ist am Roboter befestigt. Die Gelenk- und Gliedkoordinatensysteme bewegen sich mit der Mechanik. Am Werkzeug befindet sich ein weiteres Bezugssystem. Eine Transformation beschreibt, wie die Koordinaten eines Punktes von einem System in ein anderes umgerechnet werden. In diesem Video arbeiten wir mit rechtshändigen Koordinatensystemen und Spaltenvektoren. Die dreidimensionalen Achsen werden als Pfeile gezeigt. In der Modellrechnung verwenden wir Meter und Radiant.

## tcp
Der Tool Center Point, kurz TCP, ist der Bezugspunkt des eingesetzten Werkzeugs. Beim Greifer könnte er zwischen den Greifbacken liegen; bei einem Schweißwerkzeug an einer definierten Stelle relativ zur Spitze. In unserem Modell verwenden wir einen beispielhaften Abstand von zwölf Zentimetern zum tool0-Koordinatensystem. Position und Orientierung sind nicht dasselbe. Hier ändern wir die Orientierung des Werkzeugs, während der TCP annähernd am gleichen Ort bleibt. Die Pose lässt sich als homogene Vier-mal-vier-Matrix darstellen: oben links die Rotationsmatrix, oben rechts der Positionsvektor, unten die Zeile null, null, null, eins.

## workspace
Wenn wir alle zulässigen Gelenkwinkel variieren, erhalten wir viele verschiedene TCP-Positionen. Jeder Punkt in der Wolke ist das Ergebnis einer Vorwärtskinematik für einen gezogenen Gelenkvektor. So erkennen wir die räumliche Ausdehnung des erreichbaren Arbeitsraums. Die Wolke ist eine Stichprobe und keine exakte Grenzfläche. Eine endliche Anzahl von Punkten beweist nicht, dass die Zwischenräume unerreichbar sind. Außerdem enthält diese Rechnung keine Hindernisse und keine Prüfung möglicher Selbstkollisionen.

## limits
Ein Gelenk besitzt in unserem URDF-Modell eine untere und obere Winkelgrenze. Nicht jede theoretisch denkbare Bewegung ist mechanisch zulässig. Selbst wenn ein Punkt erreichbar ist, kann eine gewünschte Werkzeugorientierung dort unmöglich sein. Vom dexteren Arbeitsraum sprechen wir, wenn alle betrachteten Orientierungen an einer Position erreichbar sind. Die dargestellte Punktwolke weist nur Positionen nach. Bei einem realen Roboter schränken Werkstück, Werkzeug und Schutzbereiche die nutzbare Bewegungsfreiheit weiter ein.

## fk2r
Für die Vorwärtskinematik betrachten wir zunächst einen ebenen Roboter mit zwei Drehgelenken. Das erste Glied hat die Länge L eins, das zweite die Länge L zwei. Drehen wir das erste Gelenk um q eins, entsteht die erste Komponente des Positionsvektors. Der Winkel des zweiten Glieds gegenüber der horizontalen Achse ist q eins plus q zwei. Die x-Koordinate ergibt sich aus L eins mal Kosinus q eins plus L zwei mal Kosinus der Winkelsumme. Für die y-Koordinate verwenden wir entsprechend den Sinus. Die Orientierung des letzten Glieds ist die Winkelsumme. Sind beide Winkel und beide Längen bekannt, können wir Position und Orientierung eindeutig berechnen.

## fk6r
Beim sechsachsigen Roboter ist das Prinzip dasselbe, nur dreidimensional. Zwischen benachbarten Koordinatensystemen definieren wir Transformationen. Jede enthält die relative Verschiebung und Drehung. Durch geordnete Matrixmultiplikation erhalten wir die Transformation von der Basis bis zum Werkzeug. Die Reihenfolge darf nicht vertauscht werden: Eine Rotation vor einer Translation hat im Allgemeinen ein anderes Ergebnis als umgekehrt. Am Ende ergänzen wir die feste Werkzeugtransformation. Die Vorwärtskinematik ist eine Funktion der sechs Gelenkwinkel. Sie liefert die Werkzeugpose.

## ik2r
Nun kehren wir die Frage um: Wir kennen eine gewünschte Position. Welche Gelenkwinkel führen dorthin? Beim ebenen Zwei-Gelenk-Roboter erkennen wir unmittelbar, dass der Ellbogen oben oder unten liegen kann. Beide Konfigurationen treffen denselben Zielpunkt, ihre Werkzeugorientierung muss dabei nicht übereinstimmen. Liegt der Punkt weiter entfernt als die Summe der Gliedlängen, gibt es keine Lösung. Bei einem räumlichen Roboter ist die inverse Kinematik entsprechend anspruchsvoller.

## ik6r
Bei der inversen Kinematik des sechsachsigen Roboters suchen wir eine Gelenkkonfiguration, deren Vorwärtskinematik die vorgegebene Position und Orientierung ergibt. Ein numerisches Verfahren beginnt mit einer Schätzung und korrigiert die Gelenkwinkel schrittweise. Die Jacobi-Matrix beschreibt, wie kleine Gelenkänderungen die Werkzeugbewegung beeinflussen. Wir verwenden ein gedämpftes Least-Squares-Verfahren. Das Ergebnis wird durch erneute Vorwärtskinematik geprüft. Eine Nichtkonvergenz bedeutet nur, dass dieses Verfahren mit diesem Startwert keine Lösung gefunden hat. Sie beweist nicht grundsätzlich, dass die Pose unerreichbar ist.

## singularity
An bestimmten Konfigurationen verliert die Jacobi-Matrix Rang. Dann können Gelenkbewegungen nicht mehr alle unabhängigen Werkzeuggeschwindigkeiten erzeugen. Bei unserem Modell richten sich bei einem fünften Gelenkwinkel von null die vierte und sechste Drehachse entlang derselben Geraden aus. Zwei Gelenkbewegungen werden kinematisch abhängig. Nahe einer Singularität können für eine gewünschte Werkzeugbewegung große Gelenkgeschwindigkeiten erforderlich sein. Das erklärt, warum eine geometrisch mögliche Bewegung nicht automatisch gut ausführbar ist.

## dh
Die klassische Denavit-Hartenberg-Konvention bietet ein systematisches Verfahren zur Beschreibung der seriellen Kette. Wir ordnen Koordinatensysteme so zu, dass die z-Achse des vorhergehenden Systems mit der jeweiligen Gelenkachse zusammenfällt. Vier Parameter beschreiben die Transformation. Theta ist die Drehung um diese z-Achse. d ist die Verschiebung entlang derselben Achse. Danach folgt a, die Verschiebung entlang der neuen x-Achse. Alpha bezeichnet die Drehung um diese x-Achse. Wir zeigen die vier Operationen in ihrer Reihenfolge. Beim Drehgelenk ist Theta der veränderliche Parameter, möglicherweise mit einem konstanten Offset. Die übrigen Parameter sind durch die gewählte Geometrie festgelegt. Die klassische und die modifizierte DH-Konvention unterscheiden sich in der Zuordnung und Reihenfolge der Transformationen.

## dhchain
Für das eingecheckte Robotermodell können wir eine DH-Tabelle angeben. Die URDF-Zwischenframes sind nicht automatisch DH-Frames. Beide Darstellungen müssen jedoch dieselbe physikalische Werkzeugpose liefern, wenn wir die Basis- und Werkzeugtransformation korrekt berücksichtigen. Genau das lässt sich mit numerischen Referenzfällen prüfen. Damit wird aus einer Zeichnung ein überprüfbares mathematisches Modell.

## ptp
Eine Punkt-zu-Punkt-Bewegung interpoliert im Gelenkraum zwischen zwei Konfigurationen. Der TCP folgt der Bahn, die sich aus den gleichzeitig veränderten Gelenkwinkeln ergibt. Diese Bahn muss keine Gerade sein. Das Verfahren ist geeignet, um zwischen Zielposen umzusetzen, sofern die Bewegung innerhalb aller relevanten Grenzen und Sicherheitsanforderungen bleibt.

## lin
Wenn das Werkzeug einer geraden räumlichen Bahn folgen soll, interpolieren wir im kartesischen Raum. Für jeden Zielpunkt berechnen wir passende Gelenkwinkel. In dieser Demonstration halten wir zusätzlich die Orientierung konstant. Obwohl die TCP-Bahn eine Gerade ist, sind die erforderlichen Gelenkwinkel im Allgemeinen nichtlinear. Wir prüfen die numerische Gerade und die zulässigen Gelenkgrenzen.

## circ
Eine Kreisbahn wird beispielsweise durch Start, Zwischenpunkt und Ziel in einer Ebene vorgegeben. Für die Lehrszene wählen wir dieselben Start- und Zielposen wie bei der linearen und der Punkt-zu-Punkt-Bewegung. Die Zwischenpunkte folgen einem Kreisbogen. Der geometrische Pfad wird durch inverse Kinematik in Gelenkkonfigurationen übersetzt. Die genaue Orientierungspolitik ist Teil der Aufgabenbeschreibung; sie bleibt hier konstant.

## trajectory
Die Bahn legt fest, wo das Werkzeug entlangläuft. Die Trajektorie legt zusätzlich fest, wann es sich an welcher Stelle befindet. Geschwindigkeiten und Beschleunigungen gehören zur Zeitparametrisierung. Die drei farblich und sprachlich bezeichneten Kurven zeigen die unterschiedlichen geometrischen Pfade.

## finale
Wir kehren zur ursprünglichen Aufgabe zurück. Eine Zielpose führt über die Bahnplanung und inverse Kinematik zu zeitlich geordneten Gelenksollwerten. Die Achsregler und Servoantriebe setzen diese Sollwerte um; Encoder liefern Rückmeldungen. Kollisionsvermeidung und Schutzfunktionen sind eigenständige Anforderungen. Wir haben gesehen, wie sechs Gelenkwinkel eine Werkzeugpose bestimmen, wie wir umgekehrt eine Pose in Gelenkwinkel übersetzen, und weshalb Arbeitsraum, Singularitäten und Bewegungsart für die Planung wichtig sind. Die gezeigten Animationen beruhen auf einem geometrischen Modell und sollen genau diese Zusammenhänge sichtbar machen.

## outro
Industrierobotik – Grundlagen. Die nächsten Schritte sind die vertiefte Herleitung der Kinematik und die praktische Roboterprogrammierung.
