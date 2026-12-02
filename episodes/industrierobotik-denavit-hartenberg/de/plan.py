"""Generate the silent mathematical animatic or a 75 s reference from the editorial clock."""
import argparse
import json
import math
from copy import deepcopy
from itertools import pairwise
from pathlib import Path

from owli_pipeline.robotics import (
    IRB2400_DH,
    cross,
    dh_fk,
    dh_frames,
    eye,
    load_irb,
    norm,
    position,
    rotation,
    translation,
    validate_keyframes,
)
from owli_pipeline.transforms import compose, dh_factors, dh_matrix, rigid_inverse, transform_vector
from owli_pipeline.validation import ROOT, load_episode

HERE = Path(__file__).resolve().parent
MODEL = ROOT / "assets/models/abb-irb2400/abb-irb2400.urdf"
OUT = ROOT / "data/scene-assets/industrierobotik-denavit-hartenberg"
CYAN, AMBER, ORANGE = "#68DCE5", "#D99239", "#E47B36"
ZERO = [0., 0., 0.]
DH_EXAMPLE = (math.radians(35), .38, .65, math.radians(65))
PLANAR_ANGLES = (math.radians(30), math.radians(60))
PLANAR_LENGTHS = (1., .7)


def fmt(value):
    if abs(value) < .0005:
        value = 0.
    return f"{value:.3f}".rstrip("0").rstrip(".").replace(".", ",").replace("-", "−")


def matrix(label, rows):
    return {"label": label, "rows": [list(row) for row in rows]}


def vector(label, values):
    return matrix(label, [[v] for v in values])


def frame(label, transform):
    return {"label": label, "transform": transform}


def segment(a, b, color=AMBER, label=None):
    item = {"from": list(a), "to": list(b), "color": color}
    if label:
        item["label"] = label
    return item


def chain_segments(frames):
    points = [position(t) for t in frames]
    return [segment(a, b, ORANGE) for a, b in pairwise(points) if a != b]


def step(title, detail, matrices=(), frames=(), segments=()):
    return {"title": title, "detail": detail, "matrices": list(matrices),
            "frames": list(frames), "segments": list(segments)}


