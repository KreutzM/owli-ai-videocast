# Sprechertext zur fachlichen Freigabe

**Industrierobotik – Von sechs Achsen zur Bewegung**
Die Überschriften und Regiehinweise in eckigen Klammern werden beim Einsprechen ausgelassen. Zeitfenster sind redaktionelle Sollwerte. Die endgültigen Cue-Grenzen folgen der Aufnahme. Symbole werden in ihrem ersten Auftritt ausgeschrieben gesprochen, Einheiten vollständig ausgesprochen.

## intro · 00:00–00:45

Ein Werkstück liegt auf der linken Station. Der Roboter senkt den Greifer ab, hebt das Werkstück an und setzt es rechts in einer anderen Orientierung wieder ab. Achten Sie dabei auf die Schulter und das Handgelenk. Während der Greifer fast gerade nach oben fährt, drehen sich mehrere Gelenke gleichzeitig.

[Den Transfer kurz wirken lassen.]

Woher weiß die Steuerung, welche Achse sich wie weit bewegen muss? Wir verfolgen diese Frage an einem virtuellen ABB IRB 2400. Unsere Aufgabe hat zwei Seiten. Der Greifer soll bestimmte Punkte im Raum in einer bestimmten Ausrichtung treffen. Die sechs Motoren bekommen dagegen Sollwerte für Gelenkwinkel. Die Kinematik verbindet diese beiden Beschreibungen.

## axes · 00:45–02:10

Zuerst sehen wir uns an, was sich tatsächlich bewegen kann. Die Skala in der Anzeige gibt den Winkel für das jeweils markierte Gelenk an. Alle anderen Gelenkwinkel bleiben in diesem Versuch konstant.

Achse eins dreht den Aufbau gegenüber dem feststehenden Sockel. Achse zwei kippt die Schulter. Der Ellbogen wird von Achse drei bewegt. In dieser Ansicht sieht man, dass Schulter und Ellbogen um verschiedene, hier parallel ausgerichtete Achsen drehen. Ihr Winkel verändert jeweils die Lage des restlichen Arms.

[Bei den letzten drei Achsen näher heranfahren.]

Achse vier dreht den Unterarm um seine Längsachse. Achse fünf knickt das Handgelenk ab. Achse sechs verdreht den Flansch. Diese drei Bewegungen sind besonders wichtig für die Orientierung des Greifers. Ein Werkzeugpunkt, der seitlich von einer Drehachse liegt, bewegt sich dabei auch im Raum.

Ein einzelner Gelenkwinkel beschreibt immer eine relative Drehung. Mehrere Glieder können sich also im Weltbild bewegen, obwohl nur ein Gelenkwinkel geändert wird. Legen wir alle sechs Winkel in der Reihenfolge der Achsen in einen Vektor, erhalten wir die Gelenkkonfiguration q.

## chain · 02:10–03:00

Das Gehäuse blendet aus. Sichtbar bleiben die Gelenkorte und die Verbindungen dazwischen. Diese Skelettdarstellung ist ein geometrisches Modell. Jedes Glied ist starr. Jedes Drehgelenk verbindet ein Glied mit dem nächsten und lässt genau eine relative Drehung zu.

Beobachten Sie am Ellbogen, wie die Drehung den gesamten nachfolgenden Teil der Kette mitnimmt. Das Handgelenk behält dabei seine Winkel relativ zum Unterarm. Genau diese Abhängigkeit erfassen wir, wenn wir später vom Sockel bis zum Greifer rechnen.

Die Entfernung und Ausrichtung zwischen zwei Gelenken gehören zur Modellgeometrie. Die Gelenkwinkel sind die veränderlichen Eingaben. Im nächsten Schritt geben wir diesen geometrischen Beziehungen Koordinaten.

## frames · 03:00–04:05

Die Welt beschreibt die Zelle. Ihre Achsen bleiben stehen. Die Roboterbasis hat ein eigenes Koordinatensystem, das am Sockel befestigt ist. Im Modell können wir beide Systeme zunächst zusammenfallen lassen. Ist der Sockel in einer Anlage versetzt oder verdreht, benötigen wir zusätzlich die Transformation zwischen Welt und Basis.

