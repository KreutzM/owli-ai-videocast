"""Erzeugt die technischen SVG-Tafeln für die freigegebene Bildfolge."""

from base64 import b64encode
from html import escape
from math import cos, pi, sin
from pathlib import Path

from diagramme import AMBER, BACKGROUND, MUTED, OUT, TEAL, TEXT, page, panel, text

ROSE = "#f3aba5"
GRID = "#647d86"
INK = "#1a2c30"


def line(x1, y1, x2, y2, color=TEAL, width=3, dash=None):
    cut = f' stroke-dasharray="{dash}"' if dash else ""
    return (
        f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
        f'stroke="{color}" stroke-width="{width}" stroke-linecap="round"{cut}/>'
    )


def path(points, color, width=3, dash=None):
    cut = f' stroke-dasharray="{dash}"' if dash else ""
    data = " ".join(f"{x:.2f},{y:.2f}" for x, y in points)
    return (
        f'<polyline points="{data}" fill="none" stroke="{color}" '
        f'stroke-linejoin="round" stroke-width="{width}"{cut}/>'
    )


def dot(x, y, radius=7, color=TEAL):
    return f'<circle cx="{x}" cy="{y}" r="{radius}" fill="{color}"/>'


def arrow(x, y, x2, y2, color=TEAL, width=3):
    from math import atan2

    angle = atan2(y2 - y, x2 - x)
    tips = [(x2 - 12 * cos(a), y2 - 12 * sin(a)) for a in (angle - 0.60, angle + 0.60)]
    return line(x, y, x2, y2, color, width) + path([tips[0], (x2, y2), tips[1]], color, width)


def note(x, y, message, accent=MUTED):
    return text(x, y, escape(message), 21, accent)


def title(x, y, message):
    return text(x, y, escape(message), 28, weight=700)


def rectangle(x, y, w, h, fill, stroke="none"):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}"/>'


def save(name, heading, lead, shapes, ref):
    (OUT / (name + ".svg")).write_text(
        page(escape(heading), escape(lead), shapes, ref), encoding="utf-8"
    )


def checker(x, y, cell, light="#efebd4", dark="#28343d"):
    return "".join(
        rectangle(x + c * cell, y + r * cell, cell, cell, dark if (r + c) % 2 == 0 else light)
        for r in range(4)
        for c in range(4)
    )


def cross(x, y, r=9, color=AMBER):
    return line(x - r, y, x + r, y, color, 2) + line(x, y - r, x, y + r, color, 2)


def plot_label(x, y, message, accent=MUTED):
    return text(x, y, escape(message), 18, accent)


