"""Build the 18-scene DH production timeline from the approved editorial clock."""

import argparse
import json
import math
from copy import deepcopy
from itertools import pairwise
from pathlib import Path

from owli_pipeline.robotics import (
    dh_fk,
    dh_frames,
    direction,
    eye,
    load_irb,
    position,
    rotation,
    translation,
    validate_keyframes,
)
from owli_pipeline.transforms import compose, dh_matrix, rigid_inverse, transform_vector
from owli_pipeline.validation import ROOT, load_episode
from plan import (
    AMBER,
    CYAN,
    HERE,
    MODEL,
    ORANGE,
    PLANAR_ANGLES,
    PLANAR_LENGTHS,
    ZERO,
    board_steps,
    dh_demo_steps,
    frame,
    matrix,
    projection,
    rigid_view,
    segment,
    step,
    vector,
)

RZ = rotation([0, 0, 1], math.pi / 2)
TX = translation([1, 0, 0])
T01 = compose(TX, RZ)
P0 = [1, 1, 0]
Q0 = [0.] * 6
Q90 = [math.pi / 2, *Q0[1:]]
Q3 = [.25, -.25, .48, .2, .65, -.3]
TOOL_OFFSET = .12
PANEL = {"width": 900, "height": 570}
FRONT = projection([2, -3, 5], [.58, .48, .05], 300)
TOP = {"right": [1, 0, 0], "up": [0, 1, 0], "center": [.63, .70, 0], "pixelsPerUnit": 275}


def timed(data, seconds):
    return dict(deepcopy(data), atMs=round(seconds * 1000))


def card(seconds, title, detail, matrices=(), frames=(), segments=(), *, highlight=()):
    data = timed(step(title, detail, matrices, frames, segments), seconds)
    if highlight:
        data["cellHighlights"] = list(highlight)
    return data


def moving(seconds, stop, title, detail, kind, axis, amount, base, *, camera=FRONT, space="local",
           post=None, probe=None, matrix_label="T", label="θ", segments=(), focus=None):
    data = card(seconds, title, detail, segments=segments)
    view = rigid_view(round(stop * 1000), camera, label, matrix_label, kind, axis, amount, base,
                      space=space, post=post)
    if probe:
        view["probe"] = probe
    if focus:
        view["focusCell"] = focus
    data["motionView"] = view
    return data


def pair(data, other):
    return dict(deepcopy(data), comparisonView=deepcopy(other["motionView"]))


def probe(point, input_label, output_label, *, fixed=False):
    return {"vector": point, "w": 1, "inputLabel": input_label, "outputLabel": output_label, "fixed": fixed}


def emphasize(matrix_index=0, **cell):
    return dict(cell, matrix=matrix_index)


def case_motion(data, start, stop, origins=None):
    view = deepcopy(data["motionView"])
    view["endMs"] = round(stop * 1000)
    if origins:
        view["from"] = origins
    return dict(timed(data, start), motionView=view)


def frame_and_rotation(boards):
    cases = {}
    example = boards["frames"][0]
    cases["frames"] = [
        card(0, "Ein fester Punkt p · Frame 1", "Ein Meter entlang der lokalen x-Achse.",
             [example["matrices"][0]], example["frames"], [example["segments"][1]]),
        timed(example, 12),
        moving(24, 33, "Die Beschreibung ändert sich", "p bleibt im Raum. Der lokale Ursprung bewegt sich entlang der Basis-x-Achse.",
               "translate", 0, -.55, T01, space="world", label="Δtₓ", matrix_label="T₀,₁",
               probe=probe(P0, "p⁽⁰⁾", "p⁽¹⁾", fixed=True)),
        moving(34, 41, "Zurück zur Beispielpose", "p bleibt fest. Ziel in Frame 1 ist wieder (1; 0; 0).",
               "translate", 0, .55, compose(translation([-.55, 0, 0]), T01), space="world", label="Δtₓ",
               matrix_label="T₀,₁", probe=probe(P0, "p⁽⁰⁾", "p⁽¹⁾", fixed=True)),
    ]
    axes_rows = [row[:3] for row in RZ[:3]]
    cases["rotation"] = [
        moving(0, 9, "Positive Vierteldrehung um z", "Die aktuelle erste Spalte beschreibt die lokale x-Achse in der Basis.",
               "rotate", 2, math.pi / 2, eye(), matrix_label="T · t = 0", focus=[0, 0],
               camera=projection([3, -1.4, 6], [.02, .10, .02], 600)),
        card(12, "Spalte 1 · die lokale x-Achse", "x₁ = +y₀ · Projektionen (0;1;0)ᵀ.",
             [matrix("Rz(+90°)", axes_rows)], [frame("0", eye()), frame("1", RZ)], highlight=[emphasize(column=0)]),
        card(18, "Spalten 2 und 3", "y₁ = −x₀ und z₁ = z₀.",
             [matrix("Rz(+90°)", axes_rows)], [frame("0", eye()), frame("1", RZ)],
             highlight=[emphasize(column=1), emphasize(column=2)]),
        moving(24, 28, "Drehung um x", "Die x-Achse bleibt erhalten.", "rotate", 0, math.pi / 3, eye(),
               camera=projection([5, 1.8, 1.4], [0, .1, .10], 510), matrix_label="Rx"),
        moving(29, 32, "Drehung um y", "Die y-Achse bleibt erhalten.", "rotate", 1, math.pi / 3, eye(),
               camera=projection([1, -5, 1.7], [.12, 0, .09], 490), matrix_label="Ry"),
        card(33, "RᵀR = I   ·   det R = +1", "Die Spalten sind orthonormal. Die Determinante sichert die Rechtshändigkeit.",
             [matrix("RᵀR", [row[:3] for row in eye()[:3]])]),
    ]
    for index in (0, 3, 4):
        cases["rotation"][index]["motionView"]["rotationOnly"] = True
    cases["rotation"][0]["motionView"]["matrixLabel"] = "Rz"
    return cases


