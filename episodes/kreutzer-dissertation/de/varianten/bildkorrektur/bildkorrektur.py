"""Revidierte Bildregie und Vektorgrafiken auf Basis der freigegebenen Folge."""

import json
import sys
from copy import deepcopy
from pathlib import Path
from xml.etree import ElementTree as xml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from diagramme import AMBER, BACKGROUND, MUTED, TEAL, TEXT, page, panel, text
from grafiken import arrow, dot, line, note, path, rectangle, title

APPROVED = Path("assets/approved/kreutzer-dissertation")
OUT = APPROVED / "bildkorrektur"
MODELS = Path("data/scene-assets/kreutzer-dissertation")
SVG = "{http://www.w3.org/2000/svg}"
ROSE = "#ff605b"


def write_graphic(name, heading, lead, body, source):
    (OUT / f"{name}.svg").write_text(page(heading, lead, body, source), encoding="utf-8")


def svg_edit(name, changes):
    source = (APPROVED / f"{name}.svg").read_text(encoding="utf-8")
    for old, new in changes:
        if source.count(old) != 1:
            raise ValueError(f"Eindeutiger Eintrag fehlt in {name}: {old}")
        source = source.replace(old, new, 1)
    xml.fromstring(source)
    (OUT / f"{name}.svg").write_text(source, encoding="utf-8")


def single_profile(x, y, slope=1.0, shift=0.0):
    return [
        (x + shift, y),
        (x + 93 + shift, y),
        (x + 168 + shift, y - 53 * slope),
        (x + 306 + shift, y - 53 * slope),
    ]


def scanner_diagrams():
    ways = [
        panel(56, 205, 1088, 344),
        title(88, 252, "Der Scanner nimmt bei der Fahrt einzelne Profile auf"),
        path([(144, 405), (338, 387), (587, 380), (822, 357), (1062, 347)], TEAL, 5),
        path([(144, 436), (338, 424), (587, 402), (822, 395), (1062, 370)], AMBER, 5, "11 7"),
        note(104, 307, "Sollbahn · durchgezogen", TEAL),
        note(104, 342, "Istbahn · gestrichelt", AMBER),
        line(822, 363, 822, 389, MUTED, 2),
        line(815, 363, 828, 363, MUTED, 2),
        line(815, 389, 828, 389, MUTED, 2),
        note(712, 475, "Abweichung schematisch vergrößert"),
    ]
    write_graphic(
        "bahn-anfang",
        "Präzision während der Fahrt",
        "Der Sensor auf dem Roboter muss für jedes Profil räumlich eingeordnet werden.",
        ways,
        "Nach Kreutzer 2016 · Abb. 6 und 12, S. 20 und 38",
    )
    profiles = [
        panel(56, 199, 530, 352),
        panel(613, 199, 530, 352),
        title(83, 253, "Richtig zugeordnete Profile"),
        title(640, 253, "Falsch positionierte Profile"),
    ]
    offsets = [0, 15, -17, 29, -12]
    for index, offset in enumerate(offsets):
        y = 355 + 26 * index
        profiles.append(path(single_profile(115 + index * 6, y), TEAL, 4))
        profiles.append(path(single_profile(670 + index * 6, y, shift=offset), ROSE, 4, "9 5"))
    profiles.extend(
        [
            note(84, 518, "Aus den Profilen entsteht eine Oberfläche."),
            note(641, 518, "Gleiche Form, falsche räumliche Lage."),
        ]
    )
    write_graphic(
        "scanprofile",
        "Ein Lichtschnitt ergibt ein Profil",
        "Der Roboter führt den Scanner über das Werkstück.",
        profiles,
        "Werkstück schematisch · Registrierung nach Kreutzer 2016, Abb. 12, S. 38",
    )
    geometry = [
        panel(56, 199, 530, 350),
        panel(613, 199, 530, 350),
        title(83, 253, "Wo befindet sich der Scanner?"),
        title(641, 253, "Wie ist er ausgerichtet?"),
        arrow(255, 397, 389, 397, TEAL),
        arrow(255, 397, 255, 294, TEAL),
        arrow(255, 397, 175, 462, TEAL),
        dot(255, 397, 8, AMBER),
        rectangle(811, 342, 145, 70, "none", MUTED),
        (
            f'<rect x="811" y="342" width="145" height="70" fill="none" stroke="{TEAL}" '
            'stroke-width="3" transform="rotate(-27 883.5 377)"/>'
        ),
        dot(883.5, 377, 8, AMBER),
        note(84, 511, "Position im Raum"),
        note(641, 511, "Drehung um die Raumachsen"),
    ]
    write_graphic(
        "position-und-orientierung",
        "Die sechs Freiheitsgrade einer Pose",
        "Zur Position kommt die Orientierung des Sensors.",
        geometry,
        "Kreutzer 2016 · Kap. 2.3, S. 23–34",
    )
    overview = [panel(56, 199, 1088, 345)]
    for x, heading, detail in [
        (90, " Kamerabilder ", "Zielmarken erkennen"),
        (465, "Räumlicher Bezug", "Ortsfeste Referenzen"),
        (840, "6D-Pose", "Position und Orientierung"),
    ]:
        overview.extend(
            [
                panel(x, 285, 264, 131),
                text(x + 132, 339, heading.strip(), 24, TEAL, 700, "middle"),
                text(x + 132, 377, detail, 17, MUTED, 500, "middle"),
            ]
        )
    overview.extend([arrow(366, 349, 451, 349), arrow(743, 349, 826, 349)])
    write_graphic(
        "cpms-prinzip",
        "Kamerabasiertes Pose-Messsystem",
        "CPMS bestimmt die räumliche Pose aus beobachteten Referenzen.",
        overview,
        "Kreutzer 2016 · Abb. 10 und 13, S. 36 und 39",
    )


