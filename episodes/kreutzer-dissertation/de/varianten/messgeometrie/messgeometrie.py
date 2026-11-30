"""Messgeometrie und Bildkorrekturen auf Basis der vorigen Fassung."""

import argparse
import json
from pathlib import Path
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent
APPROVED = Path("assets/approved/kreutzer-dissertation")
MODELS = Path("data/scene-assets/kreutzer-dissertation")


def trajectory_diagram():
    source = APPROVED / "bildkorrektur" / "bahngenauigkeit.svg"
    target = APPROVED / "messgeometrie" / source.name
    svg = source.read_text(encoding="utf-8")
    svg = svg.replace('x="959" y="436"', 'x="742" y="482"')
    svg = svg.replace("Istbahn · gestrichelt", "Mittlere Istbahn · gestrichelt")
    svg = svg.replace(
        "</g></svg>",
        '<path d="M747 409h12m-6 0v29m-6 0h12m-6 4v20" '
        'fill="none" stroke="#f5fbfc" stroke-width="2"/></g></svg>',
    )
    ET.fromstring(svg)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(svg, encoding="utf-8")
    return target.as_posix()


def set_model(scene, name, playback=None):
    scene["asset"] = (MODELS / f"messgeometrie-{name}.glb").as_posix()
    if playback is not None:
        start_ms, end_ms = playback
        scene["modelPlayback"] = {"startMs": start_ms, "endMs": end_ms}


def set_scenes(episode):
    scenes = {row["id"]: row for row in episode["scenes"]}
    models = {
        "zelle-soll-ist": "scanner-anfang",
        "vom-werkstueck-zur-dissertation": "scanner-anfang",
        "scan-im-raum": "scanner-nah",
        "abb-roboter-ueber-dem-werkstueck": "scan-mit-cpms",
        "werkzeug-in-bewegung": "scan-mit-cpms",
        "abtastung-in-der-linie": "scan-mit-cpms",
        "auge-in-hand": "flansch-frei",
        "pose-aus-kamerabildern": "pose-frei",
        "zusaetzliche-komponenten": "flansch-uebersicht",
    }
    for scene_id, name in models.items():
        set_model(scenes[scene_id], name)
    set_model(scenes["ortsfeste-marken"], "flansch-uebersicht", (16100, 19000))
    set_model(scenes["fazit-messzelle"], "flansch-uebersicht", (18300, 19000))
    set_model(scenes["werkzeugflansch-im-detail"], "flansch-detail", (0, 3450))
    set_model(scenes["lichtquelle-am-messkopf"], "zielbeleuchtung", (0, 4500))

    for scene_id, head_index, scanner_index in (
        ("auge-in-hand", 2, 3),
        ("werkzeugflansch-im-detail", 1, 2),
    ):
        notes = scenes[scene_id]["annotations"]
        notes[head_index].update(text="Kamerakopf am\nWerkzeugflansch", x=4.4, y=29, width=20.6)
        notes[scanner_index].update(text="Lichtschnittscanner", x=4.4, y=46, width=20.6)
    for name in ("ortsfeste-marken", "pose-aus-kamerabildern", "fazit-messzelle"):
        for note in scenes[name]["annotations"]:
            if note.get("style") == "note":
                note["x"] = 5.0
    scenes["pose-aus-kamerabildern"]["annotations"][-1].update(x=19, y=23)
    additional = scenes["zusaetzliche-komponenten"]["annotations"]
    additional[1].update(text="Messkopf und Scanner\nam Werkzeugflansch", x=4.5)
    additional[2].update(x=4.5, y=29.5)

    light = scenes["lichtquelle-am-messkopf"]["annotations"]
    light[0].update(x=54)
    light[1].update(text="LED am Kamerakopf", x=42, y=17, width=21.6)
    light.append(
        {
            "text": "Lichtkegel schematisch",
            "x": 46,
            "y": 81,
            "startMs": light[1]["startMs"],
            "endMs": light[1]["endMs"],
            "style": "note",
        }
    )
    scenes["wiederholgenauigkeit"]["asset"] = trajectory_diagram()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--arbeitsabstand", action="store_true")
    args = parser.parse_args()
    previous = HERE.parent / "bildkorrektur" / "episode.json"
    episode = json.loads(previous.read_text(encoding="utf-8"))
    episode["variant"] = "messgeometrie"
    set_scenes(episode)
    output = HERE
    if args.arbeitsabstand:
        episode["variant"] = "arbeitsabstand"
        output = HERE.parent / "arbeitsabstand"
        for scene in episode["scenes"]:
            asset = Path(scene.get("asset", ""))
            if asset.name.startswith("messgeometrie-") and asset.suffix == ".glb":
                scene["asset"] = asset.with_name(
                    asset.name.replace("messgeometrie-", "arbeitsabstand-", 1)
                ).as_posix()
    output.mkdir(parents=True, exist_ok=True)
    (output / "episode.json").write_text(
        json.dumps(episode, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