Die markierten Gelenk- und Werkzeugkoordinatensysteme bewegen sich mit der Kette. Die Pfeile tragen die Buchstaben x, y und z. Sie geben Richtungen an. Ihr gemeinsamer Anfang ist der Ursprung des jeweiligen Systems.

[Werkzeug- und Basisursprung nacheinander hervorheben.]

Von der Basis aus liegt der Werkzeugursprung zum Beispiel vor und über dem Sockel. In seinem eigenen System hat derselbe Ursprung die Koordinaten null, null, null. Die physische Lage hat sich nicht geändert. Eine Transformation rechnet Koordinaten zwischen diesen Bezugssystemen um. Wir verwenden rechtshändige Systeme, Spaltenvektoren, Meter und Radiant.

## tcp · 04:05–05:00

Unser Werkzeug hat einen Bezugspunkt zwischen den Greifbacken. Er heißt Tool Center Point, kurz TCP. Seine Position und die Ausrichtung des zugehörigen Werkzeugkoordinatensystems ergeben zusammen die Werkzeugpose. Der TCP liegt im Beispiel zwölf Zentimeter entlang der lokalen z-Achse vor dem Werkzeugflansch-Frame tool zero.

Sehen Sie auf den Punkt zwischen den Pfeilen. Er bleibt im Rechenbeispiel praktisch am selben Ort, während die Pfeile ihre Richtung ändern. Die Gelenke müssen diese Drehung gemeinsam ausführen.

[Rotation und Position in der Matrix einzeln markieren.]

In der homogenen Vier-mal-vier-Matrix steht die Rotation links oben. Rechts daneben steht der Positionsvektor. Die untere Zeile lautet null, null, null, eins. Mit dieser Form können wir Drehung und Verschiebung in einem Produkt zusammenfassen.

## workspace · 05:00–06:15

Kann der Roboter jeden Punkt um den Sockel anfahren? Die Form des Arms und seine Gelenkgrenzen legen fest, wo der Werkzeugpunkt hinreichen kann. Um die räumliche Ausdehnung zu erkunden, ziehen wir dreitausendfünfhundert Gelenkkonfigurationen innerhalb der Modellgrenzen. Für jede Konfiguration berechnen wir den TCP. Das ergibt genau einen Punkt. Alle Punkte gehören zu demselben Werkzeugoffset.

[Seitliche Perspektive auf die Punktwolke wechseln.]

Die Wolke zeigt die im Modell abgetasteten Positionen. Eine dichte Region entsteht, wenn viele der gezogenen Konfigurationen dort landen. Das ist keine Aussage über Positioniergenauigkeit. Eine Lücke kann auch durch die endliche Stichprobe entstehen.

Unsere Punkte unterscheiden weder die Werkzeugorientierungen noch diejenigen Bewegungen, die an einem Hindernis scheitern würden. Für die Pick-and-Place-Aufgabe interessiert uns also zuerst, ob die Stationen in Reichweite liegen. Danach müssen wir fragen, ob der Greifer sie von oben in der gewünschten Ausrichtung erreicht.

## limits · 06:15–07:00

Sechs Drehgelenke geben uns sechs Gelenkfreiheitsgrade. Jedes Gelenk hat im Modell einen zulässigen Winkelbereich. Am Rand des Arbeitsraums bleibt oft weniger Spielraum, um zugleich die Werkzeugausrichtung zu ändern.

Für unsere Station genügt es nicht, mit der Greifermitte den richtigen Punkt zu treffen. Der Greifer muss über dem Werkstück stehen und die Backen müssen zu dessen Flächen ausgerichtet sein. Der dextere Arbeitsraum ist die Menge der Positionen, an denen alle für die jeweilige Definition geforderten Orientierungen erreichbar sind.

[Position und Orientierungsforderung getrennt markieren.]

Selbst bei einer gültigen einzelnen Pose brauchen wir für die Aufgabe einen durchführbaren Weg dorthin. Umgebung und Werkzeug können diesen Weg zusätzlich einschränken.

## fk2r · 07:00–08:25

Wir beginnen mit zwei Drehgelenken in einer Ebene. Der erste Arm ist einen Meter lang. Der zweite ist siebzig Zentimeter lang. Wir messen den ersten Winkel von der waagerechten Achse. Den zweiten Winkel messen wir relativ zum ersten Arm. Gegenüber der Waagerechten hat der zweite Arm daher den Winkel q eins plus q zwei.