def board_steps():
    r90 = rotation([0, 0, 1], math.pi/2)
    tx = translation([1, 0, 0])
    t = compose(tx, r90)
    p = [1., 0., 0.]
    target = transform_vector(t, p)
    inverse = rigid_inverse(t)
    base = frame("0", eye())
    moved = frame("1", t)
    a1, a2 = (dh_matrix(q, 0, length, 0) for q, length in zip(PLANAR_ANGLES, PLANAR_LENGTHS, strict=True))
    planar = compose(a1, a2)
    planar_frames = [eye(), a1, planar]
    pf = [frame(str(i), x) for i, x in enumerate(planar_frames)]
    ps = chain_segments(planar_frames)
    factors = dh_factors(*DH_EXAMPLE)
    dh = compose(*factors)
    chain = load_irb(MODEL, .12)
    examples = [[0.]*6, [math.pi/2, 0, 0, 0, 0, 0], [.25, -.25, .48, .2, .65, -.3]]
    tool = compose(rotation([0, 0, 1], math.pi), translation([0, 0, .12]))
    table = matrix("Klassische DH",
                   [[i, math.degrees(o), d, a, math.degrees(alpha)]
                    for i, (o, d, a, alpha) in enumerate(IRB2400_DH, 1)])
    table["headers"] = ["i", "Offset [°]", "d [m]", "a [m]", "α [°]"]
    generic = [
        ("Rz(θ)", "θ = 35° · Drehung um z des vorherigen Frames"),
        ("Tz(d)", "d = 0,38 m · Verschiebung entlang z"),
        ("Tx(a)", "a = 0,65 m · Verschiebung entlang der neuen x-Achse"),
        ("Rx(α)", "α = 65° · Drehung um die neue x-Achse"),
    ]
    factor_steps = []
    previous = eye()
    for (name, detail), factor in zip(generic, factors, strict=True):
        current = compose(previous, factor)
        factor_steps.append(step(name, detail, [matrix(name, factor), matrix("Teilprodukt", current)],
                                 [frame("vorher", previous), frame("nachher", current)],
                                 [segment(position(previous), position(current))] if position(previous) != position(current) else []))
        previous = current
    cases = []
    for name, a, alpha in [("Parallel", .65, 0), ("Schneidend", 0, math.pi/3),
                           ("Windschief", .65, math.pi/3), ("Koaxial", 0, 0)]:
        other = dh_matrix(0, .38, a, alpha)
        foot = [0, 0, .38]
        lines = [segment([0, 0, -.35], [0, 0, .95], "#519AE0", "z vorher"),
                 segment(transform_vector(other, [0, 0, -.65]), transform_vector(other, [0, 0, .65]), "#519AE0", "z neu")]
        lines.append(segment(foot, position(other), ORANGE, "a" if a else "a = 0"))
        detail = ("a = 0; " if not a else "a ist der Abstand entlang der gemeinsamen Normalen; ")
        detail += "Frame-Wahl nicht eindeutig." if alpha == 0 else "x steht senkrecht auf beiden Achsen."
        cases.append(step(name, detail, [matrix("Beispiel A", other)], [base, frame("i", other)], lines))
    abb = []
    for q in examples:
        if not chain.valid(q):
            raise ValueError("Invalid ABB example")
        actual, expected = dh_fk(q, .12), chain.fk(q)
        residual = max(abs(a-b) for x,y in zip(actual, expected, strict=True) for a,b in zip(x,y, strict=True))
        if residual > 1e-8:
            raise ValueError("ABB DH/URDF mismatch")
        fs = [eye(), *dh_frames(q), actual]
        abb.append(step("q = (" + ", ".join(fmt(math.degrees(v)) for v in q) + ")°",
                        "DH und URDF: max. Matrixelement-Differenz " + f"{residual:.2e}" + " (Modellvergleich)",
                        [matrix("T Basis,TCP", actual)], [frame("0", fs[0]), frame("TCP", actual)], chain_segments(fs)))
    symbol = [["cθ", "−sθ cα", "sθ sα", "a cθ"], ["sθ", "cθ cα", "−cθ sα", "a sθ"],
              ["0", "sα", "cα", "d"], ["0", "0", "0", "1"]]
    return {
        "intro": [step("Sechs Winkel → eine Pose", "Ziel: Position und Orientierung aus der Geometrie bestimmen.",
                       [vector("q [rad]", examples[2])], [base])],
        "frames": [step("Derselbe Punkt in zwei Frames", "T₀,₁ überführt Koordinaten aus 1 nach 0.",
                        [vector("P in Frame 1", p), vector("P in Frame 0", target)], [base, moved],
                        [segment(ZERO, target, CYAN, "P⁽⁰⁾"), segment(position(t), target, AMBER, "P⁽¹⁾")])],
        "rotation": [step("Spalten sind Einheitsachsen", "RᵀR = I und det R = +1; hier Rz(90°).",
                          [matrix("Rz", [row[:3] for row in r90[:3]])], [base, frame("R", r90)]),
                     step("Rotation um x", "Die x-Achse bleibt erhalten.",
                          [matrix("Rx", [row[:3] for row in factors[3][:3]])], [base, frame("Rx", factors[3])])],
        "homogeneous": [step("R und t in einer Matrix", "T = [R t; 0ᵀ 1] · starre Transformation.",
                             [matrix("T₀,₁", t)], [base, moved]),
                        step("Einheitliche lineare Rechnung", "Die vierte Koordinate eines euklidischen Punkts ist hier 1.",
                             [matrix("T₀,₁", t), vector("P̃⁽¹⁾", [*p, 1])], [base, moved])],
        "point-direction": [step("Punkt: w = 1", "Rotation und Translation wirken.", [vector("Eingang", [*p, 1]), vector("Ergebnis", [*target, 1])],
                                 [base, moved], [segment(position(t), target, AMBER)]),
                            step("Richtung: w = 0", "Translation wirkt nicht auf einen freien Richtungsvektor.",
                                 [vector("Eingang", [*p, 0]), vector("Ergebnis", [*transform_vector(t, p, point=False), 0])],
                                 [base, frame("Richtung", r90)], [segment(ZERO, transform_vector(t, p, point=False), AMBER)])],
        "order": [step("Rz · Tx", "Rechter Faktor wirkt zuerst auf den Spaltenvektor.",
                       [matrix("Rz Tx", compose(r90, tx))], [base, frame("Ergebnis", compose(r90, tx))]),
                  step("Tx · Rz", "Gleiche Operationen, anderer Ursprung: (1,0,0) statt (0,1,0).",
                       [matrix("Tx Rz", t)], [base, moved]),
                  step("Nichtkommutativität", "Zwei Endlagen mit identischer Orientierung, aber verschiedener Position.",
                       [matrix("Rz Tx", compose(r90, tx)), matrix("Tx Rz", t)],
                       [frame("Rz Tx", compose(r90, tx)), frame("Tx Rz", t)])],
        "inverse": [step("T₀,₂ = T₀,₁ T₁,₂", "Benachbarte Bezugssysteme müssen zusammenpassen.",
                         [matrix("T₀,₁", t), matrix("T₁,₂", tx)], [base, moved, frame("2", compose(t, tx))]),
                    step("T₁,₀ = T₀,₁⁻¹", "Rückweg mit Rᵀ und −Rᵀt.", [matrix("Inverse", inverse)], [base, moved],
                         [segment(target, position(t), AMBER)]),
                    step("Kontrolle", "T · T⁻¹ = I", [matrix("Produkt", compose(t, inverse))])],
        "dh-frames": [step("zᵢ₋₁ ist Gelenkachse i", "xᵢ liegt auf der gemeinsamen Normalen; Oᵢ auf zᵢ.", frames=[base, frame("i", dh)]),
                      cases[2]],
        "dh-cases": cases,
        "dh-factors": factor_steps,
        "dh-matrix": [step("Aᵢ = Rz · Tz · Tx · Rx", "cθ = cos θ, sθ = sin θ; analog α.", [matrix("Klassische DH-Matrix", symbol)]),
                      step("Drehgelenk: θ = q + Offset", "Beispiel: q = 20°, Offset = −90°, also θ = −70°. d, a, α konstant.",
                           [matrix("R-Gelenk", dh_matrix(math.radians(-70), .38, .65, math.radians(65))) ]),
                      step("Schubgelenk: d = q + Offset", "Beispiel: q = 0,10 m, Offset = 0,28 m, also d = 0,38 m. θ, a, α konstant.",
                           [matrix("P-Gelenk", dh)])],
        "planar-table": [step("Zwei parallele Drehachsen", "a₁ = 1 m, a₂ = 0,7 m; dᵢ = αᵢ = 0.",
                              [dict(matrix("DH-Tabelle", [[1,30,0,1,0],[2,60,0,.7,0]]), headers=["i", "θ [°]", "d [m]", "a [m]", "α [°]"])], pf, ps)],
        "planar-product": [step("A₁ und A₂", "q₂ ist relativ zu Glied 1.", [matrix("A₁", a1), matrix("A₂", a2)], pf, ps),
                           step("Zeile 2 · Spalte 4", "0,5 · 0,35 + √3/2 · 0,7√3/2 + 0,5 = 1,2 m",
                                [matrix("A₁: Zeile 2", [a1[1]]), vector("A₂: Spalte 4", [row[3] for row in a2])], pf, ps),
                           step("T₀,₂ = A₁ A₂", "Kontrolle: x = 0,866 m, y = 1,200 m, Orientierung 90°.",
                                [matrix("T₀,₂", planar)], pf, ps)],
        "abb-table": [step("Sechs Zeilen aus dem versionierten Modell", "θᵢ = qᵢ + Offsetᵢ; Zeile 2 hat −90° Offset.", [table]),
                      step("Tool ist ein zusätzlicher fester Faktor", "T₆,TCP = Rz(π) Tz(0,12 m).", [matrix("T₆,TCP", tool)])],
        "abb-chain": [step("DH-Zwischenframes bei q = 0", "Frame-Ursprünge sind nicht zwingend URDF-Gelenkorte.",
                           frames=[frame(str(i), v) for i,v in enumerate([eye(), *dh_frames(examples[0])])],
                           segments=chain_segments([eye(), *dh_frames(examples[0])])),
                      abb[0]],
        "abb-check": abb,
        "quiz": [step("Selbstkontrolle", "Ein Punkt ist in Frame 0 gegeben. Wie berechnet man seine Koordinaten in Frame 1?",
                      [matrix("T₀,₁", t), vector("P⁽⁰⁾", [*target,1])]),
                 step("Lösung: inverse Transformation", "T₁,₀ = T₀,₁⁻¹; die Rücktransformation ergibt (1,0,0).",
                      [matrix("T₁,₀", inverse), vector("P⁽¹⁾", [*transform_vector(inverse,target),1])]),
                 step("Welche DH-Zeile?", "Zwei gleichgerichtete z-Achsen, Abstand 0,65 m, Fußpunkt bei z = 0,38 m, x nach +x: θ? d? a? α?"),
                 step("Lösung: θ = 0°, d = 0,38 m, a = 0,65 m, α = 0°", "Für diese Frame-Wahl; bei entgegengesetztem z wäre α = π.",
                      [matrix("A", dh_matrix(0, .38, .65, 0))])],
        "outro": [step("Geometrie → DH-Tabelle → Einzelmatrizen → TCP", "Konvention, Einheiten, Offset und Tool prüfen. Dann unabhängig gegen Geometrie oder URDF validieren.")],
    }