def introductory():
    scan = []
    for x, mismatched in ((56, False), (613, True)):
        scan.extend(
            [
                panel(x, 203, 530, 353),
                title(
                    x + 26,
                    255,
                    "Registrierte Scanlinien" if not mismatched else "Falsch zugeordnete Posen",
                ),
            ]
        )
        for n in range(8):
            y = 316 + n * 21
            offset = (n % 3 - 1) * 23 if mismatched else 0
            points = [
                (x + 73 + offset, y),
                (x + 139 + offset, y - 16),
                (x + 314 + offset, y - 16),
                (x + 344 + offset, y - 7),
                (x + 423 + offset, y - 7),
            ]
            scan.append(
                path(points, ROSE if mismatched else TEAL, 3, "8 4" if mismatched else None)
            )
        scan.append(
            note(
                x + 26,
                523,
                "Gemeinsames Koordinatensystem"
                if not mismatched
                else "Schematisch überhöhter Versatz",
            )
        )
    save(
        "scanlinien",
        "Scannen während der Bewegung",
        "Ein Lichtschnitt ergibt eine Scanlinie",
        scan,
        "Nach Kreutzer 2016 · Abb. 12, S. 38",
    )

    points = [(280, 371), (302, 389), (271, 399), (288, 380), (310, 369)]
    repeat = [
        panel(56, 201, 530, 354),
        panel(613, 201, 530, 354),
        title(86, 255, "Wiederholgenauigkeit"),
        title(644, 255, "Absolute Bahngenauigkeit"),
        note(86, 513, "Wie eng liegen die Anfahrpunkte?"),
        note(644, 513, "Wie weit weicht die Istbahn ab?"),
        dot(384, 338, 12, AMBER),
        cross(384, 338, 9, INK),
        plot_label(411, 344, "Sollpunkt"),
        text(1000, 401, "Aₜ", 25, AMBER, 650),
        path([(650, 443), (753, 409), (864, 355), (982, 364), (1095, 333)], TEAL, 5),
        path([(650, 458), (753, 438), (864, 381), (982, 388), (1095, 352)], AMBER, 5, "12 8"),
    ]
    repeat.extend(dot(x, y, 6, TEAL) for x, y in points)
    repeat.extend(
        [
            plot_label(652, 294, "Sollbahn · durchgezogen", TEAL),
            plot_label(652, 326, "Istbahn · gestrichelt", AMBER),
        ]
    )
    save(
        "bahngenauigkeit",
        "Punkt und Bahn",
        "Zwei verschiedene Eigenschaften der Roboterbewegung",
        repeat,
        "Schematisch nach Kreutzer 2016 · Abb. 6, S. 20",
    )

    zoom = [
        panel(56, 205, 1087, 348),
        title(89, 260, "1 Millimeter = 1.000 Mikrometer"),
        line(141, 380, 1050, 380, TEAL, 5),
        text(141, 435, "0", 24),
        text(1050, 435, "1 mm", 24, align="end"),
        note(90, 510, "Ein Mikrometer ist ein Tausendstel Millimeter."),
    ]
    for n in range(11):
        x = 141 + 90.9 * n
        zoom.append(line(x, 367, x, 396, MUTED, 2))
    zoom.extend(
        [
            rectangle(144, 371, 20, 18, AMBER),
            arrow(164, 405, 242, 473, AMBER),
            plot_label(252, 480, "Kleiner Ausschnitt vergrößert", AMBER),
        ]
    )
    save(
        "einheiten",
        "Millimeter und Mikrometer",
        "Die Einheit allein sagt noch nichts über die Messunsicherheit aus.",
        zoom,
        "Kreutzer 2016 · S. 2–3",
    )

    flow = [panel(56, 207, 1087, 352)]
    for x, y, w, color, label in [
        (95, 289, 221, AMBER, "Gelenkstellungen"),
        (95, 444, 221, TEAL, "Kamerabilder"),
        (456, 289, 239, AMBER, "Robotersteuerung"),
        (456, 444, 239, TEAL, "CPMS-Auswertung"),
        (855, 444, 230, TEAL, "Registrierte Scanlinien"),
    ]:
        flow.extend(
            (rectangle(x, y - 38, w, 60, BACKGROUND), text(x + 13, y, label, 20, color, 650))
        )
    flow.extend(
        (
            arrow(318, 279, 446, 279, AMBER),
            arrow(318, 434, 446, 434),
            arrow(705, 434, 843, 434),
            note(120, 522, "Zeitstempel verbindet Pose und Scanlinie."),
            note(747, 289, "Interne Pose-Schätzung"),
        )
    )
    save(
        "signalwege",
        "Die Pose unabhängig bestimmen",
        "Zwei Informationspfade am selben Roboter",
        flow,
        "Schematisch nach Kreutzer 2016 · Abb. 12 und 13, S. 38–39",
    )


