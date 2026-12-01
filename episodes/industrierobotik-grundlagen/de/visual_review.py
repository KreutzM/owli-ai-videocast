"""Visual beats keyed to words in the approved recording."""

import re
from itertools import pairwise

BEATS = {
    "chain": [
        ("Sichtbar bleiben", "Vom Gehäuse zu Gelenkorten und Gliedern"),
        ("Jedes Glied ist starr", "Starres Glied · ein relativer Drehwinkel pro Gelenk"),
        ("Beobachten Sie am Ellbogen", "A3 dreht · die nachfolgenden Glieder bewegen sich mit"),
        ("Das Handgelenk behält", "Die Winkel im Handgelenk bleiben relativ zum Unterarm konstant"),
        ("Die Entfernung und Ausrichtung", "Feste Geometrie · veränderliche Gelenkwinkel"),
    ],
    "frames": [
        ("Roboterbasis hat", "Welt und Basis · Ursprung und Achsen am Sockel"),
        ("Ist der Sockel", "Bei Versatz oder Drehung beschreibt eine Transformation die Basis in der Welt"),
        ("Die markierten Gelenk", "Gelenkframe · seine Achsen bewegen sich mit der Kette"),
        ("Ihr gemeinsamer Anfang", "X, Y und Z beginnen am Ursprung des jeweiligen Frames"),
        ("Von der Basis aus", "Werkzeugursprung · derselbe Punkt in zwei Bezugssystemen"),
        ("Koordinaten null", "Im Werkzeugframe hat der eigene Ursprung die Koordinaten (0, 0, 0)"),
        ("Eine Transformation rechnet", "Koordinatenwechsel · rechtshändige Systeme, Meter und Radiant"),
    ],
    "tcp": [
        ("Sehen Sie auf den Punkt", "Fester TCP-Punkt · nur die Orientierung der Triade ändert sich"),
        ("In der homogenen", "R · Rotationsblock links oben"),
        ("Rechts daneben", "p · Positionsvektor rechts oben"),
        ("Die untere Zeile", "Homogene Koordinaten · untere Zeile (0, 0, 0, 1)"),
    ],
    "fk2r": [
        ("ersten Winkel von", "q₁ von der x-Achse messen"),
        ("relativ zum ersten Arm", "q₂ relativ zur Richtung von Glied 1 messen"),
        ("Jedes Glied trägt", "Jedes Glied liefert eine x- und eine y-Komponente"),
        ("Für x multiplizieren", "x-Komponenten aus den Kosinustermen"),
        ("Für y verwenden", "y-Komponenten aus den Sinustermen"),
        ("Komponenten in derselben", "Gleichgerichtete Komponenten addieren"),
        ("Nehmen wir fünfunddreißig", "Kontrollbeispiel mit 35° und 55°"),
        ("Wenn beide Gelenkwinkel", "Aus zwei Gelenkwinkeln folgen Position und Orientierung"),
    ],
    "fk6r": [
        ("Wir starten an der Basis", "A₁ · relative Transformation an Gelenk 1"),
        ("Transformationen bis zum Handgelenk", "A₃ · benachbarte Bezugssysteme entlang der Kette"),
        ("eine Matrix die relative", "A₅ · relativer Übergang im Handgelenk"),
        ("Unsere Spaltenvektoren", "Produkt in Basisrichtung lesen · Spaltenvektor rechts"),
        ("rechts wirkt daher zuerst", "Auf einen Werkzeugpunkt wirkt der rechte Faktor zuerst"),
        ("der Basis zum Werkzeug", "A₁ bis A₆ verbinden benachbarte Bezugssysteme"),
        ("Die Reihenfolge ist wichtig", "T und R vertauschen ändert im Allgemeinen das Ergebnis"),
        ("Drehe ich erst den Punkt", "Nach einer Drehung wirkt die folgende Verschiebung entlang der ursprünglichen Richtung"),
        ("Am Schluss berücksichtigen", "Der feste Werkzeugfaktor führt vom letzten Frame zum TCP"),
        ("Setzen wir sechs andere", "Hier ändert sich A3 · nachfolgende Frames und TCP bewegen sich"),
        ("Dieselbe Rechnung verfolgen", "Dieselbe Vorwärtsrechnung liefert die Punkte des Arbeitsraums"),
    ],
    "singularity": [
        ("auf derselben Geraden", "Eine gemeinsame Achsgerade · A4 und A6"),
        ("zwei unabhängigen Bewegungsrichtungen", "A4 und A6 liefern am TCP dieselbe momentane Bewegungsrichtung"),
        ("Die Jacobi Matrix ordnet", "J(q) q̇ gibt lineare und rotatorische Werkzeuggeschwindigkeit"),
        ("Zwei gleiche Spalten", "J₍·,4₎ = J₍·,6₎  ⇒  Rang J < 6"),
        ("Die Pose selbst ist erreichbar", "Die Pose ist erreichbar · eine unabhängige momentane Richtung fehlt"),
        ("große Gelenkgeschwindigkeiten", "Nahe der Singularität können große Gelenkgeschwindigkeiten nötig werden"),
    ],
    "dh": [
        ("Für Gelenk i", "zᵢ₋₁ ist die Achse von Gelenk i"),
        ("Die neue x Achse", "xᵢ liegt auf der gemeinsamen Normalen"),
        ("Spielraum bei der Frame Wahl", "Besondere Achslagen lassen mehrere gültige Frame-Wahlen zu"),
        ("Zuerst drehen", "Rz(θᵢ) · Drehung um zᵢ₋₁"),
        ("Dann verschieben", "Tz(dᵢ) · Verschiebung entlang zᵢ₋₁"),
        ("Als Drittes", "Tx(aᵢ) · Verschiebung entlang xᵢ"),
        ("Zuletzt drehen", "Rx(αᵢ) · Drehung um xᵢ"),
        ("Beobachten Sie dabei", "Beim Verschieben bleibt die Ausrichtung der Triade erhalten"),
        ("bei der letzten Drehung", "Bei Rx(αᵢ) bleibt der Ursprung fest"),
        ("Bei einem Drehgelenk", "θᵢ = qᵢ + fester Winkeloffset"),
        ("Die anderen drei Parameter", "dᵢ, aᵢ und αᵢ bleiben im starren Modell konstant"),
        ("alle Übergänge in der Reihenfolge", "Aᵢ = Rz(θᵢ) · Tz(dᵢ) · Tx(aᵢ) · Rx(αᵢ)"),
    ],
    "ptp": [
        ("Bei Punkt zu Punkt", "Start- und Zielkonfiguration im Gelenkraum"),
        ("In unserem Beispiel", "Die sechs Achsen starten und enden gemeinsam"),
        ("Die Sollwerte in der Mitte", "Gleicher zeitlicher Fortschrittsparameter für alle Gelenke"),
        ("Der Werkzeugpunkt entsteht", "Vorwärtskinematik berechnet die resultierende TCP-Bahn"),
        ("Schauen Sie in der Draufsicht", "Gestrichelt · direkte Verbindung der Endpunkte"),
        ("Die räumliche Bahn", "PTP · räumlicher Abstand zur LIN-Strecke aus FK-Punkten"),
        ("Für unsere Aufgabe", "Freies Umsetzen · über der Station folgt eine vorgegebene TCP-Bahn"),
    ],
    "lin": [
        ("Startpunkt und Zielpunkt", "Zwei Punkte bestimmen die Gerade"),
        ("Die Werkzeugorientierung bleibt", "Orientierung bleibt im Beispiel konstant"),
        ("Für die Zwischenposen", "Inverse Kinematik berechnet die Gelenkwerte der Zwischenposen"),
        ("Als Startwert nehmen", "Die vorige Lösung ist Startwert des nächsten IK-Schritts"),
        ("Die Gelenkwinkel ändern", "Auch bei gerader TCP-Bahn ändern sich die Gelenkwinkel unterschiedlich"),
        ("Genau dieses Prinzip", "Vorgegebene Hubrichtung beim Anheben"),
    ],
    "circ": [
        ("Die drei Punkte dürfen", "Start, Zwischenpunkt und Ziel bestimmen die Kreisebene"),
        ("Sein Radius beträgt", "Kreisradius im Beispiel · 0,30 m"),
        ("Auch hier bleibt", "Gleiche Endposen · konstante Werkzeugorientierung"),
        ("Die inverse Kinematik", "IK übersetzt Stützposen in Gelenkwinkel"),
        ("Im Modell prüfen", "Rückprüfung · Kreisradius und Abstand zur Kreisebene"),
        ("Die Geräteansicht", "Koordinierte Gelenkbewegung · Draufsicht im gemeinsamen Maßstab"),
        ("Der konkrete Industrierobotercontroller", "Ein realer Controller kann eigene Interpolationsregeln verwenden"),
    ],
    "finale": [
        ("Die Planung bestimmt", "Zielpose → Bahn und Zeitablauf"),
        ("Die inverse Kinematik", "Werkzeugposen → IK → Gelenksollwerte"),
        ("Antriebe und Achsregler", "Gelenksollwerte → Antriebe und Achsregelung"),
        ("Unsere Lehrsimulation", "Geometrisches Lehrmodell · Lasten, Kontakt und Schutzfunktionen separat prüfen"),
    ],
}


def align_visual_beats(scenes, words):
    result = {}
    start = 0
    for scene, seconds, *_ in scenes:
        end = start + round(seconds * 1000)
        if scene in BEATS:
            pairs = [(token, word["startMs"] - start) for word in words
                     if start <= word["startMs"] < end
                     for token in re.findall(r"\w+", word["text"].casefold())]
            tokens = [token for token, _ in pairs]
            beats = []
            index = 0
            for phrase, label in BEATS[scene]:
                needle = re.findall(r"\w+", phrase.casefold())
                match = next((i for i in range(index, len(tokens)) if tokens[i:i+len(needle)] == needle), None)
                if match is None:
                    raise ValueError(f"Missing aligned visual beat for {scene}: {phrase}")
                beats.append([pairs[match][1], label])
                index = match + len(needle)
            if any(a[0] >= b[0] for a, b in pairwise(beats)):
                raise ValueError(f"Nonmonotonic visual beats: {scene}")
            result[scene] = beats
        start = end
    return result
