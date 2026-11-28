"""Erzeuge die beiden 1920×1080-Originaltafeln aus den bereitgestellten Logos."""
import base64
from pathlib import Path
from zipfile import ZipFile

root = Path(__file__).resolve().parents[5]
sources = root / "assets/branding"
target = root / "assets/approved/inclulearn-branding"
target.mkdir(parents=True, exist_ok=True)
with ZipFile(sources / "IncluLearn_ai_LogoSet_Light_Dark_V7_komplett.zip") as archive:
    logo = archive.read("IncluLearn_ai_LogoSet_Light_Dark_V7/SVG/02_Logo_horizontal.svg")
thm = (sources / "thm-logo.png").read_bytes()
eu = (sources / "Efre/de_kofinanziert_von_der_europaeischen_union_pos.jpg").read_bytes()


def image(data, mime, x, y, w, h):
    encoded = base64.b64encode(data).decode("ascii")
    return f'<image x="{x}" y="{y}" width="{w}" height="{h}" href="data:image/{mime};base64,{encoded}"/>'


def text(x, y, size, label, weight="400", color="#112943"):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}">{label}</text>'


def card(name, elements):
    content = '\n'.join(elements)
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1080" width="1920" height="1080">
<rect width="1920" height="1080" fill="#f0e8d9"/>
<g font-family="DejaVu Sans, sans-serif">{content}</g></svg>'''
    (target / (name + ".svg")).write_text(svg + "\n")


def intro(name, label, title_lines):
    card(name, [
        image(logo, "svg+xml", 112, 102, 570, 149),
        text(112, 415, 36, label, "600", "#007388"),
        *[text(108, 556 + 104 * i, 81, line, "700") for i, line in enumerate(title_lines)],
        '<path d="M112 818H1808" stroke="#cfdae0" stroke-width="2"/>',
        image(thm, "png", 112, 864, 292, 98),
    ])


intro("vorspann", "Projektvorstellung", ["Wie werden MINT-Lehrmaterialien", "zugänglich?"])
intro("vorspann-serie", "Owli-AI Videocast", [])
card("nachspann", [
    image(logo, "svg+xml", 108, 82, 460, 120),
    image(thm, "png", 672, 95, 288, 96),
    '<path d="M112 265H1808" stroke="#cfdae0" stroke-width="2"/>',
    text(112, 375, 43, "Durchführung", "700"),
    text(112, 463, 34, "Institut für Technik und Informatik (ITI)"),
    text(112, 522, 34, "BliZ – Zentrum für blinde und"),
    text(112, 573, 34, "sehbehinderte Studierende"),
    text(112, 720, 40, "Assoziierter Praxispartner", "700"),
    text(112, 805, 34, "Carl-Strehl-Schule-Marburg (blista)"),
    image(eu, "jpeg", 972, 321, 846, 178),
    text(980, 603, 35, "Gefördert aus Mitteln des Europäischen"),
    text(980, 655, 35, "Fonds für regionale Entwicklung (EFRE)"),
    text(980, 707, 35, "und des Landes Hessen."),
    text(112, 971, 32, "inclulearn.owli-ai.com", "600", "#007388"),
])