def diagram_corrections():
    svg_edit(
        "belichtungszeit",
        [('x="682" y="354"', 'x="682" y="331"'), ('x="682" y="434"', 'x="682" y="409"')],
    )
    svg_edit("bahngenauigkeit", [('x="1000" y="401"', 'x="959" y="436"')])
    svg_edit(
        "latenz",
        [
            ('x="414" y="356" width="377"', 'x="352" y="356" width="498"'),
            ('x="455" y="391"', 'x="601" y="391"'),
            ('text-anchor="start">Bilder auswerten', 'text-anchor="middle">Bilder auswerten'),
        ],
    )
    body = [
        panel(56, 206, 1088, 350),
        title(89, 258, "Von der Bewegungsrichtung zur Wirkung im Bild"),
        rectangle(85, 317, 295, 107, BACKGROUND),
        rectangle(460, 317, 285, 107, BACKGROUND),
        rectangle(825, 317, 289, 107, BACKGROUND),
        text(232, 380, "Kleine Poseänderung", 22, TEAL, 650, "middle"),
        text(602, 362, "Jakobimatrix", 28, TEXT, 700, "middle"),
        text(602, 393, "Lokaler Zusammenhang", 20, MUTED, 400, "middle"),
        text(969, 380, "Änderung im Bild", 22, AMBER, 650, "middle"),
        arrow(392, 371, 444, 371),
        arrow(757, 371, 811, 371),
        note(90, 500, "Die Singulärwertzerlegung zeigt schwach beobachtbare Richtungen."),
    ]
    write_graphic(
        "jakobimatrix",
        "Kamerageometrie und Beobachtbarkeit",
        "Die Analyse basiert auf dem linearisierten Modell.",
        body,
        "Nach Kreutzer 2016 · Kap. 7.4, S. 174–179",
    )


def model(row, name, start=None, end=None):
    row.update(type="model", asset=(MODELS / f"{name}.glb").as_posix())
    if start is not None and end is not None:
        row["modelPlayback"] = {"startMs": start, "endMs": end}


def diagram(row, name):
    row.update(type="diagram", asset=(OUT / f"{name}.svg").as_posix())
    row.pop("modelPlayback", None)
    row.pop("annotations", None)


def caption(message, begin, end, x, y, style="note", width=None):
    value = {"text": message, "startMs": begin, "endMs": end, "x": x, "y": y, "style": style}
    if width is not None:
        value["width"] = width
    return value