[Projektionen der beiden Glieder in zwei Schritten zeigen.]

Jedes Glied trägt eine Strecke in x-Richtung und eine in y-Richtung bei. Für x multiplizieren wir die Gliedlänge mit dem Kosinus ihres absoluten Winkels. Für y verwenden wir den Sinus. Komponenten in derselben Richtung addieren sich. So erhalten wir den Endpunkt.

Nehmen wir fünfunddreißig Grad am ersten Gelenk und fünfundfünfzig Grad am zweiten. Der zweite Arm steht dann senkrecht nach oben. In x-Richtung trägt er null bei. Seine volle Länge kommt in y-Richtung hinzu. Das ist ein einfacher Test für die Formel.

Wenn beide Gelenkwinkel und beide Längen gegeben sind, haben wir Position und Orientierung bestimmt. Diese Rechnung heißt Vorwärtskinematik.

## fk6r · 08:25–10:00

Am sechsachsigen Roboter ist der Rechenweg derselbe. Nur die Bezugssysteme liegen im Raum. Wir starten an der Basis und verfolgen die Transformationen bis zum Handgelenk. Dazu beschreibt je eine Matrix die relative Lage zweier benachbarter Systeme.

[Die Faktoren beim Durchlaufen der Kette einzeln markieren.]

Unsere Spaltenvektoren stehen rechts vom Matrixprodukt. Die Matrix ganz rechts wirkt daher zuerst auf den Punkt, dessen Koordinaten im Werkzeug angegeben sind. In der Schreibweise des Produkts stehen die Faktoren von der Basis zum Werkzeug. So verbindet jede Transformation die Koordinaten des nächstinneren Bezugssystems mit dem davorliegenden.

Die Reihenfolge ist wichtig. Verschiebe ich zuerst einen Punkt und drehe ihn danach um den Ursprung, dreht sich auch sein Verschiebungsvektor mit. Drehe ich erst den Punkt und verschiebe ihn anschließend, wirkt die Verschiebung entlang der ursprünglichen Richtung.

Am Schluss berücksichtigen wir die feste Beziehung vom letzten Gelenk zum TCP. Setzen wir sechs andere Gelenkwinkel ein, entsteht eine andere Werkzeugpose. Dieselbe Rechnung verfolgen wir im Video bei jeder Bewegung und bei jedem Punkt der Arbeitsraumwolke. Für die Station interessiert uns jetzt die umgekehrte Frage.

## ik2r · 10:00–11:10

Jetzt geben wir den Zielpunkt vor. Beim ebenen Arm kann der Ellbogen rechts oder links von der Verbindungslinie zwischen Basis und Ziel liegen. In beiden Zeichnungen trifft der Werkzeugpunkt denselben Punkt. Die Winkel der Glieder und die Ausrichtung des letzten Glieds unterscheiden sich.

[Beide Lösungen einzeln und dann gemeinsam stehen lassen.]

Was passiert, wenn das Ziel weiter als einen Meter siebzig von der Basis entfernt liegt? Beide Glieder hintereinander reichen nur bis zur Summe ihrer Längen. Auch sehr nahe Ziele können bei ungleichen Gliedlängen unerreichbar sein. Hier bleiben bei ganz zurückgefaltetem Arm dreißig Zentimeter Abstand. Damit kennen wir für dieses Modell einen inneren und einen äußeren Grenzradius.

An der äußeren Grenze treffen die beiden Konfigurationen in einer gestreckten Stellung zusammen. Die Unterscheidung zwischen keiner, einer oder mehreren Lösungen entsteht also bereits an einem sehr einfachen Modell.

## ik6r · 11:10–12:15

Am ABB-Modell geben wir eine vollständige Zielpose vor. Die überlagerten Konfigurationen zeigen zwei Möglichkeiten, dieselbe Position und dieselbe Orientierung zu treffen. Die ersten drei Gelenkwinkel stimmen hier überein. Das Handgelenk ist jeweils anders gefaltet.

Die numerische inverse Kinematik startet bei einer geschätzten Konfiguration. Die Vorwärtskinematik liefert die aktuelle Pose. Wir vergleichen sie mit dem Ziel und schätzen mit der Jacobi-Matrix, wie eine kleine Winkeländerung den Fehler verkleinern kann. Ein gedämpftes Ausgleichsverfahren begrenzt die Korrektur. Die Rechnung kontrolliert die Gelenkgrenzen und überprüft die erreichte Pose rückwärts mit der Vorwärtskinematik.

