# Sprechertext · erster redaktioneller Entwurf

Nicht freigegeben, nicht eingesprochen. Die folgende Szenenfassung ist bewusst kürzer als der spätere 1.800–2.000-Wörter-Text; Regiepausen und genaue Wortanker werden nach der Fachfreigabe ausgearbeitet.

## intro
Sechs Gelenkwinkel bestimmen die Stellung eines Industrieroboters. Aber wo befindet sich dann sein Werkzeug, und wie ist es ausgerichtet? Wir wollen diese Frage nicht durch Ausprobieren beantworten, sondern aus der Geometrie berechnen. Dazu entwickeln wir eine Rechenvorschrift, die von zwei ebenen Gliedern bis zum räumlichen ABB-Roboter reicht.

## frames
Ein Punkt kann in unterschiedlichen Bezugssystemen beschrieben werden. Seine geometrische Lage ändert sich dabei nicht. Die Matrix T null eins überführt Koordinaten aus System eins in System null. Zur Rotation des Koordinatenvektors kommt die Verschiebung des Ursprungs.

## rotation
Die Spalten von R sind die Einheitsachsen des lokalen Systems, ausgedrückt im Referenzsystem. Wir verwenden rechtshändige Koordinatensysteme und Spaltenvektoren. Bei einer Drehung um z bleibt die z-Achse unverändert. Orthogonale Spalten und Determinante plus eins kennzeichnen eine echte Rotation.

## homogeneous
Mit drei Koordinaten allein können wir Rotation und Translation nicht gemeinsam als lineare Matrix-Vektor-Multiplikation schreiben. Wir ergänzen eine vierte Komponente. Die obere linke Ecke der Matrix beschreibt die Orientierung; die letzte Spalte enthält die Position des Ursprungs. Die letzte Zeile lautet null, null, null, eins.

## point-direction
Ein Punkt erhält die homogene Komponente eins. Ein freier Richtungsvektor erhält null. Drehen und verschieben wir um einen Meter, wird der lokale Punkt eins, null, null zu eins, eins, null. Die Richtung wird dagegen zu null, eins, null. Eine Translation verändert keine freie Richtung.

## order
Drehen und verschieben ist nicht dasselbe wie verschieben und drehen. Vergleichen Sie die beiden Produkte. Beim Anwenden eines Produkts auf einen Spaltenvektor wirkt der rechte Faktor zuerst. Beim Aufbau einer Frame-Kette beschreiben die Faktoren dagegen aufeinanderfolgende relative Übergänge. Halten wir diese beiden Sichtweisen auseinander.

## inverse
Zwischen benachbarten Bezugssystemen können wir Transformationen verketten. T null zwei ist T null eins mal T eins zwei. Für die Rückrichtung benötigen wir die Inverse. Die Rotation wird transponiert, die Translation zuerst mit der inversen Rotation umgerechnet und dann negiert. Das Produkt mit der Inversen ergibt die Einheitsmatrix.

## dh-frames
Die klassische DH-Konvention ordnet jedem Gelenk eine Achse zu. Für Gelenk i ist das z des vorherigen Frames. Das neue x liegt entlang der gemeinsamen Normalen der beiden z-Achsen. Der neue Ursprung liegt auf der neuen z-Achse. Mit y vervollständigen wir das rechtshändige System.

## dh-cases
Bei parallelen Achsen ist die Lage der gemeinsamen Normalen nicht eindeutig. Schneiden sich die Achsen, ist ihr kürzester Abstand null. Bei windschiefen Achsen gibt es eine eindeutige kürzeste Verbindung. Bei koaxialen Achsen haben wir zusätzlichen Spielraum. Entscheidend ist eine konsistente Wahl, nicht eine vermeintlich einzig mögliche Tabelle.

## dh-factors
Zuerst drehen wir um die vorherige z-Achse um theta. Danach verschieben wir entlang derselben Achse um d. Anschließend verschieben wir entlang der neuen x-Achse um a. Zuletzt drehen wir um diese x-Achse um alpha. Beobachten Sie die vorherigen und neuen Bezugssysteme. Bei einer Translation bleibt die Orientierung unverändert; eine Rotation um die jeweilige Achse lässt den Ursprung des dabei gedrehten Frames fest.

## dh-matrix
Multiplizieren wir die vier homogenen Elementarmatrizen, entsteht die klassische DH-Matrix. Ihre obere linke Ecke hängt von theta und alpha ab. Die Positionsspalte enthält a mal Kosinus theta, a mal Sinus theta und d. Bei einem Drehgelenk ist theta variabel, bei einem Schubgelenk d. Konstante Winkel- oder Wegoffsets können aus der Nullstellung folgen.

## planar-table
Unser ebener Arm hat zwei Drehgelenke. Die Längen sind ein Meter und null Komma sieben Meter. Die z-Achsen sind parallel. Für die gewählte Frame-Zuordnung sind beide d und beide alpha null. Die beiden theta sind die relativen Gelenkwinkel.

## planar-product
Setzen wir dreißig und sechzig Grad ein. Die zweite Gliedrichtung ist neunzig Grad relativ zur Basis. Wir bilden A eins und A zwei und multiplizieren sie. Die Position lautet gerundet null Komma acht sechs sechs Meter in x und eins Komma zwei Meter in y. Die direkte trigonometrische Projektion liefert dasselbe Ergebnis. Die Orientierung ist neunzig Grad um z.

## abb-table
Jetzt übertragen wir die Methode auf das versionierte ABB-Modell. Die Tabelle enthält sechs Zeilen. Achten Sie auf den konstanten Winkeloffset von minus neunzig Grad in Zeile zwei. Die Tabelle gehört genau zu dieser Frame-Wahl und Modellversion. Der letzte DH-Frame ist nicht automatisch der TCP.

## abb-chain
Wir verketten die sechs Einzelmatrizen und ergänzen den festen Werkzeugfaktor. Für das verwendete Modell führt eine Drehung um z um pi zu tool null; anschließend kommt der Beispieloffset von zwölf Zentimetern entlang der lokalen z-Achse. Die Zwischenframes müssen nicht mit den URDF-Frames übereinstimmen.

## abb-check
Bei Nullwinkeln liegt der TCP bei eins Komma null sechs, null und eins Komma vier fünf fünf Metern. Drehen wir nur A eins um neunzig Grad, bleibt die Höhe gleich. Für eine weitere gültige Konfiguration vergleichen wir die vollständige Matrix aus DH und URDF. Die numerische Übereinstimmung der beiden Modellrechnungen belegt keine reale Robotergenauigkeit.

## quiz
Prüfen Sie zunächst die Transformationsrichtung. Ein Werkstückpunkt ist in der Basis gegeben. Wie berechnen Sie seine Koordinaten im Werkzeugframe? Halten Sie das Video kurz an. Die gegebene Matrix rechnet Werkzeugkoordinaten in die Basis. Für die Gegenrichtung brauchen wir die Inverse. Prüfen Sie außerdem Winkeloffsets, Einheiten und den festen Werkzeugfaktor. Mischen Sie klassische und modifizierte DH-Konventionen nicht.

## outro
Von der Robotergeometrie gelangen wir über die DH-Tabelle zu den Einzelmatrizen und schließlich zur Werkzeugpose. Prüfen Sie Ihre Rechnung unabhängig, etwa durch eine geometrische Projektion oder eine zweite Modellbeschreibung. Damit wird aus einer geometrischen Gelenkkette eine überprüfbare Vorwärtskinematik.