def transforms_and_order(boards):
    cases = {}
    cases["homogeneous"] = [
        moving(0, 8, "Drehen und verschieben", "Der gedrehte Vektor R p erhält die Verschiebung t.",
               "translate", 0, 1, RZ, space="world", label="tₓ", probe=probe([1, 0, 0], "p̃", "p′")),
        card(11, "Zwei Bausteine", "Rotation links · Ursprungsvektor rechts.",
             [matrix("R", [row[:3] for row in T01[:3]]), vector("t [m]", position(T01))],
             highlight=[emphasize(1)]),
        card(20, "Den Punkt um die Eins erweitern", "Die homogene Zeile übernimmt w unverändert.",
             [matrix("T = [R | t]", T01), vector("p̃", [1, 0, 0, 1])],
             highlight=[emphasize(row=3), emphasize(1, row=3)]),
        card(34, "Translation als vierte Spalte", "Die Translation wirkt in der homogenen Rechnung über t · w.",
             [matrix("T₀,₁", T01)], highlight=[emphasize(column=3)]),
        card(45, "T₀,₁ bildet Koordinaten aus 1 nach 0 ab", "Rechter Faktor wirkt zuerst: Tx(1 m) · Rz(90°).",
             [matrix("T₀,₁", T01)], boards["frames"][0]["frames"], boards["frames"][0]["segments"]),
        card(57, "Eine Matrix für beide Vektorarten", "Die nächste Rechnung zeigt, was sich bei w = 0 ändert.",
             [matrix("T₀,₁", T01), vector("p̃", [1, 0, 0, 1])]),
    ]
    products = []
    for i, (start, end, w) in enumerate(((0, 22, 1), (22, 42, 0))):
        for row in range(4):
            at = round(start + row * (end-start)/4, 3)
            words = "Punkt · w = 1" if w else "Freie Richtung · w = 0"
            products.append(dict(card(at, words, "Vier Skalarprodukte. Das rechte Array ist der Eingangsvektor.",
                                      [matrix("T₀,₁", T01), vector("p̃" if w else "ṽ", [1, 0, 0, w])]),
                                 dotProduct={"row": row, "column": 0,
                                             "termTimesMs": [round(at*1000+300+k*800) for k in range(4)]}))
    active = moving(42, 52, "Aktive Bewegung und passive Umrechnung", "Links: derselbe Punkt im Raum. Rechts: derselbe Basisframe.",
                    "translate", 0, 1, RZ, space="world", label="tₓ", matrix_label="Passiv · Frame bewegt sich",
                    probe=probe(P0, "p⁽⁰⁾", "p⁽¹⁾", fixed=True))
    active_rhs = moving(42, 52, "", "", "translate", 0, 1, RZ, space="world", label="tₓ",
                        matrix_label="Aktiv · Punkt bewegt sich", probe=probe([1, 0, 0], "p", "p′"))
    products.append(pair(active, active_rhs))
    cases["point-direction"] = products
    left = moving(0, 8, "Die rechten Faktoren wirken zuerst", "Links wird zuerst verschoben. Rechts wird zuerst gedreht.",
                  "translate", 0, 1, eye(), camera=TOP, matrix_label="Rz · Tx   |   Tx aktiv", label="tₓ")
    right = moving(0, 8, "", "", "rotate", 2, math.pi / 2, eye(), camera=TOP, matrix_label="Tx · Rz   |   Rz aktiv")
    left2 = moving(11, 20, "Dann wirken die linken Faktoren", "Maßstab und Ansicht sind auf beiden Seiten gleich.",
                   "rotate", 2, math.pi / 2, TX, space="world", camera=TOP, matrix_label="Rz · Tx   |   Rz aktiv")
    right2 = moving(11, 20, "", "", "translate", 0, 1, RZ, space="world", camera=TOP,
                    matrix_label="Tx · Rz   |   Tx aktiv", label="tₓ")
    hold = pair(left2, right2)
    hold.update(title="Gleiche Rotation · zwei Ursprungslagen", detail="Rz · Tx: O = (0;1;0) m. Tx · Rz: O = (1;0;0) m.")
    hold["atMs"] = 23_000
    for key in ("motionView", "comparisonView"):
        hold[key]["primitive"]["base"] = compose(RZ, TX) if key == "motionView" else T01
        hold[key]["primitive"]["amount"] = 0
        hold[key]["endMs"] = 25_000
    cases["order"] = [pair(left, right), pair(left2, right2), hold,
                      timed(boards["inverse"][0], 31),
                      card(48, "0 ← 1 ← 2", "Innere Indizes 1 passen zusammen. T₀,₂ beschreibt Frame 2 in Frame 0.",
                           [matrix("T₀,₂", compose(T01, TX))], boards["inverse"][0]["frames"])]
    inverse = rigid_inverse(T01)
    cases["inverse"] = [
        moving(0, 9, "Zuerst den Ursprung abziehen", "p⁽⁰⁾ − t · Die Komponenten zeigen weiterhin in Basisrichtung.",
               "translate", 0, -1, eye(), camera=TOP, space="world", label="−tₓ",
               probe=probe(P0, "p⁽⁰⁾", "p⁽⁰⁾−t")),
        moving(10, 19, "Dann mit Rᵀ zurückdrehen", "Rᵀ(p⁽⁰⁾ − t) liefert die Koordinaten im lokalen System.",
               "rotate", 2, -math.pi / 2, translation([-1, 0, 0]), camera=TOP, space="world",
               probe=probe(P0, "p⁽⁰⁾", "p⁽¹⁾"), matrix_label="T₁,₀"),
        card(21, "Rᵀ und −Rᵀt", "Der Rückweg verwendet den verschobenen Ursprung in den gedrehten Achsen.",
             [matrix("T₁,₀", inverse)], highlight=[emphasize(column=3)]),
        card(32, "Rᵀ erkennt man an den getauschten Spalten und Zeilen", "Die Rücktranslation ist (0;1;0) m.",
             [matrix("R", [row[:3] for row in T01[:3]]),
              matrix("Rᵀ", [row[:3] for row in inverse[:3]])]),
        card(44, "Hinweg und Rückweg", "Aus dem Basispunkt (1;1;0) m wird wieder (1;0;0) m in Frame 1.",
             [vector("p⁽⁰⁾", P0), vector("p⁽¹⁾", transform_vector(inverse, P0))]),
        timed(boards["inverse"][2], 54),
    ]
    return cases