Die Wahl des Startwerts beeinflusst, welche Lösung der Solver findet. Bricht er ab, kennen wir zunächst nur das Ergebnis dieses Versuchs. Den Beweis der Unerreichbarkeit hatten wir eben für den ebenen Arm aus der Geometrie gewonnen.

## singularity · 12:15–13:00

Das Handgelenk nähert sich einer besonderen Stellung. Wenn der fünfte Gelenkwinkel null ist, liegen die vierte und die sechste Drehachse auf derselben Geraden. Dann können diese beiden Gelenke am Werkzeug keine zwei unabhängigen Bewegungsrichtungen mehr erzeugen.

[Koaxiale Achsen in der Endpose stehen lassen.]

Die Jacobi-Matrix ordnet Gelenkgeschwindigkeiten den linearen und rotatorischen Werkzeuggeschwindigkeiten zu. Zwei gleiche Spalten bedeuten Rangverlust. Die Pose selbst ist erreichbar, wie die gezeigte Stellung belegt. In ihrer Nähe kann aber eine gewünschte Werkzeugbewegung große Gelenkgeschwindigkeiten verlangen. Für eine Bahnplanung müssen wir also auch betrachten, was sich entlang des Wegs mit den verfügbaren Bewegungsrichtungen erzeugen lässt.

## dh · 13:00–14:45

Die klassische Denavit-Hartenberg-Konvention legt fest, wie wir Koordinatensysteme an einer Gelenkkette anordnen. Für Gelenk i ist die z-Achse des vorhergehenden Systems die Gelenkachse. Die neue x-Achse folgt der gemeinsamen Normalen zwischen den aufeinanderfolgenden z-Achsen. Bei besonderen Achslagen gibt es Spielraum bei der Frame-Wahl.

[Die vier Faktoren mit denselben Farben wie die Bewegungsrichtungen markieren.]

Zuerst drehen wir um die vorige z-Achse. Dieser Winkel heißt Theta. Dann verschieben wir entlang derselben Achse. Die Strecke heißt d. Als Drittes verschieben wir entlang der jetzt ausgerichteten x-Achse. Die zugehörige Strecke heißt a. Zuletzt drehen wir um diese x-Achse, um die nächste z-Achse auszurichten. Der Winkel heißt Alpha.

Beobachten Sie dabei die kleine Achsentriade. Bei den beiden Verschiebungen ändern sich ihre Richtungen nicht. Bei der letzten Drehung bleibt der Ursprung an derselben Stelle und die Pfeile für y und z ändern ihre Richtung.

Bei einem Drehgelenk ändert sich Theta mit dem Gelenkwinkel. Ein fester Winkeloffset berücksichtigt die Wahl der Nullstellung. Die anderen drei Parameter bleiben für diesen starren Übergang konstant. Wir setzen alle Übergänge in der Reihenfolge der Kette zusammen. So führt die Konvention zu einer einheitlichen Rechenvorschrift.

## dhchain · 14:45–15:30

Hier vergleichen wir die klassischen DH-Frames mit den Frames aus der URDF des ABB-Modells. Deren Zwischenursprünge und Achsen können verschieden liegen. Ein Frame ist eine Wahl des Bezugssystems. Der physische Arm bleibt derselbe.

Wichtig ist deshalb der gemeinsame Vergleichspunkt. Wir verwenden dieselbe Basis, berücksichtigen den festen Übergang zwischen letztem DH-Frame und tool zero und ergänzen in beiden Rechnungen denselben TCP-Offset. Die beiden Werkzeugkoordinatensysteme fallen dann bei denselben Gelenkwinkeln zusammen.

[Überlagerung des TCP halten.]

Der numerische Test vergleicht alle Einträge der Transformationsmatrix. Eine kleine Differenz zwischen diesen beiden Modellrechnungen sagt nichts über die Genauigkeit eines realen Roboters aus.

## ptp · 15:30–16:25

Wir lassen denselben Roboter von einer Startpose zu einer Zielpose fahren. Bei Punkt-zu-Punkt, kurz PTP, bestimmen wir die zugehörigen Gelenkkonfigurationen und interpolieren in diesem Gelenkraum. In unserem Beispiel starten und enden die Achsen gemeinsam. Die Sollwerte in der Mitte folgen jeweils demselben zeitlichen Fortschritt zwischen ihren Anfangs- und Endwinkeln.

