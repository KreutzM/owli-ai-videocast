"""Erzeugt Dark-Mode-Tafeln und das Variantenmanifest."""

import argparse
import base64
import json
from pathlib import Path
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ASSETS = Path("assets")
OUTPUT = Path("data/scene-assets/kreutzer-dissertation/inclulearn-dark")
PROJECT_OUT = OUTPUT.with_name("inclulearn-dark-projektbranding")
REFERENCE = Path("episodes/04-projekt-vorstellung-inclulearn-ai/de/varianten/bildgeschichte")
ARCHIVE = "IncluLearn_ai_LogoSet_Light_Dark_V7"
LOGO = f"{ARCHIVE}/SVG/10_Logo_horizontal_DARK.svg"
HERO = ASSETS / "approved/kreutzer-dissertation/01-messzelle.png"
BACKGROUND = "#081a2a"
WHITE = "#f4f8fb"
MUTED = "#b4cada"
ACCENT = "#5ce0bb"
BORDER = "#31556a"


def data_url(mime, payload):
    return f"data:{mime};base64,{base64.b64encode(payload).decode('ascii')}"


def svg_text(x, y, size, label, color=WHITE, weight=400, anchor="start"):
    return (
        f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
        f'font-weight="{weight}" text-anchor="{anchor}">{label}</text>'
    )


def svg_image(data, x, y, width, height):
    return f'<image x="{x}" y="{y}" width="{width}" height="{height}" href="{data}"/>'


def card(name, title, mark, body, backdrop="", *, output=OUTPUT, logo=(110, 80, 580, 151)):
    output.mkdir(parents=True, exist_ok=True)
    path = output / f"{name}.svg"
    path.write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" '
        f'viewBox="0 0 1920 1080" role="img" aria-label="{title}">\n'
        f'<rect width="1920" height="1080" fill="{BACKGROUND}"/>{backdrop}\n'
        f'{svg_image(mark, *logo)}\n'
        '<g font-family="DejaVu Sans, sans-serif">\n'
        + "\n".join(body)
        + "\n</g></svg>\n",
        encoding="utf-8",
    )
    return path.as_posix()


def make_cards(mark):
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


def eu_lockup(x, y, width):
    """Übernimmt die Weißunterlegung der Flagge aus dem PES-Dark-Layout."""
    scale = width / 4184
    border = 788 * scale / 25
    white_flag = (
        f'<rect x="{x + 65 * scale - border:.3f}" y="{y + 65 * scale - border:.3f}" '
        f'width="{1183 * scale + 2 * border:.3f}" height="{788 * scale + 2 * border:.3f}" '
        'fill="#fff"/>'
    )
    image = ASSETS / "branding/Efre/eu-cofunded-de-horizontal-negative.png"
    return white_flag + svg_image(data_url("image/png", image.read_bytes()), x, y, width, 919 * scale)


def make_project_cards(mark):
    thm = data_url("image/png", (ASSETS / "branding/thm-logo.png").read_bytes())
    institution = "Technische Hochschule Mittelhessen"
    intro = card(
        "vorspann", "IncluLearn.ai und THM · Millimeter war gestern", mark,
        [
            svg_text(112, 415, 36, "Owli-AI Videocast", ACCENT, 700),
            svg_text(108, 556, 92, "Millimeter war gestern", weight=700),
            svg_text(112, 641, 44, "Kameratechnik für präzisere Industrieroboter", MUTED),
            f'<path d="M112 818H1808" stroke="{BORDER}" stroke-width="2"/>',
            svg_image(thm, 112, 864, 292, 98),
            svg_text(448, 926, 34, institution, MUTED),
        ],
        output=PROJECT_OUT, logo=(112, 102, 570, 149),
    )
    outro = card(
        "nachspann", "Projekt IncluLearn.ai · Durchführung und Förderung", mark,
        [
            svg_image(thm, 672, 95, 288, 96),
            svg_text(1008, 156, 29, institution, MUTED),
            f'<path d="M112 265H1808" stroke="{BORDER}" stroke-width="2"/>',
            svg_text(112, 344, 35, "Projekt IncluLearn.ai", ACCENT, 700),
            svg_text(112, 435, 43, "Durchführung", weight=700),
            svg_text(112, 515, 34, "Institut für Technik und Informatik (ITI)"),
            svg_text(112, 573, 34, "BliZ – Zentrum für blinde und"),
            svg_text(112, 624, 34, "sehbehinderte Studierende"),
            svg_text(112, 765, 40, "Assoziierter Praxispartner", weight=700),
            svg_text(112, 838, 34, "Carl-Strehl-Schule-Marburg (blista)"),
            eu_lockup(972, 321, 846),
            svg_text(980, 593, 35, "Das Projekt IncluLearn.ai wird"),
            svg_text(980, 647, 35, "aus Mitteln des Europäischen Fonds"),
            svg_text(980, 701, 35, "für regionale Entwicklung (EFRE)"),
            svg_text(980, 755, 35, "und des Landes Hessen gefördert."),
            svg_text(112, 971, 32, "inclulearn.owli-ai.com", ACCENT, 600),
        ],
        output=PROJECT_OUT, logo=(108, 82, 460, 120),
    )
    return intro, outro


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--projektbranding", action="store_true")
    args = parser.parse_args()
    with ZipFile(ASSETS / "branding" / f"{ARCHIVE}_komplett.zip") as archive:
        mark = data_url("image/svg+xml", archive.read(LOGO))

    original = HERE.parent / "roboterfahrt" / "episode.json"
    episode = json.loads(original.read_text(encoding="utf-8"))
    variant = PROJECT_OUT.name if args.projektbranding else OUTPUT.name
    if args.projektbranding:
        intro, outro = make_project_cards(mark)
        branding = json.loads((REFERENCE / "episode.json").read_text(encoding="utf-8"))["branding"]
    else:
        intro, outro = make_cards(mark)
        branding = {"introMs": 5000, "pauseBeforeOutroMs": 2000, "outroMs": 8000}
    episode["variant"] = variant
    episode["branding"] = {
        "intro": intro,
        "outro": outro,
        **{key: value for key, value in branding.items() if key not in ("intro", "outro")},
    }
    folder = HERE.with_name(variant)
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "episode.json").write_text(
        json.dumps(episode, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