def dh_sections(boards):
    demo, factors = dh_demo_steps(boards)
    example = demo[0]
    example.update(title="Die gemeinsame Normale konstruieren",
                   detail="Variation der Verbindung zwischen den Gelenkachsen.")
    example["motionView"].update(
        solutionDetail="Gemeinsame Normale · kürzeste Verbindung",
        camera=projection([1, -.8, 1.3], [.33, 0, .37], 335),
    )
    dh = {
        "dh-frames": [
            card(0, "Zwei gerichtete Gelenkachsen", "zᵢ₋₁ beschreibt Gelenk i, zᵢ das nächste Gelenk.",
                 segments=example["segments"]),
            case_motion(example, 19, 34),
            card(41, "Gerichtete Maße und Winkel", "Pᵢ und Oᵢ liegen auf den beiden Achsen. xᵢ folgt der Normalen.",
                 [matrix("θ, d, a, α", [[0, .38, .65, 60]])], segments=example["segments"]),
            card(55, "Eine vollständige DH-Zeile", "θ und α in Grad, d und a in Metern.",
                 [dict(matrix("Bei Gelenkstellung null", [[0, .38, .65, 60]]), headers=["θ [°]", "d [m]", "a [m]", "α [°]"])]),
        ],
    }
    parallel, intersect, skew, coax = boards["dh-cases"]
    opposite = dh_matrix(0, .38, .65, math.pi)
    axes = deepcopy(parallel["segments"])
    axes[1]["from"], axes[1]["to"] = axes[1]["to"], axes[1]["from"]
    fixed = {"type": "construction", "endMs": 9500, "from": [[0, 0, -.2], [.65, 0, -.2]],
             "to": [[0, 0, .38], [.65, 0, .38]], "camera": projection([2, -2, 1], [.32, 0, .32], 365),
             "footLabels": ["Pᵢ", "Oᵢ"], "distanceLabel": "a"}
    parallel_motion = card(0, "Gleichgerichtete parallele Achsen", "Die Normale lässt sich entlang beider Achsen verschieben. α = 0°.",
                           [matrix("DH-Zielmatrix", parallel["frames"][1]["transform"])], segments=parallel["segments"][:2])
    parallel_motion["motionView"] = fixed
    coax_motion = card(47, "Koaxial · gemeinsamer Fußpunkt", "Die Wahl entlang der Geraden und die senkrechte x-Richtung bleiben frei.",
                       [matrix("Beispiel", coax["frames"][1]["transform"])], segments=[
                           segment([0, 0, -.5], [0, 0, .92], "#519AE0", "zᵢ₋₁ / zᵢ"),
                           segment([0, 0, -.5], [0, 0, .85], "#519AE0"),
                       ])
    coax_motion["motionView"] = dict(fixed, endMs=59_000, from_=[[0, 0, -.2]]*2, to=[[0, 0, .38]]*2)
    coax_motion["motionView"]["from"] = coax_motion["motionView"].pop("from_")
    dh["dh-cases"] = [
        parallel_motion,
        card(12, "Gegenläufige parallele Achsen", "Abstand a bleibt 0,65 m. Die gerichtete Verdrehung α wird 180°.",
             [matrix("A", opposite)], [frame("vorher", eye()), frame("nachher", opposite)], axes),
        card(23, "Schnitt · gemeinsamer Normalenfuß", "a = 0. Das Kreuzprodukt der beiden z-Richtungen bestimmt x bis auf das Vorzeichen.",
             intersect["matrices"], intersect["frames"],
             [*intersect["segments"], segment([0, 0, .38], [.47, 0, .38], ORANGE, "xᵢ")]),
        card(35, "Windschief · eindeutige kürzeste Verbindung", "Die Normale steht senkrecht auf beiden gerichteten Achsen.",
             skew["matrices"], skew["frames"], skew["segments"]),
        coax_motion,
        moving(60, 67, "Koaxial · Wahl der x-Achse", "x kann um die gemeinsame z-Gerade gedreht werden. Der gewählte Frame wird festgehalten.",
               "rotate", 2, math.pi / 3, coax["frames"][1]["transform"],
               camera=projection([2, -3, 5], [0, .06, .44], 500), matrix_label="Gewählte Pose"),
    ]
    factor_details = (
        "Der Ursprung bleibt fest. x dreht sich in Richtung der gemeinsamen Normalen.",
        "Der Ursprung verschiebt sich in Richtung Pᵢ. Die Orientierung bleibt gleich.",
        "Der Ursprung verschiebt sich entlang der gemeinsamen Normalen in Richtung Oᵢ.",
        "Die neue z-Achse schwenkt um xᵢ. Oᵢ und xᵢ bleiben fest.",
    )
    times = (0, 18, 34, 53)
    dh["dh-factors"] = []
    factors["highlights"] = []
    for i, (src, start, end) in enumerate(zip(demo[1:], times, (*times[1:], 79), strict=True)):
        data = timed(src, start)
        data["detail"] = factor_details[i]
        data["motionView"].update(endMs=(start + 9) * 1000, showTarget=True)
        dh["dh-factors"].append(data)
        factors["highlights"].append({"startMs": start*1000, "endMs": end*1000, "factor": i})
    dh["dh-factors"].append(card(79, "Aᵢ beschreibt Frame i im vorherigen Frame",
                                 "Beim Aufbau des Frames wird jeder relative Faktor rechts angehängt.",
                                 [matrix("Vollständiges Aᵢ", boards["dh-factors"][-1]["matrices"][-1]["rows"])]))
    theta, d, a, alpha = (math.radians(35), .38, .65, math.radians(65))
    symbolic = boards["dh-matrix"][0]["matrices"]
    dh["dh-matrix"] = [
        card(0, "Rotation · erste Spalte", "cθ = cos θ und sθ = sin θ. Die erste Spalte ist xᵢ im vorherigen Frame.",
             symbolic, highlight=[emphasize(column=0)]),
        card(8, "Verdrehung · Spalten 2 und 3", "cα = cos α und sα = sin α.",
             symbolic, highlight=[emphasize(column=1), emphasize(column=2)]),
        card(15, "Weg und Projektionen · letzte Spalte", "a cos θ, a sin θ und d bestimmen den Ursprung.",
             symbolic, highlight=[emphasize(column=3)]),
        moving(23, 33, "Drehgelenk · θ = q + Offset", "Zum aktuellen Gelenkwinkel kommt der feste Offset von −90° hinzu.",
               "rotate", 2, math.radians(20), dh_matrix(-math.pi/2, d, a, alpha), space="world",
               camera=projection([3, -2, 7], [.12, -.45, .35], 430), label="q"),
        moving(38, 46, "Schubgelenk · d = q + Offset", "Zum aktuellen Gelenkweg kommt der feste Offset von 0,28 m hinzu.",
               "translate", 2, .10, dh_matrix(theta, .28, a, alpha), space="world",
               camera=projection([3, -4, 1], [.5, .25, .34], 440), label="q"),
        card(50, "Einheiten und Variablen", "R: θ variabel. P: d variabel. Die übrigen Parameter der jeweiligen Zeile bleiben fest.",
             symbolic),
    ]
    for i in (3, 4):
        dh["dh-matrix"][i]["motionView"]["showTarget"] = True
    return dh, factors


