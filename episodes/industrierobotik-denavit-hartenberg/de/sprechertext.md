# Sprechertext · erster redaktioneller Entwurf

Nicht freigegeben, nicht eingesprochen. Die folgende Szenenfassung ist bewusst kürzer als der spätere 1.800–2.000-Wörter-Text; Regiepausen und genaue Wortanker werden nach der Fachfreigabe ausgearbeitet.

## intro
Sechs Gelenkwinkel bestimmen die Stellung eines Industrieroboters. Aber wo befindet sich dann sein Werkzeug, und wie ist es ausgerichtet? Wir wollen diese Frage nicht durch Ausprobieren beantworten, sondern aus der Geometrie berechnen. Dazu entwickeln wir eine Rechenvorschrift, die von zwei ebenen Gliedern bis zum räumlichen ABB-Roboter reicht.

## frames
Ein Punkt kann in unterschiedlichen Bezugssystemen beschrieben werden. Seine geometrische Lage ändert sich dabei nicht. Die Matrix T null eins überführt Koordinaten aus System eins in System null. Zur Rotation des Koordinatenvektors kommt die Verschiebung des Ursprungs.

## rotation
Die Spalten von R sind die Einheitsachsen des lokalen Systems, ausgedrückt im Referenzsystem. Wir verwenden rechtshändige Koordinatensysteme und Spaltenvektoren. Bei einer Drehung um z bleibt die z-Achse unverändert. Die Spalten müssen orthonormal sein, also paarweise senkrecht stehen und jeweils die Länge eins haben. Zusammen mit der Determinante plus eins kennzeichnet das eine echte Rotation.

## homogeneous
Mit drei Koordinaten allein können wir Rotation und Translation nicht gemeinsam als lineare Matrix-Vektor-Multiplikation schreiben. Wir ergänzen eine vierte Komponente. Die obere linke Ecke der Matrix beschreibt die Orientierung; die letzte Spalte enthält die Position des Ursprungs. Die letzte Zeile lautet null, null, null, eins.

## point-direction
Ein Punkt erhält die homogene Komponente eins. Ein freier Richtungsvektor erhält null. Bei einer aktiven Drehung um plus neunzig Grad um z und Verschiebung um einen Meter in globaler x-Richtung wird der lokale Punkt eins, null, null zu eins, eins, null. Die Richtung wird dagegen zu null, eins, null. Eine Translation verändert keine freie Richtung. Dieselbe Rechnung als passiver Koordinatenwechsel beschreibt den unveränderten Punkt in zwei Frames; nur seine Zahlen ändern sich.

## order
Drehen und verschieben ist nicht dasselbe wie verschieben und drehen. Vergleichen Sie die beiden Produkte. Beim Anwenden eines Produkts auf einen Spaltenvektor wirkt der rechte Faktor zuerst. Beim Aufbau einer Frame-Kette beschreiben die Faktoren dagegen aufeinanderfolgende relative Übergänge. Halten wir diese beiden Sichtweisen auseinander.

## inverse
Zwischen benachbarten Bezugssystemen können wir Transformationen verketten. T null zwei ist T null eins mal T eins zwei. Für die Rückrichtung benötigen wir die Inverse. Die Rotation wird transponiert, die Translation zuerst mit der inversen Rotation umgerechnet und dann negiert. Das Produkt mit der Inversen ergibt die Einheitsmatrix.

## dh-frames
Die klassische DH-Konvention ordnet jedem Gelenk eine Achse zu. Für Gelenk i ist das z des vorherigen Frames. Bestimmen Sie die beiden Fußpunkte der gemeinsamen Normalen: P auf der vorherigen z-Achse, O auf der neuen. Wählen Sie x vom ersten zum zweiten Fußpunkt, wenn der Abstand nicht null ist. Der Ursprung des neuen Frames ist O. y ergibt sich als z Kreuz x. Markieren Sie die Nullstellung des Gelenks. Theta ist der gerichtete Winkel vom vorherigen x zum neuen x um das vorherige positive z; d der gerichtete Abstand vom vorherigen Ursprung bis P entlang z. a ist die gerichtete Strecke von P nach O entlang x. Alpha ist der gerichtete Winkel vom vorherigen zum neuen z um das neue positive x. Für Winkel gilt die Rechte-Hand-Regel. Im Beispiel ist P bei z gleich null Komma drei acht Meter und O um null Komma sechs fünf Meter in x versetzt. Bei gleichgerichteten z und gleichgerichteten x sind Theta und Alpha null.

## dh-cases
Bei parallelen Achsen ist die Lage der gemeinsamen Normalen nicht eindeutig. Schneiden sich die Achsen, ist ihr kürzester Abstand null. Bei entgegengesetzt gerichteten parallelen Achsen beträgt Alpha pi, bei gleichgerichteten null. Bei sich schneidenden Achsen wählen wir x entlang des Kreuzprodukts der beiden gerichteten z-Achsen, sofern es nicht null ist. Bei windschiefen Achsen gibt es eine eindeutige kürzeste Verbindung. Bei koaxialen Achsen wählen wir eine gemeinsame senkrechte x-Richtung und einen passenden Ursprung; beide Freiheiten dokumentieren wir. Entscheidend ist eine konsistente Wahl, nicht eine vermeintlich einzig mögliche Tabelle.

