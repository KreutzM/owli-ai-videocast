# Sprechertext · Denavit-Hartenberg verstehen

Fachentwurf zur Freigabe A. Jede Überschrift benennt ein Intervall auf der 19-Minuten-Zeitachse des Hauptfilms. Die Absatzanfänge dienen als geplante Wortanker. Regie, Stille und zusätzliche Lesezeit stehen im Storyboard. Formeln im Bild ergänzen den gesprochenen Text.

## intro · 00:00–00:45

Dieser Industrieroboter hat sechs Drehgelenke. Wir halten in einer Modellpose an. Wo liegt jetzt der Arbeitspunkt des Werkzeugs? Und wohin zeigen seine Achsen? Zwei Werkzeuge können denselben Punkt erreichen und dabei ganz verschieden ausgerichtet sein. Die Pose beschreibt beides, die Position und die Orientierung.

Aus sechs Gelenkwinkeln eine Werkzeugpose zu berechnen, heißt Vorwärtskinematik. Wir verfolgen die Rechnung vom Sockel bis zum Werkzeug. Beginnen wir mit der Frage, wie zwei Bezugssysteme dieselbe Geometrie beschreiben.

## frames · 00:45–01:30

Der markierte Punkt bleibt stehen. Im Koordinatensystem eins liegt er einen Meter entlang der lokalen x-Achse. Vom Ursprung null aus erreichen wir denselben Punkt mit einem Meter in x-Richtung und einem Meter in y-Richtung. Ein Punkt, zwei Koordinatensätze.

Ein Bezugssystem hat einen Ursprung und drei gerichtete Einheitsachsen. Wir schreiben die Koordinaten als Spaltenvektoren. Verschiebt oder dreht sich das Bezugssystem, können sich die Koordinaten ändern, selbst wenn der Punkt im Raum fest bleibt. Die Orientierung des lokalen Systems steckt in einer Rotationsmatrix.

## rotation · 01:30–02:15

Drehen wir das lokale Achsenkreuz um plus neunzig Grad um z. Sein x zeigt nun nach y der Basis. Die Projektionen auf die Basisachsen ergeben null, eins, null. Diese drei Zahlen bilden die erste Matrixspalte. Die zweite Spalte zeigt nach minus x. Die dritte bleibt z. Bei Drehungen um x oder y bleibt jeweils die entsprechende Achse erhalten. Die positive Drehrichtung folgt der rechten Hand.

Die Spalten sind orthonormal. Daher ergibt R transponiert mal R die Einheitsmatrix. Die Determinante plus eins sichert die Rechtshändigkeit.

## homogeneous · 02:15–03:20

Für die Punktkoordinaten brauchen wir noch den Ursprung des lokalen Systems. Wir drehen zuerst die lokale Koordinatenspalte in die Basisrichtung und addieren dann den Ursprungsvektor t. Die Drehung allein ist eine lineare Abbildung. Eine Translation verschiebt dagegen auch den Nullpunkt.

Mit einer zusätzlichen Koordinate lässt sich beides als eine einzige Matrixmultiplikation schreiben. Der Punkt erhält unten eine Eins. Die Rotationsmatrix steht links oben. Rechts daneben steht die Translationsspalte. Die unterste Zeile lässt die Eins unverändert. Links unten stehen drei Nullen.

Wir lesen T null eins als Abbildung von Koordinaten aus System eins nach System null. Das Beispiel kombiniert eine Vierteldrehung um z mit einem Meter entlang der Basis-x-Achse.

## point-direction · 03:20–04:20

Setzen wir für den lokalen Punkt eins, null, null und als vierte Koordinate eins ein. Die erste Matrixzeile liefert eins. Ihr Translationsanteil wird mit eins multipliziert. Die zweite Zeile liefert ebenfalls eins, diesmal durch die Drehung. Die dritte bleibt null. Unten bleibt die Eins. Der Punkt liegt bei eins, eins, null Metern.

Für eine freie Richtung steht an vierter Stelle null. Seinen Pfeil dürfen wir versetzen. Seine Komponenten werden gedreht. Die Translationsspalte fällt weg. Aus eins, null, null wird null, eins, null.

Beim Koordinatenwechsel bleibt der markierte Punkt fest. Als aktive Bewegung im selben Bezugssystem würde dieselbe Zahlenmatrix einen Ausgangspunkt bei eins, null, null tatsächlich an die neue Stelle bewegen.