def planar_sections(boards):
    first, _, final = boards["planar-product"]
    l1, l2 = PLANAR_LENGTHS
    q1, q2 = PLANAR_ANGLES
    base = first["matrices"][0]["rows"]
    lines = [segment(ZERO, position(base), ORANGE)]
    table = boards["planar-table"][0]["matrices"][0]
    symbol = [["c₁₂", "−s₁₂", 0, "L₁c₁+L₂c₁₂"], ["s₁₂", "c₁₂", 0, "L₁s₁+L₂s₁₂"], [0, 0, 1, 0], [0, 0, 0, 1]]
    arm = [
        moving(0, 12, "Positives z zeigt aus der Ebene", "Erstes Drehgelenk · konstante Gliedlänge L₁ = 1 m.",
               "rotate", 2, q1, eye(), camera=TOP, post=translation([l1, 0, 0]), label="q₁", matrix_label="T₀,₁"),
        card(15, "Parallele z-Achsen und zwei Gliedlängen", "Beide Versätze d und beide Verdrehungen α sind null.",
             [table], final["frames"], final["segments"], highlight=[emphasize(row=0)]),
        moving(23, 39, "Zweiter Winkel relativ zum ersten Glied", "q₁ bleibt fest. Die Winkelsumme beschreibt die Orientierung in der Basis.",
               "rotate", 2, q2, base, camera=TOP, post=translation([l2, 0, 0]), label="q₂", segments=lines,
               matrix_label="T₀,₂"),
        card(43, "DH-Zeile 2", "Der Werkzeugframe am letzten Glied verwendet dieselbe positive z-Richtung.",
             [table], final["frames"], final["segments"], highlight=[emphasize(row=1)]),
        card(54, "Denkpause · Welche Anteile hat das zweite Glied?",
             "Betrachte den Basiswinkel q₁ + q₂ und die Achsen der Ebene.",
             frames=final["frames"], segments=final["segments"]),
    ]
    product = [
        card(0, "Zwei Einzelmatrizen", "Die erste Translationsspalte ist in der Basis, die zweite zunächst in Frame 1 beschrieben.",
             first["matrices"], highlight=[emphasize(column=3), emphasize(1, column=3)]),
        card(10, "Die Rotationsblöcke führen auf q₁ + q₂", "Bevor man die Wege addiert, müssen sie in dieselbe Basis umgerechnet werden.",
             first["matrices"]),
        dict(card(19, "y aus Zeile 2 und Spalte 4", "Element (2,4) · Die Rechnung arbeitet mit ungerundeten Operanden.",
                  first["matrices"]), dotProduct={"row": 1, "column": 3, "termTimesMs": [20_000, 24_000, 30_000, 34_000]}),
        card(47, "Vollständiges symbolisches Produkt", "c₁₂ = cos(q₁+q₂) und s₁₂ = sin(q₁+q₂).",
             [matrix("T₀,₂", symbol), final["matrices"][0]]),
        moving(65, 78, "Unabhängige trigonometrische Projektion", "q₁ = 30° · x = L₁ cos q₁ + L₂ cos(q₁+q₂) · y = L₁ sin q₁ + L₂ sin(q₁+q₂)",
               "rotate", 2, q2, base, camera=TOP, post=translation([l2, 0, 0]), label="q₂",
               matrix_label="T₀,₂", segments=lines, focus=[1, 3]),
    ]
    arm[0]["motionView"].update(postLabel="Gelenk 2", showTarget=True, postCallout="left")
    for item in (arm[2], product[-1]):
        item["motionView"].update(showTarget=True, planarAngleLabel="q₁ + q₂", postCallout="left")
    return {"planar-table": arm, "planar-product": product}