## dh-factors
Zuerst drehen wir um die vorherige z-Achse um theta. Danach verschieben wir entlang derselben Achse um d. Anschließend verschieben wir entlang der neuen x-Achse um a. Zuletzt drehen wir um diese x-Achse um alpha. Beobachten Sie die vorherigen und neuen Bezugssysteme. Bei einer Translation bleibt die Orientierung unverändert; eine Rotation um die jeweilige Achse lässt den Ursprung des dabei gedrehten Frames fest.

## dh-matrix
Multiplizieren wir die vier homogenen Elementarmatrizen, entsteht die klassische DH-Matrix. Ihre obere linke Ecke hängt von theta und alpha ab. Die Positionsspalte enthält a mal Kosinus theta, a mal Sinus theta und d. Bei einem Drehgelenk ist theta variabel, bei einem Schubgelenk d. Konstante Winkel- oder Wegoffsets können aus der Nullstellung folgen. Bei einem Drehgelenk mit zwanzig Grad und Offset minus neunzig Grad ist Theta minus siebzig Grad. Bei einem Schubgelenk mit zehn Zentimetern Hub und achtundzwanzig Zentimetern Offset ist d achtunddreißig Zentimeter.

## planar-table
Unser ebener Arm hat zwei Drehgelenke. Die Längen sind ein Meter und null Komma sieben Meter. Die z-Achsen sind parallel. Für die gewählte Frame-Zuordnung sind beide d und beide alpha null. Die beiden theta sind die relativen Gelenkwinkel.

## planar-product
Setzen wir dreißig und sechzig Grad ein. Die zweite Gliedrichtung ist neunzig Grad relativ zur Basis. Wir wählen den letzten Frame am Ende des zweiten Glieds, mit x entlang des Glieds und z parallel zu den anderen Achsen. Wir bilden A eins und A zwei. Halten Sie kurz an und berechnen Sie die zweite Zeile mal die vierte Spalte. Ein halb mal null Komma drei fünf, plus Wurzel drei halbe mal null Komma sieben Wurzel drei halbe, plus ein halb ergibt eins Komma zwei. Die Position lautet gerundet null Komma acht sechs sechs Meter in x und eins Komma zwei Meter in y. Die direkte trigonometrische Projektion liefert dasselbe Ergebnis. Die Orientierung ist neunzig Grad um z.

## abb-table
Jetzt übertragen wir die Methode auf das versionierte ABB-Modell. Die Tabelle enthält sechs Zeilen. Achten Sie auf den konstanten Winkeloffset von minus neunzig Grad in Zeile zwei. Die Tabelle gehört genau zu dieser Frame-Wahl und Modellversion. Der letzte DH-Frame ist nicht automatisch der TCP.

## abb-chain
Wir verketten die sechs Einzelmatrizen und ergänzen den festen Werkzeugfaktor. Für das verwendete Modell führt eine Drehung um z um pi zu tool null; anschließend kommt der Beispieloffset von zwölf Zentimetern entlang der lokalen z-Achse. Die Zwischenframes müssen nicht mit den URDF-Frames übereinstimmen.

## abb-check
Bei Nullwinkeln liegt der TCP bei eins Komma null sechs, null und eins Komma vier fünf fünf Metern. Drehen wir nur A eins um neunzig Grad, bleibt die Höhe gleich. Für eine weitere gültige Konfiguration vergleichen wir die vollständige Matrix aus DH und URDF. Die numerische Übereinstimmung der beiden Modellrechnungen belegt keine reale Robotergenauigkeit.

## quiz
Prüfen Sie zunächst die Transformationsrichtung. Ein Werkstückpunkt ist in der Basis gegeben. Wie berechnen Sie seine Koordinaten im Werkzeugframe? Halten Sie das Video kurz an. Die gegebene Matrix rechnet Werkzeugkoordinaten in die Basis. Für die Gegenrichtung brauchen wir die Inverse. Prüfen Sie außerdem Winkeloffsets, Einheiten und den festen Werkzeugfaktor. Mischen Sie klassische und modifizierte DH-Konventionen nicht. Zweite Aufgabe: Zwei gleichgerichtete z-Achsen haben Abstand null Komma sechs fünf Meter; der erste Fußpunkt liegt bei z gleich null Komma drei acht Meter, und beide x-Achsen zeigen in dieselbe Richtung. Welche Parameter ergeben sich? Denkpause. Theta und Alpha sind null, d ist null Komma drei acht, a null Komma sechs fünf Meter.

## outro
Von der Robotergeometrie gelangen wir über die DH-Tabelle zu den Einzelmatrizen und schließlich zur Werkzeugpose. Prüfen Sie Ihre Rechnung unabhängig, etwa durch eine geometrische Projektion oder eine zweite Modellbeschreibung. Damit wird aus einer geometrischen Gelenkkette eine überprüfbare Vorwärtskinematik.