## order · 04:20–05:25

Vergleichen wir beide Produkte am selben Ursprung. Links verschiebt die x-Translation um einen Meter. Anschließend dreht die z-Rotation den verschobenen Punkt um neunzig Grad. Er liegt nun bei null, eins, null. Rechts erfolgt die Drehung zuerst. Der Ursprung bleibt dabei am Platz und wandert danach nach eins, null, null. Die Rotation ist gleich. Die Positionen unterscheiden sich.

Beim Anwenden des Produkts auf einen Spaltenvektor wirkt der rechte Faktor zuerst. Beim Aufbau einer Bezugssystemkette lesen wir die Indizes anders. T null eins beschreibt System eins in der Basis. Rechts ergänzen wir T eins zwei, die relative Beschreibung von System zwei in System eins. Das Produkt beschreibt System zwei in der Basis.

## inverse · 05:25–06:30

Für den Rückweg suchen wir aus den Basiskoordinaten wieder die lokalen Koordinaten desselben Punkts. Ziehen Sie zuerst den Ursprungsvektor t ab. Der Pfeil beginnt jetzt am lokalen Ursprung, seine Komponenten stehen aber noch in Basisrichtung. Multiplizieren Sie danach mit R transponiert. Bei einer orthonormalen Rotation ist das genau die inverse Drehung.

Durch Ausmultiplizieren sehen wir die Blöcke der inversen Matrix. Links oben steht R transponiert. Rechts steht minus R transponiert mal t. Einfach nur das Vorzeichen von t zu wechseln, würde die Verschiebung in der falschen Richtung ausdrücken.

Im Beispiel bleibt nach Abzug der Translation der Basisvektor null, eins, null. Zurückgedreht ist er eins, null, null. Damit schließt sich der Hin- und Rückweg.

## dh-frames · 06:30–07:40

Für die klassische Denavit-Hartenberg-Konvention legen wir die z-Achse des vorherigen Systems auf die Bewegungsachse des aktuellen Gelenks. Wir blicken also von z i minus eins zu z i, der Achse des nächsten Gelenks. Zwei windschiefe Geraden haben eine eindeutige kürzeste Verbindung. Ihre beiden Fußpunkte finden wir, indem wir die Verbindung auf beiden Achsen senkrecht stellen.

Im Beispiel zeigt die erste Achse nach oben. Der erste Fußpunkt liegt achtunddreißig Zentimeter über dem alten Ursprung. Der zweite Fußpunkt liegt fünfundsechzig Zentimeter in positiver x-Richtung. Dort setzen wir den neuen Ursprung. Das neue x folgt der Normalen. Das neue y ergibt sich aus z Kreuz x.

Beide x-Richtungen stimmen überein. Theta ist null, d achtunddreißig Zentimeter, a fünfundsechzig Zentimeter. Alpha ist plus sechzig Grad um das gerichtete neue x. Diese Geometrie gilt hier bei Gelenkstellung null.

## dh-cases · 07:40–08:50

Bei parallelen Achsen können wir die Normale entlang der Geraden verschieben. Wählen wir sie durch den alten Ursprung, wird d null. Das ist eine mögliche Wahl. Für gleichgerichtete Achsen ist Alpha null. Drehen wir den Pfeil der zweiten Achse um, sind es hundertachtzig Grad. Der Abstand bleibt gleich.

Schneiden sich die Achsen, fallen beide Fußpunkte im Schnitt zusammen. a ist null. Die gemeinsame x-Richtung gewinnen wir aus dem Kreuzprodukt der beiden z-Richtungen. Das gewählte Vorzeichen muss zu den gerichteten Winkeln passen. Bei windschiefen Achsen gibt die kürzeste Verbindung die x-Richtung bis auf ihr Vorzeichen vor.

Bei koaxialen Achsen können wir den gemeinsamen Fußpunkt auf der Geraden und eine senkrechte x-Richtung frei wählen. Wir halten diese Wahl und die Gelenknullstellung fest. Die folgenden Zeilen bauen darauf auf.

## dh-factors · 08:50–10:30

Jetzt bauen wir eine Transformation mit vier konkreten Werten. Zuerst drehen wir um die bisherige z-Achse. Theta ist plus fünfunddreißig Grad. Das neue x zeigt damit in Richtung der gemeinsamen Normalen. Der Ursprung bleibt zunächst stehen.

