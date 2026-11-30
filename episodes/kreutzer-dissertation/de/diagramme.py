"""Technische Vektortafeln für die Ergebnispassage, aus Tabelle 19 und Kapitel 8.2.3."""
from pathlib import Path

OUT = Path("assets/approved/kreutzer-dissertation")

BACKGROUND = "#142630"
CARD = "#213a47"
TEXT = "#f5fbfc"
MUTED = "#c5dbe0"
TEAL = "#91f0e9"
AMBER = "#f9cd91"


def text(x, y, label, size, color=TEXT, weight=400, align="start"):
    return (f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" '
            f'font-weight="{weight}" text-anchor="{align}">{label}</text>')


def panel(x, y, width, height):
    return f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="16" fill="{CARD}"/>'


def page(heading, subheading, body, source):
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1200 675">'
        f'<rect width="1200" height="675" fill="{BACKGROUND}"/>'
        '<path d="M56 60h48" stroke="#81e5e3" stroke-width="4"/>'
        '<g font-family="DejaVu Sans, sans-serif">'
        + text(56, 119, heading, 50, weight=700)
        + text(57, 164, subheading, 25, MUTED)
        + "".join(body)
        + text(57, 620, source, 20, MUTED)
        + "</g></svg>\n"
    )


def measurements(x, heading, first, second, spread, unit, accent):
    return [
        panel(x, 205, 530, 361),
        text(x+29, 260, heading, 34, weight=700),
        text(x+29, 319, "Referenzplatte", 17, MUTED, 700),
        text(x+250, 319, "Richtigkeit", 18, MUTED, 700, "middle"),
        text(x+434, 319, "Präzision", 18, MUTED, 700, "middle"),
        f'<path d="M{x+28} 338h475m-475 89h475" stroke="#55717c"/>',
        text(x+29, 391, "0,4 × 0,4 m", 22),
        text(x+29, 482, "0,8 × 0,4 m", 22),
        text(x+250, 395, f"{first} {unit}", 34, accent, 700, "middle"),
        text(x+250, 486, f"{second} {unit}", 34, accent, 700, "middle"),
        text(x+434, 393, f"{spread} {unit}", 28, TEXT, 400, "middle"),
        text(x+434, 484, f"{spread} {unit}", 28, TEXT, 400, "middle"),
    ]


def dots(x, y, points, color):
    return "".join(
        f'<circle cx="{x+dx}" cy="{y+dy}" r="5.6" fill="{color}"/>' for dx, dy in points
    )


def crosshair(x, y):
    return (f'<circle cx="{x}" cy="{y}" r="32" fill="none" stroke="#657d89"/>'
            f'<path d="M{x-39} {y}h78 M{x} {y-39}v78" stroke="#718a96" stroke-width="1.2"/>')


overview = [
    panel(56, 205, 1088, 361),
    text(89, 253, "Wiederholte Messungen", 31, weight=700),
    text(90, 293, "Jeder Punkt steht für eine Wiederholung. Das Fadenkreuz markiert die Referenz.", 20, MUTED),
    crosshair(338, 428), crosshair(854, 428),
    dots(340, 429, [(-24,-19),(-10,-5),(5,9),(17,-24),(30,18),(-35,20),(18,30),(21,-8)], TEAL),
    dots(877, 401, [(-9,-6),(-5,1),(7,-8),(5,8),(11,4),(-12,6)], AMBER),
    text(338, 522, "Streuung der Messungen", 22, TEAL, 650, "middle"),
    text(854, 522, "Abstand des Mittelwerts zur Referenz", 22, AMBER, 650, "middle"),
    '<path d="M854 428l22 -27" stroke="#f9cd91" stroke-width="1.8" stroke-dasharray="4 3"/>',
]

pos = measurements(56, "Position", 34, 23, 8, "µm", TEAL)
ori = measurements(613, "Orientierung", 55, 49, 9, "µrad", AMBER)
position_detail = [
    panel(613, 205, 530, 361),
    text(647, 292, "µm", 81, TEAL, 700),
    text(653, 343, "Mikrometer", 29, weight=700),
    text(653, 420, "1 µm = 0,001 mm", 25, MUTED),
    text(653, 467, "Richtigkeit und Streuung beschreiben", 19, MUTED),
    text(653, 497, "verschiedene Eigenschaften der Messung.", 19, MUTED),
]
comparison = [
    panel(56, 200, 1087, 126), panel(56, 349, 1087, 197),
    text(83, 248, "Typische Standardroboter", 27, weight=700),
    text(83, 285, "Absolute Bahngenauigkeit laut Arbeit", 21, MUTED),
    text(1103, 278, "500–1300 µm", 49, TEXT, 700, "end"),
    text(83, 399, "Zusätzliches Pose-Messsystem (CPMS)", 27, weight=700),
    text(83, 438, "Positionsmessung des Beispielaufbaus in der Simulation", 21, MUTED),
    text(1103, 433, "23 bzw. 34 µm", 43, TEAL, 700, "end"),
    text(83, 502, "Die Roboterbahn und die Bestimmung einer Pose sind verschiedene Messgrößen.", 22, AMBER, 650),
]

FILES = {
    "simulation-begriffe.svg": page("Beispiel-CPMS in der Simulation", "Schematische Darstellung",
                                   overview, "Kreutzer 2016 · Kap. 7.6.1, S. 192–193"),
    "simulation-position.svg": page("Beispiel-CPMS in der Simulation", "Zwei Referenzplatten",
                                   pos + position_detail, "Kreutzer 2016 · Tabelle 19, S. 214"),
    "simulation-orientierung.svg": page("Beispiel-CPMS in der Simulation", "Zwei Referenzplatten",
                                       pos + ori, "Kreutzer 2016 · Tabelle 19, S. 214"),
    "simulation-vergleich.svg": page("Zwei unterschiedliche Messgrößen", "Einordnung der Mikrometerwerte",
                                     comparison, "Kreutzer 2016 · Kap. 8.2.3, S. 223 und Tabelle 19, S. 214"),
}
if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name, source in FILES.items():
        (OUT / name).write_text(source, encoding="utf-8")