def imaging():
    standard = [panel(56, 204, 530, 354), panel(613, 204, 530, 354)]
    raster = standard.copy()
    raster.extend(
        [
            title(83, 250, "Zielmarke"),
            title(640, 250, "Vergrößerte Pixel"),
            checker(108, 290, 47),
            plot_label(320, 384, "Referenzkreuzung", AMBER),
            cross(202, 384, 14),
            arrow(312, 378, 232, 381, AMBER),
        ]
    )
    for row in range(6):
        for col in range(8):
            ramp = (col - 3.1) * (row - 2.7)
            value = int(126 + 118 * max(-1, min(1, ramp / 2.75)))
            rgb = f"#{value:02x}{value:02x}{value:02x}"
            raster.append(rectangle(696 + 44 * col, 276 + 37 * row, 44, 37, rgb, "#667a80"))
    raster.extend(
        [cross(835, 374, 18, AMBER), note(699, 530, "Geschätzte Lage zwischen Pixelmitten", AMBER)]
    )
    save(
        "pixel",
        "Von der Zielmarke ins Pixelraster",
        "Schematische Vergrößerung eines Kamerabilds",
        raster,
        "Nach Kreutzer 2016 · Abb. 11 und 62, S. 37 und 149",
    )

    for gradient in (False, True):
        shapes = standard.copy()
        shapes.extend(
            [
                title(85, 256, "Grauwert je Pixel"),
                title(643, 256, "Gradient" if gradient else "Helligkeit im Profil"),
            ]
        )
        samples = [18, 21, 37, 74, 148, 214, 239, 244]
        for i, value in enumerate(samples):
            rgb = f"#{value:02x}{value:02x}{value:02x}"
            shapes.extend(
                (
                    rectangle(106 + i * 49, 325, 49, 78, rgb, "#91a8ab"),
                    plot_label(122 + 49 * i, 437, str(i)),
                )
            )
        shapes.extend(
            [
                line(668, 482, 1084, 482, GRID, 2),
                line(668, 482, 668, 300, GRID, 2),
                plot_label(1020, 521, "Pixelindex"),
                plot_label(104, 482, "Schematisches Pixelprofil"),
            ]
        )
        values = (
            [samples[i + 1] - samples[i] for i in range(len(samples) - 1)] if gradient else samples
        )
        norm = max(values)
        coords = [(690 + i * 52, 472 - value * 137 / norm) for i, value in enumerate(values)]
        shapes.extend(
            [
                path(coords, AMBER if gradient else TEAL, 4),
                *(dot(x, y, 4, AMBER if gradient else TEAL) for x, y in coords),
            ]
        )
        if gradient:
            marker = 872
            shapes.extend(
                (
                    line(marker, 307, marker, 485, TEAL, 3, "7 5"),
                    plot_label(915, 314, "geschätzte Kante", TEAL),
                )
            )
        save(
            "gradient" if gradient else "grauwert",
            "Subpixelgenaue Bildmessung" if gradient else "Eine Kante im Kamerabild",
            "Beispielprofil · keine gemessenen Posewerte",
            shapes,
            "Kap. 5.2 und 5.3, Kreutzer 2016",
        )

    distortion = []
    for idx, (label, k) in enumerate(
        (("Referenzraster", 0), ("Tonnenform", -0.26), ("Kissenform", 0.23))
    ):
        x = 56 + idx * 365
        center = x + 175
        distortion.extend([panel(x, 206, 344, 347), title(x + 23, 254, label)])
        for i in range(-3, 4):
            for vertical in (False, True):
                pts = []
                for m in range(-24, 25):
                    a, b = (i / 3, m / 24) if vertical else (m / 24, i / 3)
                    stretch = 1 + k * (a * a + b * b) / 2
                    pts.append((center + 103 * a * stretch, 390 + 103 * b * stretch))
                distortion.append(path(pts, TEAL if i == 0 else MUTED, 2.5 if i == 0 else 1.55))
    save(
        "verzeichnung",
        "Abbildungsfehler des Objektivs",
        "Schematische radiale Verzeichnung",
        distortion,
        "Nach Kreutzer 2016 · Abb. 25, S. 66",
    )

    pin = [
        panel(56, 204, 1088, 351),
        title(86, 250, "Projektion auf die Bildebene"),
        line(133, 380, 1050, 380, GRID, 2, "7 6"),
        line(800, 288, 800, 467, MUTED, 3),
        line(529, 296, 529, 470, TEAL, 4),
        plot_label(773, 505, "Zielpunkt"),
        plot_label(483, 505, "Bildebene"),
        line(343, 380, 800, 298, AMBER, 3),
        line(343, 380, 800, 461, AMBER, 3),
        dot(343, 380, 9, TEXT),
        dot(529, 346, 6, TEAL),
        dot(529, 413, 6, TEAL),
        dot(800, 298, 7, AMBER),
        dot(800, 461, 7, AMBER),
        plot_label(286, 422, "Projektionszentrum"),
    ]
    save(
        "lochkamera",
        "Das erweiterte Lochkameramodell",
        "Von bekannten Raumpunkten zu Bildkoordinaten",
        pin,
        "Schematisch nach Kreutzer 2016 · Abb. 60 und 61, S. 140–142",
    )

    shapes = standard.copy()
    shapes.extend(
        [title(83, 254, "Vor der Modelleinpassung"), title(640, 254, "Nach der Modelleinpassung")]
    )
    residuals = [(46, -17), (-30, -14), (-25, 42), (28, 31), (-20, -29)]
    for x, scale in ((56, 1), (613, 0.19)):
        for n, (dx, dy) in enumerate(residuals):
            ax = x + 112 + 76 * n
            ay = 373 + 42 * sin(n * 2.2)
            shapes.extend(
                (
                    dot(ax, ay, 6, TEAL),
                    cross(ax + scale * dx, ay + scale * dy, 7, AMBER),
                    arrow(ax, ay, ax + scale * dx, ay + scale * dy, MUTED, 2),
                )
            )
        shapes.extend(
            [
                plot_label(x + 26, 497, "Punkt: beobachtet", TEAL),
                plot_label(x + 256, 497, "Kreuz: projiziert", AMBER),
            ]
        )
    save(
        "optimierung",
        "Die am besten passende 6D-Pose",
        "Die beobachteten und die projizierten Punkte sollen möglichst gut übereinstimmen.",
        shapes,
        "Schematisch nach Kreutzer 2016 · Kap. 7.2, S. 165–172",
    )