Nun verschieben wir den Ursprung entlang derselben z-Achse um null Komma drei acht Meter zum ersten Fußpunkt. Die Orientierung ändert sich dabei nicht.

Dann gehen wir null Komma sechs fünf Meter entlang der bereits gedrehten x-Achse bis zum zweiten Fußpunkt. In der alten Basis hat diese Verschiebung einen x- und einen y-Anteil. Beide Anteile stehen in der Translationsspalte.

Zum Schluss drehen wir um das neue x, und zwar um plus fünfundsechzig Grad. Die x-Achse und der Ursprung bleiben fest. Die y- und z-Achse schwenken im dazu senkrechten Schnitt. Damit ist die neue Gelenkachse ausgerichtet.

Jede Operation hängt rechts am bisherigen Teilprodukt. Die Verschiebungen und Drehungen beziehen sich damit jeweils auf die Achsen des gerade aufgebauten Systems.

## dh-matrix · 10:30–11:30

Aus der Multiplikation der vier Faktoren ergibt sich diese Matrix. In ihrer ersten Spalte stehen Kosinus Theta, Sinus Theta und null. Das ist die gedrehte x-Achse. Die letzte Spalte enthält die beiden Projektionen von a und die Höhe d. Die abschließende x-Drehung verändert den Rotationsblock, lässt den Ursprung aber unverändert.

Beim Drehgelenk variiert Theta. Bei zwanzig Grad Gelenkwinkel und minus neunzig Grad festem Offset setzt man minus siebzig Grad ein. Beim Schubgelenk variiert d. Zehn Zentimeter Gelenkweg und achtundzwanzig Zentimeter Wegoffset ergeben achtunddreißig Zentimeter. Wir addieren jeweils Größen derselben Einheit. Die Implementierung rechnet mit Metern und Radiant.

## planar-table · 11:30–12:35

Am ebenen Zweigelenkarm zeigt z an jedem Drehgelenk aus der Zeichenebene. Wir wählen die gemeinsame Normale jeweils entlang des Glieds. Für das letzte System, das keine weitere Bewegungsachse braucht, wählen wir am Werkzeug dieselbe z-Richtung. Sein x folgt dem zweiten Glied. Weil alle Ursprünge in der Ebene liegen, sind beide d gleich null. Parallele, gleichgerichtete z-Achsen ergeben auch Alpha null.

Die Gliedlängen sind ein Meter und null Komma sieben Meter. Damit stehen beide a fest. Die Zeilen unterscheiden sich außerdem in den Drehwinkeln. Zuerst drehen wir dreißig Grad gegen die Basis. Das zweite Gelenk dreht sechzig Grad relativ zum ersten Glied. In der Basis zeigt das zweite Glied damit nach neunzig Grad. Welche Komponenten wird es zur Werkzeugposition beitragen?

## planar-product · 12:35–14:00

Setzen wir die Tabellenzeilen einzeln in die Matrix ein. In A eins steht die erste Gliedlänge multipliziert mit den Projektionen des ersten Winkels. In A zwei stehen die Projektionen des zweiten Glieds in System eins. Erst das Produkt bringt beide in dieselbe Basis.

Für die y-Koordinate nehmen wir die zweite Zeile von A eins und die vierte Spalte von A zwei. Multiplizieren Sie die vier Paare nacheinander. Ein halb mal null Komma drei fünf ergibt null Komma eins sieben fünf. Das nächste Paar ergibt null Komma fünf zwei fünf. Das dritte ergibt null. Das letzte addiert ein halb. Zusammen sind das eins Komma zwei Meter.

Die Rotationsblöcke addieren in dieser Ebene die beiden Winkel. Die Position ist Wurzel drei durch zwei, eins Komma zwei, null Meter. Als unabhängige Probe projizieren wir beide Glieder direkt auf die Basis. Das zweite steht senkrecht zur x-Achse. Es trägt nur null Komma sieben Meter in y bei. Beide Rechnungen stimmen überein.

## abb-table · 14:00–15:25