Der Werkzeugpunkt entsteht zu jedem Zeitpunkt erst durch die Vorwärtskinematik. Schauen Sie in der Draufsicht auf die Abweichung von der gestrichelten Verbindungslinie. Die räumliche Bahn des Werkzeugs folgt hier einem Bogen, obwohl wir die Gelenkwinkel direkt zwischen ihren Endwerten interpolieren.

Für unsere Aufgabe wäre das zum freien Umsetzen denkbar. Direkt über einer Station wollen wir dagegen die Werkzeugbahn gezielt vorgeben.

## lin · 16:25–17:20

Bei LIN geben wir die Gerade bereits im kartesischen Raum vor. Startpunkt und Zielpunkt legen ihre Lage fest. Ein Fortschrittswert zwischen null und eins bestimmt, wie weit wir auf dieser Geraden sind. Die Werkzeugorientierung bleibt in diesem Beispiel konstant.

Für die Zwischenposen lösen wir wiederholt die inverse Kinematik. Als Startwert nehmen wir jeweils die vorige Gelenkkonfiguration. Damit verfolgen wir in dieser Demonstration einen zusammenhängenden Lösungszweig. Die Gelenkwinkel ändern sich dabei im Allgemeinen unterschiedlich, auch wenn alle Werkzeugpunkte auf derselben Geraden liegen.

[Den Vergleich zwischen gerader Draufsicht und einem Gelenkverlauf wirken lassen.]

Genau dieses Prinzip hilft beim Anheben des Werkstücks: Die gewünschte Hubrichtung wird in der Zelle vorgegeben. Die dazu nötige Zusammenarbeit der Achsen ergibt sich aus dem Modell.

## circ · 17:20–18:15

Bei CIRC beschreiben Start, Zwischenpunkt und Ziel einen Kreisbogen. Die drei Punkte dürfen nicht auf einer Geraden liegen. In unserer Draufsicht markiert der Zwischenpunkt die Seite, auf der der Halbkreis verläuft. Sein Radius beträgt dreißig Zentimeter.

Wir behalten dieselben Endposen wie bei PTP und LIN. Auch hier bleibt die vorgegebene Werkzeugausrichtung entlang des Bogens konstant. Die inverse Kinematik berechnet Gelenkwinkel für die Zwischenposen. Im Modell prüfen wir Abstand zum Kreismittelpunkt und Lage in der Kreisebene anhand der berechneten TCP-Positionen.

Die Geräteansicht macht die koordinierte Armbewegung sichtbar. Die Draufsicht zeigt den geometrischen Unterschied auf einem festen Maßstab. Der konkrete Industrierobotercontroller kann eigene Regeln für Interpolation und Werkzeugorientierung haben.

## trajectory · 18:15–18:30

Die Bahn beschreibt, wo das Werkzeug entlangfährt. Die Trajektorie gibt an, wann es an jeder Stelle ist. Die Winkel- und Geschwindigkeitskurven zeigen, was dieser Zeitablauf für die Achsen bedeutet.

## finale · 18:30–19:15

Zurück an unseren Stationen. Wir fahren den Greifer von oben an, schließen die Backen und heben das Werkstück an. Beim Transfer ändern wir seine Orientierung. Die Ablagepose legt fest, an welchem Punkt und in welcher Ausrichtung es auf der zweiten Station landet.

Die Planung bestimmt den Weg und den Zeitablauf. Die inverse Kinematik übersetzt die Werkzeugposen in Gelenksollwerte. Antriebe und Achsregler setzen die Sollwerte um und erhalten Rückmeldung von den Messsystemen. Unsere Lehrsimulation zeigt den geometrischen Teil. In der echten Zelle kommen Lasten, Kontakt, Kollisionsprüfung und Schutzfunktionen hinzu.

## outro · 19:15–19:30

Wenn Sie eine Roboterbewegung beurteilen, fragen Sie zuerst nach Zielpose, Bahn und Zeitablauf. Prüfen Sie dann, was die Gelenke dafür leisten müssen.

[Quellen- und Abschlusskarte bis zum Ende halten.]