def cad_sections(boards, chain):
    tool0 = rotation([0, 0, 1], math.pi)
    tcp_offset = translation([0, 0, TOOL_OFFSET])
    table = boards["abb-table"][0]["matrices"][0]
    fs = [eye(), *dh_frames(Q0)]
    origins = list(map(position, fs))
    cad = {
        "intro": [
            card(0, "Sechs Drehgelenke", "Die Gelenke bewegen das Werkzeug in eine berechnete Modellpose."),
            card(12, "Position und Orientierung", "Das Achsenkreuz am Werkzeug zeigt die Orientierung des TCP.",
                 [vector("TCP in der Basis [m]", position(dh_fk(Q3, TOOL_OFFSET)))]),
            card(28, "Vorwärtskinematik", "Aus sechs Gelenkwinkeln entsteht eine vollständige Werkzeugpose.",
                 [vector("q [rad]", Q3), matrix("T₀,TCP", dh_fk(Q3, TOOL_OFFSET))]),
        ],
        "abb-table": [
            card(0, "Nullpose · A1 und A2", "Die erste gemeinsame Normale beginnt 0,615 m über dem Basisursprung.", [table],
                 highlight=[emphasize(row=0)]),
            card(15, "Zeile 1 · entlang der Basis-x-Achse", "Der Abstand zwischen den Achsen beträgt 0,100 m. Die Verdrehung ist −90°.",
                 [table], highlight=[emphasize(row=0)]),
            card(29, "Zeile 2 · Schulter und Ellbogen", "Die parallelen Achsen liegen 0,705 m auseinander. Offset θ₂ = −90°.",
                 [table], highlight=[emphasize(row=1)]),
            card(48, "Sechs Zeilen des Lehrmodells", "θᵢ = qᵢ + Offsetᵢ · Tabellenwerte in Metern und Grad.", [table]),
            card(63, "Zwei Frame-Wahlen · dieselbe Gelenkachse", "URDF-Joint-Frame und DH-Frame 1 gehören zur gleichen Achse A2.",
                 [matrix("DH-Frame 1", fs[1]), matrix("URDF-Pivot A2", chain.frames(Q0)[0][1])]),
        ],
        "abb-chain": [
            *[card(i*5, f"Frame {i+1} in der Basis", f"θ{i+1} = q{i+1} + Offset. Der aktive Faktor erweitert die Kette.",
                   [matrix(f"T₀,{i+1}", fs[i+1])]) for i in range(6)],
            card(30, "6 → tool0", "Die 180°-Drehung um z ändert die Orientierung am selben Ursprung.",
                 [matrix("T₆,tool0", tool0)]),
            card(44, "tool0 → TCP", "Die Werkzeugspitze liegt 0,12 m entlang des positiven Werkzeug-z.",
                 [matrix("Ttool0,TCP", tcp_offset)]),
            card(57, "T₀,TCP · vollständiges Produkt", "Die ersten drei Spalten des Rotationsblocks sind die Werkzeugachsen.",
                 [matrix("T₀,TCP", dh_fk(Q0, TOOL_OFFSET))]),
        ],
        "abb-check": [
            card(0, "Gelenkwinkel null", "Die Pose ergibt sich aus der Modellgeometrie.",
                 [matrix("T₀,TCP", dh_fk(Q0, TOOL_OFFSET))]),
            dict(card(11, "Nur A1 bewegt sich", "Die z-Koordinate bleibt gleich. Die Position und Orientierung drehen sich mit der Basis."),
                 rotationMotion={"label": "T₀,TCP", "axis": "z", "endMs": 21_000,
                                 "angleRad": math.pi/2, "base": dh_fk(Q0, TOOL_OFFSET)}),
            card(23, "A1 hält bei +90°", "Das Matrizenergebnis stimmt mit der unabhängigen URDF-FK überein.",
                 [matrix("Klassische DH", dh_fk(Q90, TOOL_OFFSET)), matrix("URDF", chain.fk(Q90))]),
            card(29, "Mehrere aktive Gelenke", "Die gültige Modellpose wird auf einer gemeinsamen Gelenkzeit angefahren."),
            card(39, "Modellpose · DH und URDF", "Verglichen werden alle 16 Einträge. Das ist eine Kontrolle der Modellrechnung.",
                 [matrix("Klassische DH", dh_fk(Q3, TOOL_OFFSET)), matrix("URDF", chain.fk(Q3))]),
        ],
        "outro": [
            card(0, "Von der Geometrie zur Pose", "Bezugssysteme → gerichtete DH-Parameter → Einzelmatrizen → Werkzeugpose.",
                 [matrix("T₀,TCP", dh_fk(Q3, TOOL_OFFSET))]),
            card(15, "Rechnung unabhängig prüfen", "Formelsammlung · Übungen · Musterlösungen · Python-Beispiel"),
            card(20, "Denavit-Hartenberg verstehen", "ABB IRB 2400 · ROS-Industrial / ABB · Apache 2.0"),
        ],
    }
    axis_names = ("z₀ / A1", "z₁ / A2", "z₂ / A3", "z₃ / A4", "z₄ / A5", "z₅ / A6")
    def axis(i):
        start = origins[i]
        vector = direction(fs[i], [0, 0, 1])
        return segment([x-.20*v for x,v in zip(start, vector, strict=True)],
                       [x+.38*v for x,v in zip(start, vector, strict=True)], CYAN, axis_names[i])
    poses = {
        "intro": ([0, 10], [Q0, Q3]),
        "abb-table": ([0, 8], [Q0, Q0]),
        "abb-chain": ([0, 8], [Q0, Q0]),
        "abb-check": ([0, 11, 21, 29, 39], [Q0, Q0, Q90, Q90, Q3]),
        "outro": ([0, 8], [Q3, Q3]),
    }
    overlays = {
        "abb-table": [
            {"start": 0, "end": 15, "lines": [axis(0), axis(1), segment(ZERO, [0, 0, .615], AMBER, "d₁ = 0,615 m")]},
            {"start": 15, "end": 29, "lines": [axis(0), axis(1), segment([0, 0, .615], origins[1], AMBER, "a₁ = 0,100 m")]},
            {"start": 29, "end": 48, "lines": [axis(1), axis(2), segment(origins[1], origins[2], AMBER, "a₂ = 0,705 m")]},
            {"start": 63, "end": 85, "frames": [frame("DH 1", fs[1]), frame("URDF A2", chain.frames(Q0)[0][1])]},
        ],
        "abb-chain": [
            *[{"start": i*5, "end": (i+1)*5, "lines": [axis(i)], "frames": [frame(f"DH {i+1}", fs[i+1])]}
              for i in range(6)],
            {"start": 30, "end": 44, "frames": [frame("tool0", chain.frames(Q0)[1])]},
            {"start": 44, "end": 57, "lines": [segment(position(chain.frames(Q0)[1]),
                                                        position(chain.fk(Q0)), AMBER, "0,12 m")]},
        ],
    }
    cad["intro"][0]["notes"] = ["Sechs Gelenkwinkel", "Position und Orientierung am TCP"]
    cad["outro"][-2]["notes"] = ["Formelsammlung", "Übungen und Musterlösungen", "Ausführbares Python-Beispiel"]
    return cad, poses, overlays