Am ABB-Modell beginnen wir wieder an der Basis. Die erste Gelenkachse verläuft vertikal. Die zweite verläuft quer durch die Schulter. Die gemeinsame Normale führt im Nullzustand zehn Zentimeter in positiver Basis-x-Richtung. Ihr erster Fußpunkt liegt einundsechzig Komma fünf Zentimeter über dem Basisursprung. Bei Blick entlang der Normalen lässt sich die Verdrehung von minus neunzig Grad nachvollziehen.

Das nächste Achsenpaar zeigt gleichgerichtet. Die gemeinsame Normale verbindet Schulter und Ellbogen über siebzig Komma fünf Zentimeter. Das erste x zeigt in der Nullstellung nach vorn, das zweite nach oben. Um die gerichtete Schulterachse ist das minus neunzig Grad. Deshalb steht in der zweiten Zeile bei Gelenkwinkel null bereits ein Winkeloffset. Die übrigen Zeilen folgen derselben Regel.

Das Robotermodell speichert mit der URDF eine eigene Wahl der Bezugssysteme. Wir brauchen die DH-Frames für die Rechnung. Dieselbe physische Gelenkachse kann zu unterschiedlich gewählten Ursprüngen und x-Richtungen gehören.

## abb-chain · 15:25–16:35

Wir setzen in jeder Zeile Theta gleich Gelenkwinkel plus festem Offset. Dann multiplizieren wir von der Basis nach außen. Jede neue Einzelmatrix erweitert die Kette um ein System. Die Rotation und die Position der Kettenspitze beziehen sich dabei weiterhin auf die Basis.

Hinter dem sechsten DH-Frame kommen zwei feste Schritte. Zum URDF-Bezugssystem tool null drehen wir um hundertachtzig Grad um dessen gemeinsame z-Achse. Vom tool-null-Ursprung gehen wir zwölf Zentimeter entlang seiner positiven z-Achse zum Werkzeugmittelpunkt. Diese Länge gehört zum Lehrwerkzeug. In der Nullpose zeigt diese lokale z-Richtung in der Basis nach vorn. Der TCP rückt also nach vorn. Die beim Werkzeug gewählte Orientierung erhalten wir aus den drei Spalten des Rotationsblocks.

## abb-check · 16:35–17:25

Bei sechs Nullwinkeln liegt der Werkzeugpunkt bei eins Komma null sechs Metern vor der Basis und eins Komma vier fünf fünf Metern darüber. Dreht nur Achse eins um plus neunzig Grad, wandert der horizontale Positionsanteil nach y. Die Höhe bleibt gleich. Die Basisdrehung dreht auch die Werkzeugachsen mit.

In der dritten Pose sind mehrere Achsen verstellt. Für jede Pose vergleichen wir alle Einträge der DH-Matrix mit einer zweiten Rechnung aus den Gelenkachsen und festen Transformationen der URDF. Die Übereinstimmung prüft unsere Rechnung am idealisierten Modell. Sie sagt nichts über die reale Genauigkeit aus.

## quiz · 17:25–18:35

Erste Frage. Sie kennen den Punkt eins, eins, null in der Basis. Welche Matrix bringt Sie in System eins zurück?

Wir verwenden T eins null. Ziehen Sie zuerst t ab. Die transponierte Rotation liefert eins, null, null.

Zweite Frage. Beide z-Achsen zeigen nach oben, beide x nach vorn. Der erste Fuß liegt achtunddreißig Zentimeter über dem alten Ursprung; der zweite liegt fünfundsechzig Zentimeter weiter in x. Wie lautet die DH-Zeile?

Theta und Alpha sind null. d ist positiv null Komma drei acht Meter, a positiv null Komma sechs fünf Meter. Bei umgekehrtem zweiten z ist Alpha hundertachtzig Grad.

Prüfen Sie Indizes, Faktorfolge, Gelenkachse, Vorzeichen und Offsets. Stimmen Winkeleinheiten, Werkzeugfaktor und DH-Konvention?

## outro · 18:35–19:00

Gehen Sie von der Robotergeometrie aus. Legen Sie die Bezugssysteme fest, lesen Sie gerichtete Parameter ab und setzen Sie sie in die Einzelmatrizen ein. Die verketteten Matrizen einschließlich Werkzeugfaktor liefern die TCP-Pose. Prüfen Sie das Ergebnis durch Projektion oder eine zweite Modellrechnung. Formelsammlung, Aufgaben und das Python-Beispiel begleiten diese Schritte.