def lighting():
    common = [panel(56, 205, 530, 352), panel(613, 205, 530, 352)]
    for corrected in (False, True):
        shapes = common.copy()
        shapes.extend(
            (
                title(85, 254, "Schatten auf der Marke"),
                title(641, 254, "Kante nach der Korrektur" if corrected else "Verschobene Kante"),
                checker(155, 287, 50),
                '<path d="M155 287H213L355 384V487H307L155 361Z" fill="#111918" opacity=".37"/>',
                line(643, 481, 1085, 481, GRID, 2),
                plot_label(646, 514, "Ort im Bild"),
                plot_label(651, 299, "Helligkeit"),
                path(
                    [(664, 460), (770, 457), (824, 435), (851, 369), (900, 335), (1061, 323)],
                    AMBER,
                    3,
                ),
                line(848, 312, 848, 479, TEAL, 3, "6 4"),
            )
        )
        if corrected:
            shapes.extend(
                (
                    path(
                        [(664, 451), (790, 451), (828, 429), (849, 367), (875, 326), (1061, 326)],
                        TEAL,
                        3,
                    ),
                    plot_label(906, 363, "Korrigiertes Profil", TEAL),
                )
            )
        else:
            shapes.extend(
                (
                    line(865, 337, 865, 479, AMBER, 3),
                    plot_label(889, 373, "Geschätzte Kante", AMBER),
                )
            )
        save(
            "lichtkorrektur" if corrected else "schatten",
            "Beleuchtung und Bildmessung",
            "Schematisches Profil einer Hell-Dunkel-Kante",
            shapes,
            "Nach Kreutzer 2016 · Kap. 5.3 und 5.4, S. 108–132",
        )

    blur = common.copy()
    for x, label, wide in ((56, "Längere Belichtung", True), (613, "Kurze Belichtung", False)):
        blur.extend(
            (
                title(x + 26, 252, label),
                line(x + 66, 486, x + 484, 486, GRID, 2),
                line(x + 66, 486, x + 66, 294, GRID, 2),
            )
        )
        points = []
        for i in range(140):
            u = i / 139
            w = 0.47 if wide else 0.13
            t = max(0, min(1, (u - 0.5 + w / 2) / w))
            points.append((x + 78 + 390 * u, 467 - 135 * (3 * t * t - 2 * t * t * t)))
        blur.extend(
            (
                path(points, AMBER if wide else TEAL, 4),
                line(x + 275, 306, x + 275, 477, MUTED, 2, "7 5"),
                plot_label(x + 78, 523, "Bildposition"),
            )
        )
    save(
        "bewegungsunschaerfe",
        "Bewegung während der Belichtung",
        "Je länger sich die Kante während der Aufnahme bewegt, desto breiter wird ihr Profil.",
        blur,
        "Schematisch nach Kreutzer 2016 · Abb. 58 und 59, S. 133 und 136",
    )

    tm = [
        panel(56, 205, 1089, 348),
        title(90, 253, "Kurzes gemeinsames Zeitfenster"),
        text(90, 353, "Kamera", 22),
        text(90, 431, "LED", 22),
        line(241, 348, 1077, 348, GRID, 3),
        line(241, 426, 1077, 426, GRID, 3),
        rectangle(496, 327, 151, 42, TEAL),
        rectangle(496, 406, 151, 40, AMBER),
        line(570, 301, 570, 469, MUTED, 2, "7 4"),
        note(682, 354, "Belichtung"),
        note(682, 434, "Synchroner Lichtimpuls"),
        plot_label(292, 502, "Zeit →"),
        plot_label(591, 499, "Zeitstempel in der Belichtungsmitte", TEAL),
    ]
    save(
        "belichtungszeit",
        "Kurze, synchronisierte Belichtung",
        "Der Lichtimpuls wird als Zeitbalken dargestellt.",
        tm,
        "Kreutzer 2016 · Kap. 4.5 und 5.5, S. 77–81 und 132–137",
    )