def replace_rows(episode):
    scenes = {r["id"]: r for r in episode["scenes"]}
    intro = scenes["zelle-soll-ist"]
    second = deepcopy(intro)
    second.update(id="bahnen-einleitung", startMs=20528, heading="Soll- und Istbahn")
    diagram(second, "bahn-anfang")
    episode["scenes"].insert(episode["scenes"].index(intro) + 1, second)
    intro["endMs"] = 20528
    model(intro, "scanner-anfang", 0, 13940)
    intro["heading"] = "Lichtschnittscanner am Industrieroboter"
    intro["annotations"] = [
        caption("Roboter mit Lichtschnittscanner", 0, 13945, 4.4, 7.5, "label"),
        caption("Beispielhaftes Werkstück\nZwei Ebenen mit Schräge", 4802, 13945, 4.4, 18.7),
    ]

    scan = scenes["scan-im-raum"]
    model(scan, "scanner-nah", 2200, 9000)
    scan["annotations"] = [
        caption("Laserlinie auf dem Werkstück", 0, 6870, 4.4, 7.5, "label"),
        caption("Die Linie folgt der Form des Werkstücks.", 1300, 6870, 4.4, 18.0),
    ]
    diagram(scenes["scanlinien-registrieren"], "scanprofile")
    model(scenes["vom-werkstueck-zur-dissertation"], "scanner-anfang", 2100, 8700)
    diagram(scenes["position-und-ausrichtung"], "position-und-orientierung")
    diagram(scenes["cpms-uebersicht"], "cpms-prinzip")

    for name in (
        "abb-roboter-ueber-dem-werkstueck",
        "werkzeug-in-bewegung",
        "abtastung-in-der-linie",
    ):
        model(scenes[name], "scan-mit-cpms")
    for name in (
        "auge-in-hand",
        "werkzeugflansch-im-detail",
        "ortsfeste-marken",
        "lichtquelle-am-messkopf",
        "zusaetzliche-komponenten",
        "fazit-messzelle",
    ):
        model(scenes[name], "flansch-frei")
    model(scenes["pose-aus-kamerabildern"], "pose-frei")

    eye = scenes["auge-in-hand"]
    for annotation in eye["annotations"]:
        if annotation["text"] == "Lichtschnittscanner":
            annotation.update(y=46, endMs=14372)
        if annotation["text"] == "Ortsfeste Zielmarken":
            annotation.update(x=13.5, y=31)
    pose = scenes["pose-aus-kamerabildern"]
    for annotation in pose["annotations"]:
        if annotation["text"] == "Zeitstempel für jede Pose · Berechnung zeitverzögert":
            annotation.update(x=13.5, y=35, text="Zeitgestempelte Pose\nBerechnung zeitverzögert")
        elif annotation["text"] in ("Position", "Orientierung"):
            annotation["x"] = 13.5
    for name in ("ortsfeste-marken", "zusaetzliche-komponenten", "fazit-messzelle"):
        for annotation in scenes[name]["annotations"][1:]:
            annotation["x"] = 13.5

    for name in (
        "geometrie-des-gesamtsystems",
        "targets-weltkoordinaten",
        "referenzmarken-im-raum",
        "kalibrierpose",
    ):
        model(scenes[name], "kalibrierung-frei")
        for index, annotation in enumerate(scenes[name]["annotations"]):
            annotation["y"] = [5.1, 13.6, 18.9][index]
    scenes["geometrie-des-gesamtsystems"]["annotations"][2]["text"] = (
        "Zielmarken im\nWeltkoordinatensystem"
    )
    scenes["referenzmarken-im-raum"]["annotations"][1]["text"] = (
        "Bekannte Zielmarken\nals räumlicher Bezug"
    )

    for name, graphic in (
        ("wiederholgenauigkeit", "bahngenauigkeit"),
        ("mit-led-impuls", "belichtungszeit"),
        ("analyse-jakobimatrix", "jakobimatrix"),
        ("rechenzeit", "latenz"),
    ):
        copy = scenes[name].get("annotations")
        diagram(scenes[name], graphic)
        if copy:
            scenes[name]["annotations"] = copy
    scenes["gradient"]["annotations"][0]["y"] = 76.4
    for name in ("einordnung-korrektur", "fazit-stoereinfluesse"):
        scenes[name]["annotations"][0].update(x=4.7, y=26)
    for name in ("inline-fertigung", "ausblick-produktion"):
        scenes[name]["annotations"][0].pop("width", None)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    scanner_diagrams()
    diagram_corrections()
    episode = json.loads((HERE.parents[1] / "episode.json").read_text(encoding="utf-8"))
    episode["variant"] = "bildkorrektur"
    replace_rows(episode)
    (HERE / "episode.json").write_text(
        json.dumps(episode, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