def quiz(boards):
    inverse = rigid_inverse(T01)
    parallel = boards["dh-cases"][0]
    return [
        card(0, "Selbstkontrolle 1 · Wie lautet der Rückweg?", "In Frame 0 gegeben. Wie lauten die Koordinaten in Frame 1?",
             [matrix("T₀,₁", T01), vector("p⁽⁰⁾", [*P0, 1])]),
        card(17, "Lösung · T₁,₀ = T₀,₁⁻¹", "Translation abziehen. Dann mit Rᵀ zurückdrehen.",
             [matrix("T₁,₀", inverse), vector("p⁽¹⁾", [*transform_vector(inverse, P0), 1])]),
        card(26, "Selbstkontrolle 2 · Wie lautet die DH-Zeile?",
             "Gleichgerichtete z-Achsen · d entlang +z und a entlang +x bestimmen. Beide x-Achsen zeigen vorwärts.",
             [dict(matrix("Gegeben", [["?", .38, .65, "?"]]), headers=["θ [°]", "d [m]", "a [m]", "α [°]"])],
             parallel["frames"], parallel["segments"]),
        card(49, "Lösung · θ = α = 0°", "d und a sind positiv. Bei entgegengesetztem zweitem z gilt α = 180°.",
             [dict(matrix("DH-Zeile", [[0, .38, .65, 0]]), headers=["θ [°]", "d [m]", "a [m]", "α [°]"])],
             parallel["frames"], parallel["segments"]),
        dict(card(61, "Prüfliste", "Kontrolle vor der Vorwärtskinematik"),
             notes=["Abbildungsrichtung und Faktorfolge prüfen", "Gelenk i um zᵢ₋₁ ansetzen", "Vorzeichen und Nullstellungs-Offsets prüfen"]),
        dict(card(66, "Prüfliste", "Kontrolle vor der Vorwärtskinematik"),
             notes=["Grad und Radiant korrekt umrechnen", "tool0 und TCP ergänzen", "Durchgehend dieselbe DH-Konvention verwenden"]),
    ]


