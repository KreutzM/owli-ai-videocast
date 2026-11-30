"""Erzeugt Dark-Mode-Tafeln und das Variantenmanifest."""

import base64
import json
from pathlib import Path
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ASSETS = Path("assets")
OUTPUT = Path("data/scene-assets/kreutzer-dissertation/inclulearn-dark")
ARCHIVE = "IncluLearn_ai_LogoSet_Light_Dark_V7"
LOGO = f"{ARCHIVE}/SVG/10_Logo_horizontal_DARK.svg"
HERO = ASSETS / "approved/kreutzer-dissertation/01-messzelle.png"
BACKGROUND = "#081a2a"
WHITE = "#f4f8fb"
MUTED = "#b4cada"
ACCENT = "#5ce0bb"


def data_url(mime, payload):
    return f"data:{mime};base64,{base64.b64encode(payload).decode('ascii')}"


def svg_text(x, y, size, label, color=WHITE, weight=400, anchor="start"):
    return (
        f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
        f'font-weight="{weight}" text-anchor="{anchor}">{label}</text>'
    )


def card(name, title, mark, body, backdrop=""):
    path = OUTPUT / f"{name}.svg"
    path.write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" '
        f'viewBox="0 0 1920 1080" role="img" aria-label="{title}">\n'
        f'<rect width="1920" height="1080" fill="{BACKGROUND}"/>{backdrop}\n'
        f'<image x="110" y="80" width="580" height="151" href="{mark}"/>\n'
        '<g font-family="DejaVu Sans, sans-serif">\n'
        + "\n".join(body)
        + "\n</g></svg>\n",
        encoding="utf-8",
    )
    return path.as_posix()


def make_cards():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    with ZipFile(ASSETS / "branding" / f"{ARCHIVE}_komplett.zip") as archive:
        mark = data_url("image/svg+xml", archive.read(LOGO))
    photo = data_url("image/png", HERO.read_bytes())
    intro_backdrop = f"""
<defs><linearGradient id="left-shade">
 <stop offset="0" stop-color="{BACKGROUND}"/>
 <stop offset=".26" stop-color="{BACKGROUND}" stop-opacity=".89"/>
 <stop offset=".55" stop-color="{BACKGROUND}" stop-opacity=".22"/>
 <stop offset="1" stop-color="{BACKGROUND}" stop-opacity=".06"/>
</linearGradient></defs>
<image x="810" y="0" width="1110" height="1080"
 preserveAspectRatio="xMaxYMid slice" href="{photo}"/>
<rect x="810" width="1110" height="1080" fill="url(#left-shade)"/>
"""
    intro = card(
        "vorspann",
        "IncluLearn.ai und Owli-AI Videocast · Millimeter war gestern",
        mark,
        [
            svg_text(112, 353, 35, "OWLI-AI VIDEOCAST", ACCENT, 700),
            svg_text(106, 502, 114, "Millimeter", weight=700),
            svg_text(106, 624, 114, "war gestern", weight=700),
            svg_text(112, 739, 44, "Kameratechnik für präzisere", MUTED),
            svg_text(112, 796, 44, "Industrieroboter", MUTED),
            '<rect x="1595" y="933" width="225" height="55" rx="7" fill="#081a2a"/>',
            svg_text(1708, 970, 25, "KI-Illustration", anchor="middle"),
        ],
        intro_backdrop,
    )
    outro = card(
        "nachspann",
        "Quellen zur Folge · Millimeter war gestern",
        mark,
        [
            svg_text(112, 371, 35, "ZUR FOLGE", ACCENT, 700),
            svg_text(108, 505, 92, "Millimeter war gestern", weight=700),
            svg_text(112, 628, 47, "Dissertation von Michael Kreutzer · 2016"),
            svg_text(
                112,
                707,
                35,
                "Technische Universität Clausthal · Technische Hochschule Mittelhessen",
                MUTED,
            ),
            '<path d="M112 860H1808" stroke="#31556a" stroke-width="2"/>',
            svg_text(112, 955, 32, "Owli-AI Videocast", MUTED, 600),
            svg_text(1808, 955, 32, "inclulearn.owli-ai.com", ACCENT, 600, "end"),
        ],
    )
    return intro, outro


if __name__ == "__main__":
    intro, outro = make_cards()
    original = HERE.parent / "roboterfahrt" / "episode.json"
    episode = json.loads(original.read_text(encoding="utf-8"))
    episode["variant"] = "inclulearn-dark"
    episode["branding"] = {
        "intro": intro,
        "outro": outro,
        "introMs": 5000,
        "pauseBeforeOutroMs": 2000,
        "outroMs": 8000,
    }
    (HERE / "episode.json").write_text(
        json.dumps(episode, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