def build_manifest(reference=False):
    data = load_episode(HERE / "episode.json")
    boards = board_steps()
    scenes = data["scenes"]
    if set(boards) != {scene["id"] for scene in scenes}:
        raise ValueError("Storyboard and boards differ")
    if reference:
        durations = {"point-direction": 20_000, "dh-factors": 30_000, "planar-product": 25_000}
        scenes = [deepcopy(s) for s in scenes if s["id"] in durations]
        cursor = 0
        for scene in scenes:
            scene["startMs"] = cursor
            cursor += durations[scene["id"]]
            scene["endMs"] = cursor
        data.update(scenes=scenes, durationMs=cursor)
    data["variant"] = "referenz" if reference else "animatic"
    for scene in scenes:
        steps = boards[scene["id"]]
        span = scene["endMs"] - scene["startMs"]
        scene["mathBoard"] = {"steps": [dict(s, atMs=span*i//len(steps)) for i,s in enumerate(steps)]}
    return data


def product_study():
    """A 20 s motion study for one element of the planned 2R matrix product."""
    manifest = load_episode(HERE / "episode.json")
    scene = deepcopy(next(s for s in manifest["scenes"] if s["id"] == "planar-product"))
    first, _, result = board_steps()["planar-product"]
    first = dict(first, atMs=0, frames=[], segments=[],
                 detail="Element (2, 4) · Angezeigte Operanden auf drei Nachkommastellen gerundet.",
                 dotProduct={"row": 1, "column": 3, "termTimesMs": [3500, 6200, 8900, 11600]})
    result = dict(result, atMs=15000)
    scene.update(startMs=0, endMs=20000, mathBoard={"steps": [first, result]})
    return dict(manifest, durationMs=20000, variant="produkt-studie", scenes=[scene])


def cad_reference(asset_dir, *, seconds=15, panel=None):
    """One real CAD/math panel proof: A1 from 0 to +90°, remaining joints fixed."""
    identifier = "dh-cad-reference"
    chain = load_irb(MODEL, .12)
    times = [0., 4., 8.]
    poses = [[angle, 0, 0, 0, 0, 0] for angle in (0., math.pi/4, math.pi/2)]
    validate_keyframes(chain, poses, times, identifier)
    tcp = [dh_fk(q, .12) for q in poses]
    for q, expected in zip(poses, tcp, strict=True):
        if max(abs(a-b) for x,y in zip(chain.fk(q), expected, strict=True)
               for a,b in zip(x,y, strict=True)) > 1e-8:
            raise ValueError("CAD reference DH/URDF mismatch")
    # Same linear q1 clock in GLB and board, no matrix-element interpolation.
    board = step("A₁: Drehung um z₀", "Aktiver Faktor A₁; die TCP-Matrix folgt derselben Gelenkuhr.")
    board.update(atMs=0, rotationMotion={"label": "T Basis,TCP", "axis": "z", "endMs": 8000, "angleRad": math.pi/2, "base": tcp[0]})
    asset = (asset_dir / (identifier + ".glb")).resolve().relative_to(ROOT).as_posix()
    manifest = load_episode(HERE / "episode.json")
    end_ms = seconds * 1000
    board_props = {"steps": [board]}
    if panel:
        board_props["cadPanel"] = panel
    manifest.update(variant="cad-referenz", durationMs=end_ms, scenes=[{
        "id": identifier, "type": "model", "layout": "teaching", "asset": asset,
        "startMs": 0, "endMs": end_ms, "heading": "ABB IRB 2400 · Vorwärtskinematik",
        "mathBoard": board_props,
        "transformProduct": {"left": "T", "factors": ["A₁", "A₂", "A₃", "A₄", "A₅", "A₆", "Tool"],
                             "accent": CYAN, "highlights": [{"startMs": 0, "endMs": end_ms, "factor": 0}]},
    }])
    plan = {"scenes": [[identifier, seconds]], "tcpOffset": .12, "motions": {identifier: poses},
            "motionTimes": {identifier: {identifier: times}},
            "trails": {identifier: [position(t) for t in tcp]},
            "mathCad": {"id": identifier, "tcpFrames": tcp}}
    if panel:
        plan["mathCad"]["panel"] = panel
        plan["mathCad"]["camera"] = [[0, 40, 3.7, .93], [.4, 51, 3.7, .88], [1, 68, 3.7, .98]]
    return manifest, plan


def projection(view, center, scale):
    def unit(v):
        return [x / norm(v) for x in v]

    right = unit(cross([0, 0, 1], view))
    return {"right": right, "up": unit(cross(view, right)), "center": center, "pixelsPerUnit": scale}


def rigid_view(end_ms, camera, label, matrix_label, kind, axis, amount, base, *, space="local", post=None):
    primitive = {"kind": kind, "axis": axis, "amount": amount, "base": base, "space": space}
    if post is not None:
        primitive["post"] = post
    return {"type": "rigid", "endMs": end_ms, "camera": camera, "valueLabel": label,
                "matrixLabel": matrix_label, "primitive": primitive}


def probe_steps():
    camera = projection([2, -3, 5], [.85, .45, .05], 300)
    rz = rotation([0, 0, 1], math.pi / 2)
    point = rigid_view(3200, camera, "θ", "T", "rotate", 2, math.pi / 2, eye())
    shift = rigid_view(7900, camera, "tₓ", "T", "translate", 0, 1, rz, space="world")
    direction = rigid_view(13_300, camera, "tₓ", "T", "translate", 0, 1, rz, space="world")
    for view, w, label in ((point, 1, "p"), (shift, 1, "p"), (direction, 0, "v")):
        view["probe"] = {"vector": [1, 0, 0], "w": w, "inputLabel": label+"̃", "outputLabel": label+"′"}
    return [
        dict(step("Punkt · w = 1", "Die Drehung ändert die Komponenten des ausgewerteten Punkts."),
             atMs=0, motionView=point),
        dict(step("Punkt · w = 1", "T = Tₓ(tₓ) · Rz(90°)    ·    p′ = R p + t"), atMs=4400, motionView=shift),
        dict(step("Freie Richtung · w = 0", "Dieselbe Translation · Der Richtungspfeil v′ = R v bleibt unverändert."),
             atMs=9900, motionView=direction),
    ]


def dh_demo_steps(boards):
    wind = deepcopy(boards["dh-cases"][2])
    p, o = (wind["segments"][2][key] for key in ("from", "to"))
    start = [wind["segments"][0]["from"], wind["segments"][1]["to"]]
    wind.update(atMs=0, title="Die gemeinsame Normale",
                detail="Kürzeste Verbindung zweier windschiefer Gelenkachsen · a = 0,65 m.",
                frames=[], segments=wind["segments"][:2])
    wind["matrices"][0]["label"] = "Zielmatrix · θ = 0°, α = 60°"
    wind["segments"][0]["label"] = "zᵢ₋₁"
    wind["segments"][1]["label"] = "zᵢ"
    wind["motionView"] = {
        "type": "construction", "endMs": 3100, "from": start, "to": [p, o],
        "camera": projection([2, -1.4, .45], [.33, .0, .35], 290),
        "footLabels": ["Pᵢ", "Oᵢ"], "distanceLabel": "a",
    }
    theta, d, a, alpha = DH_EXAMPLE
    shots = [
        (4700, 7000, 8500, "rotate", 2, theta, "θ", [3,-1.4,6], [.03,.12,.02], 660,
         "Um zᵢ₋₁ drehen", "Ursprung bleibt fest · x richtet sich auf die gemeinsame Normale aus."),
        (8500, 10800, 12300, "translate", 2, d, "d", [5,-1.7,1.3], [0,.08,.34], 635,
         "Entlang zᵢ₋₁ verschieben", "Der Ursprung erreicht Pᵢ · Die Orientierung bleibt gleich."),
        (12300, 14600, 16100, "translate", 0, a, "a", [1,-4,2.1], [.28,.19,.46], 640,
         "Entlang des neuen xᵢ verschieben", "Der Ursprung erreicht Oᵢ · a wird entlang der Normalen abgetragen."),
        (16100, 18400, 20000, "rotate", 0, alpha, "α", [5,2.1,1.6], [.59,.39,.42], 680,
         "Um das neue xᵢ drehen", "Die neue z-Achse schwenkt um xᵢ · Oᵢ und xᵢ bleiben fest."),
    ]
    base = eye()
    highlights = []
    steps = [wind]
    for index, (at, stop, until, kind, axis, value, label, view, center, scale, title, detail) in enumerate(shots):
        motion = rigid_view(stop, projection(view, center, scale), label, "Teilprodukt", kind, axis, value, base)
        steps.append(dict(step(title, detail), atMs=at, motionView=motion))
        highlights.append({"startMs": at, "endMs": until, "factor": index})
        base = boards["dh-factors"][index]["frames"][-1]["transform"]
    params = {"left": "Aᵢ", "factors": ["Rz(θ)", "Tz(d)", "Tx(a)", "Rx(α)"], "accent": CYAN, "highlights": highlights}
    return steps, params


def build_demonstrator(asset_dir):
    boards = board_steps()
    dh_steps, product_highlights = dh_demo_steps(boards)
    product = product_study()["scenes"][0]["mathBoard"]["steps"][0]
    product["dotProduct"]["termTimesMs"] = [1750, 3600, 5450, 7300]
    post = translation([PLANAR_LENGTHS[1], 0, 0])
    arm_base = boards["planar-product"][0]["matrices"][0]["rows"]
    tcp = rigid_view(16600, {"right": [1,0,0], "up": [0,1,0], "center": [.68,.74,0], "pixelsPerUnit": 285},
                     "q₂", "T₀,₂", "rotate", 2, PLANAR_ANGLES[1], arm_base, post=post)
    tcp["focusCell"] = [product["dotProduct"]["row"], product["dotProduct"]["column"]]
    arm = dict(step("Trigonometrische Gegenprobe", "q₁ = 30°    ·    x = L₁ cos q₁ + L₂ cos(q₁+q₂)    ·    y = L₁ sin q₁ + L₂ sin(q₁+q₂)",
                    segments=[segment(ZERO, position(arm_base), ORANGE)]), atMs=11000, motionView=tcp)
    manifest, plan = cad_reference(asset_dir, seconds=20, panel={"width": 900, "height": 570})
    rob = manifest["scenes"][0]
    rob.update(startMs=55000, endMs=75000, heading="ABB IRB 2400 · Sechs Faktoren und Werkzeug")
    rob["mathBoard"]["steps"][0].update(title="Gelenkwinkel q₁", detail="Die TCP-Matrix folgt derselben Gelenkzeit wie das CAD-Modell.")
    q = plan["motions"][rob["id"]][-1]
    expected = load_irb(MODEL, plan["tcpOffset"]).fk(q)
    dh_tcp = plan["mathCad"]["tcpFrames"][-1]
    rob["mathBoard"]["steps"].append(dict(
        step("A1 hält bei +90°", "Vollständiger TCP-Abgleich bei identischer Basis und identischem Werkzeug.",
             matrices=[matrix("Klassische DH", dh_tcp), matrix("URDF", expected)]), atMs=12_000,
    ))
    rob["transformProduct"].update(factors=["A₁","A₂","A₃","A₄","A₅","A₆","T₆,tool0","Ttool0,TCP"])
    scenes = [
        ("probe", 0, 15_000, "Punkt und Richtung", probe_steps()),
        ("classical-dh", 15_000, 35_000, "Klassische Denavit-Hartenberg-Konvention", dh_steps),
        ("planar-product", 35_000, 55_000, "2R · Vom Matrixprodukt zur Werkzeugpose", [product, arm]),
    ]
    manifest.update(variant="demonstrator", durationMs=75_000, scenes=[
        {"id": name, "type": "title", "startMs": start, "endMs": end, "heading": title, "mathBoard": {"steps": steps}}
        for name, start, end, title, steps in scenes
    ] + [rob])
    manifest["scenes"][1]["transformProduct"] = product_highlights
    return manifest, plan


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--reference", action="store_true")
    mode.add_argument("--cad-reference", action="store_true")
    mode.add_argument("--product-study", action="store_true")
    mode.add_argument("--demonstrator", action="store_true")
    parser.add_argument("--output-dir", type=Path, default=OUT)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    if args.cad_reference or args.demonstrator:
        generator = build_demonstrator if args.demonstrator else cad_reference
        data, plan = generator(args.output_dir)
        (args.output_dir / "plan.json").write_text(json.dumps(plan, allow_nan=False)+"\n", encoding="utf-8")
    elif args.product_study:
        data = product_study()
    else:
        data = build_manifest(args.reference)
    target = args.output_dir / f'episode-{data["variant"]}.json'
    target.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False)+"\n", encoding="utf-8")
    load_episode(target)
    print(target)


if __name__ == "__main__":
    main()