def retime(scene, clock, motion, overlays):
    """Warp nearby beats by independent, strictly monotone narration word anchors."""
    if not clock:
        return
    span = scene["endMs"] - scene["startMs"]
    anchors = [(0, 0), *[(int(nominal), actual) for nominal, actual in clock.items()
                          if nominal != "0"], (span, span)]
    if not all(a < b and u < v for (a, u), (b, v) in pairwise(anchors)):
        raise ValueError(f"Narration anchors out of order: {scene['id']}")

    def move(ms):
        for (start, new), (end, target) in pairwise(anchors):
            if start <= ms <= end:
                return round(new + (target-new)*(ms-start)/(end-start))
        raise ValueError(f"Outside the scene clock: {ms}")

    for data in scene["mathBoard"]["steps"]:
        data["atMs"] = move(data["atMs"])
        for name in ("motionView", "comparisonView", "rotationMotion"):
            if name in data:
                data[name]["endMs"] = move(data[name]["endMs"])
        if dot := data.get("dotProduct"):
            dot["termTimesMs"] = [move(ms) for ms in dot["termTimesMs"]]
    for beat in scene.get("transformProduct", {}).get("highlights", []):
        beat["startMs"], beat["endMs"] = move(beat["startMs"]), move(beat["endMs"])
    if motion:
        motion[0][:] = [move(round(seconds*1000))/1000 for seconds in motion[0]]
    for overlay in overlays:
        overlay["start"], overlay["end"] = (move(round(overlay[k]*1000))/1000 for k in ("start", "end"))