def composite_target():
    source = b64encode((OUT / "03-markentafel.png").read_bytes()).decode("ascii")
    folder = Path("data/scene-assets/kreutzer-dissertation")
    folder.mkdir(parents=True, exist_ok=True)
    # The target is editorial vector geometry placed over the empty, generated plate.
    # Multiplication keeps the existing shadow visible on the dark squares.
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="1672" height="941" viewBox="0 0 1672 941">'
        f'<image href="data:image/png;base64,{source}" width="1672" height="941"/>'
        '<g fill="#2b302e" style="mix-blend-mode:multiply" opacity=".94">'
        + "".join(
            f'<rect x="{927 + col * 97}" y="{214 + row * 97}" width="97" height="97"/>'
            for row in range(4)
            for col in range(4)
            if (row + col) % 2 == 0
        )
        + "</g></svg>"
    )
    (folder / "markentafel-voll.svg").write_text(svg, encoding="utf-8")


def pose_and_calibration():
    move = [panel(56, 205, 530, 350), panel(613, 205, 530, 350)]
    for left, (label, depth, shift) in enumerate(
        (("Entlang der Sichtachse", 0.84, 0), ("Quer zur Sichtachse", 0.98, 0.14))
    ):
        x = 56 + 557 * left
        center = x + 265
        y = 396
        a = 0.126 * 570 / 0.98
        b = 0.126 * 570 / depth
        displacement = -shift * 570 / depth
        move.extend(
            (
                title(x + 28, 254, label),
                (
                    f'<rect x="{center - a}" y="{y - a}" width="{2 * a}" height="{2 * a}" fill="none" '
                    'stroke="#91f0e9" stroke-width="3"/>'
                ),
                (
                    f'<rect x="{center + displacement - b}" y="{y - b}" width="{2 * b}" height="{2 * b}" fill="none" '
                    'stroke="#f9cd91" stroke-width="3" stroke-dasharray="8 6"/>'
                ),
                note(x + 28, 521, "Bewegung im Modell: jeweils 14 cm"),
            )
        )
    save(
        "bewegungsvergleich",
        "Gleicher Betrag, andere Projektion",
        "Vereinfachte Lochkamera · vorher durchgezogen, nachher gestrichelt",
        move,
        "Schematisch nach Kreutzer 2016 · Abb. 71 und Kap. 7.3, S. 173–174",
    )
    observation = [
        panel(56, 206, 1088, 347),
        title(85, 253, "Der gleiche Bildfehler kann verschiedene Folgen haben."),
        note(118, 376, "Bildfehler"),
        note(540, 309, "Gut beobachtbare Richtung"),
        note(540, 445, "Schwach beobachtbare Richtung"),
        arrow(262, 364, 470, 337),
        arrow(262, 364, 470, 468, AMBER),
        arrow(605, 337, 741, 337),
        arrow(605, 468, 1042, 468, AMBER),
        plot_label(746, 370, "kleiner Pose-Fehler"),
        plot_label(814, 507, "größerer Pose-Fehler", AMBER),
    ]
    save(
        "beobachtbarkeit",
        "Fehlerfortpflanzung",
        "Schematischer Vergleich zweier Bewegungsrichtungen",
        observation,
        "Nach Kreutzer 2016 · Kap. 7.3 und 7.4, S. 173–179",
    )

    derivative = [
        panel(56, 206, 1088, 350),
        title(89, 258, "Von der Bewegungsrichtung zur Wirkung im Bild"),
        rectangle(92, 325, 241, 96, BACKGROUND),
        rectangle(452, 325, 296, 96, BACKGROUND),
        rectangle(873, 325, 230, 96, BACKGROUND),
        text(115, 383, "Kleine Poseänderung", 22, TEAL, 650),
        text(492, 365, "Jakobimatrix", 28, weight=700),
        note(492, 395, "Lokaler Zusammenhang"),
        text(899, 383, "Änderung im Bild", 22, AMBER, 650),
        arrow(345, 373, 437, 373),
        arrow(762, 373, 855, 373),
        note(91, 498, "Die Singulärwertzerlegung macht schwache Richtungen sichtbar."),
    ]
    save(
        "jakobimatrix",
        "Kamerageometrie und Beobachtbarkeit",
        "Die Analyse basiert auf dem linearisierten Modell.",
        derivative,
        "Nach Kreutzer 2016 · Kap. 7.4, S. 174–179",
    )

    pair = [
        panel(56, 206, 530, 349),
        panel(613, 206, 530, 349),
        title(84, 251, "Position"),
        title(642, 251, "Position und Orientierung"),
    ]
    pair.extend(
        (
            text(118, 305, "Ein Einzelreflektor", 23),
            text(674, 305, "Zusätzliche Orientierungsinformation", 22),
            rectangle(127, 396, 124, 68, BACKGROUND),
            arrow(252, 423, 440, 372, TEAL, 4),
            dot(447, 371, 13, AMBER),
            dot(889, 389, 9, TEAL),
            rectangle(829, 356, 120, 66, "none", MUTED),
            (
                '<rect x="829" y="356" width="120" height="66" fill="none" stroke="#91f0e9" '
                'stroke-width="3" transform="rotate(-32 889 389)"/>'
            ),
            note(90, 516, "Ein Punkt liefert keine Drehung."),
            note(641, 516, "Gleiche Position bei anderer Ausrichtung."),
        )
    )
    save(
        "orientierung",
        "Warum die Orientierung zählt",
        "Einzelreflektor und vollständige 6D-Pose",
        pair,
        "Schematisch nach Kreutzer 2016 · Kap. 2.3.2, S. 24–27",
    )

    calibrate = [
        panel(56, 205, 530, 351),
        panel(613, 205, 530, 351),
        title(84, 254, "Einzelkamera"),
        title(641, 254, "Gesamtsystem"),
        checker(103, 290, 36),
        arrow(278, 370, 428, 370),
        rectangle(428, 323, 100, 94, BACKGROUND, GRID),
        dot(478, 370, 9, TEAL),
        note(85, 510, "Brennweite und Verzeichnung"),
        note(642, 510, "Kameraposen und Lage der Zielmarken"),
    ]
    center = (875, 380)
    for n in range(3):
        a = pi / 6 + n * 2 * pi / 3
        x, y = center[0] + 137 * cos(a), center[1] + 95 * sin(a)
        calibrate.extend((line(*center, x, y, TEAL, 2, "7 4"), checker(x - 19, y - 19, 9.5)))
    calibrate.append(dot(*center, 19, AMBER))
    save(
        "systemkalibrierung",
        "Was wird kalibriert?",
        "Intrinsische Kameraparameter und räumliche Beziehungen",
        calibrate,
        "Kreutzer 2016 · Kap. 6.3 und 7.6, S. 146–156 und 192–214",
    )

    reference = [
        panel(56, 207, 530, 349),
        panel(613, 207, 530, 349),
        title(85, 251, "Referenz-Zielmarken"),
        title(642, 251, "Referenzmesssystem"),
        note(87, 500, "Orte der Referenzmarken sind bekannt."),
        note(642, 500, "Ein externes System liefert Referenzposen."),
        dot(310, 389, 21, TEAL),
        dot(929, 375, 21, TEAL),
        rectangle(675, 354, 107, 85, BACKGROUND, GRID),
        arrow(792, 395, 894, 378, AMBER),
        plot_label(680, 463, "Externe 6D-Referenz", AMBER),
    ]
    for x, y in ((175, 335), (432, 329), (386, 436)):
        reference.extend((line(310, 389, x, y, TEAL, 2, "7 4"), checker(x - 20, y - 20, 10)))
    save(
        "referenzen",
        "Zwei Wege zur Systemkalibrierung",
        "Welche Größen sind von vornherein bekannt?",
        reference,
        "Schematisch nach Kreutzer 2016 · Abb. 88, S. 199",
    )