def build(assets, *, audio=None, captions=None, anchors=None, variant=None):
    boards = board_steps()
    chain = load_irb(MODEL, TOOL_OFFSET)
    dh, dh_factors = dh_sections(boards)
    cad, motions, overlays = cad_sections(boards, chain)
    all_steps = {**frame_and_rotation(boards), **transforms_and_order(boards), **dh,
                 **planar_sections(boards), **cad, "quiz": quiz(boards)}
    data = load_episode(HERE / "episode.json")
    data["variant"] = variant or ("review-1" if audio else "visuelle-animatic")
    if audio:
        data["audio"] = audio.resolve().relative_to(ROOT).as_posix()
        data["captions"] = json.loads(captions.read_text(encoding="utf-8"))
    plan = {"tcpOffset": TOOL_OFFSET, "scenes": [], "motions": {}, "motionTimes": {}, "trails": {}, "mathCadScenes": {}}
    for scene in data["scenes"]:
        identifier = scene["id"]
        scene["mathBoard"] = {"steps": all_steps.pop(identifier)}
        span = (scene["endMs"] - scene["startMs"])/1000
        if identifier == "dh-factors":
            scene["transformProduct"] = dh_factors
        if identifier == "abb-chain":
            times = [(i*5, (i+1)*5) for i in range(6)] + [(30, 44), (44, 57)]
            scene["transformProduct"] = {
                "left": "T", "factors": ["A₁", "A₂", "A₃", "A₄", "A₅", "A₆", "T₆,tool0", "Ttool0,TCP"],
                "accent": CYAN, "highlights": [{"startMs": start*1000, "endMs": end*1000, "factor": i}
                                              for i,(start,end) in enumerate(times)],
            }
        retime(scene, (anchors or {}).get(identifier), motions.get(identifier), overlays.get(identifier, []))
        if identifier not in cad:
            continue
        times, poses = motions[identifier]
        validate_keyframes(chain, poses, times, identifier)
        tcp = [dh_fk(pose, TOOL_OFFSET) for pose in poses]
        for pose, value in zip(poses, tcp, strict=True):
            if max(abs(x-y) for a,b in zip(value,chain.fk(pose),strict=True) for x,y in zip(a,b,strict=True)) > 1e-8:
                raise ValueError(f"Robot poses disagree: {identifier}")
        asset = (assets / f"{identifier}.glb").resolve().relative_to(ROOT).as_posix()
        scene.update(type="model", layout="teaching", asset=asset)
        scene["mathBoard"]["cadPanel"] = PANEL
        plan["scenes"].append([identifier, span])
        plan["motions"][identifier] = poses
        plan["trails"][identifier] = [position(value) for value in tcp]
        plan["motionTimes"][identifier] = {identifier: times}
        plan["mathCadScenes"][identifier] = {
            "tcpFrames": tcp, "panel": PANEL, "axisLabel": identifier == "abb-check",
            "camera": [[0, 35, 3.65, .95], [.35, 50, 3.65, .89], [1, 68, 3.65, .96]],
            "overlays": overlays.get(identifier, []),
        }
    if all_steps:
        raise ValueError("Unassigned production scenes")
    return data, plan


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--assets", required=True, type=Path)
    parser.add_argument("--audio", type=Path)
    parser.add_argument("--captions", type=Path)
    parser.add_argument("--anchors", type=Path)
    parser.add_argument("--variant", choices=["review-1", "review-final"])
    args = parser.parse_args()
    if args.variant and not args.audio:
        parser.error("A named review variant requires approved audio")
    if args.audio and (not args.captions or not args.anchors):
        parser.error("Narration requires reviewed captions and word anchors")
    clock = json.loads(args.anchors.read_text(encoding="utf-8")) if args.anchors else None
    data, plan = build(args.assets, audio=args.audio, captions=args.captions, anchors=clock, variant=args.variant)
    args.assets.mkdir(parents=True, exist_ok=True)
    for name,value in (("plan.json", plan), (f"episode-{data['variant']}.json", data)):
        path = args.assets / name
        encoded = json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
        if path.exists() and path.read_text(encoding="utf-8") != encoded:
            raise ValueError(f"Input variant already used: {path}")
        path.write_text(encoded, encoding="utf-8")
    load_episode(path)
    print(path)


if __name__ == "__main__":
    main()