def ending():
    latency = [
        panel(56, 205, 1088, 352),
        title(85, 253, "Messzeitpunkt und Verfügbarkeit"),
        line(136, 440, 1059, 440, GRID, 3),
        arrow(1028, 440, 1080, 440, MUTED),
        dot(312, 440, 10, TEAL),
        dot(894, 440, 10, AMBER),
        rectangle(414, 356, 377, 54, BACKGROUND),
        text(455, 391, "Bilder auswerten · Pose berechnen", 22, weight=700),
        note(195, 488, "Zeitstempel der Bilder", TEAL),
        note(794, 488, "Messwert verfügbar", AMBER),
    ]
    save(
        "latenz",
        "Rechenzeit und Messrate",
        "Zeitgestempelte Daten können auch bei verzögerter Berechnung zugeordnet werden.",
        latency,
        "Kreutzer 2016 · Kap. 8.2.1 und 8.3.2, S. 221 und 225",
    )
    gpu = [panel(56, 205, 1088, 353), title(85, 250, "Berechnungen parallel ausführen")]
    for n in range(4):
        y = 315 + 52 * n
        gpu.extend(
            (
                line(181, y, 1021, y, GRID, 2),
                rectangle(397, y - 14, 337, 28, TEAL if n % 2 == 0 else AMBER),
                dot(174, y, 6, MUTED),
                dot(1028, y, 6, MUTED),
            )
        )
    gpu.append(
        note(86, 521, "GPU-Parallelisierung als Entwicklungsperspektive der Dissertation von 2016.")
    )
    save(
        "ausblick",
        "Mögliche Beschleunigung",
        "Schematische Darstellung · keine erzielte Messrate",
        gpu,
        "Kreutzer 2016 · Kap. 8.3.2, S. 225–226",
    )


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    introductory()
    imaging()
    lighting()
    composite_target()
    pose_and_calibration()
    ending()
