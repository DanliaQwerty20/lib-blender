"""Desktop objects for episodes about dates, papers, news and working shifts."""

from math import cos, sin, tau

from studio.glassware import lathe

from .set import Y, key


def clock(s, at, scale=1):
    g = s.group("Desk clock", at)
    g.scale = (scale,) * 3
    for r, y, h, material in [
        (0.29, 0, 0.13, "ink"),
        (0.281, -0.06, 0.04, "brass"),
        (0.26, -0.078, 0.014, "ivory"),
    ]:
        s.cyl("Clock", (0, y, 0.31), r, h, material, g, Y)
    for i in range(60):
        a = i * tau / 60
        s.block(
            "Tick",
            (0.218 * sin(a), -0.088, 0.31 + 0.218 * cos(a)),
            (0.012 if i % 5 == 0 else 0.004, 0.005, 0.041 if i % 5 == 0 else 0.016),
            "coal",
            g,
            0.001,
            (0, a, 0),
        )
    for k in (-1, 1):
        s.block("Foot", (0.14 * k, 0, 0.035), (0.059, 0.092, 0.07), "brass", g)
    for r, a, mat in [(0.066, -0.03, "ink"), (0.094, -0.1, "coal"), (0.1, 5.82, "red")]:
        h = s.group("Hand", (0, -0.099 if mat != "red" else -0.108, 0.31), g)
        s.block(
            "Hand", (0, 0, r), (0.006 if mat == "red" else 0.014, 0.006, 2 * r), mat, h
        )
        h.rotation_euler.y = a
        if mat == "red":
            key(h, "rotation_euler", (0, a, 0), 1)
            key(h, "rotation_euler", (0, tau, 0), 96)
    s.cyl("Pin", (0, -0.12, 0.31), 0.019, 0.02, "brass", g, Y)
    return g


def sheets(s, at, angle=0, cover="teal", parent=None):
    g = s.group("File", at, parent)
    g.rotation_euler.z = angle
    s.block("Cover", (0, 0, 0.012), (0.67, 0.92, 0.024), cover, g)
    for i in range(6):
        s.block(
            "Paper",
            (0, 0, 0.027 + i * 0.004),
            (0.596, 0.84, 0.003),
            "paper",
            g,
            0.001,
            (0, 0, 0.008 * sin(i * 3)),
        )
    s.block("Clip", (0, 0.395, 0.054), (0.184, 0.063, 0.012), "nickel", g)
    s.block("Grip", (0, 0.434, 0.066), (0.122, 0.021, 0.022), "coal", g)
    return g


def reel(s, at):
    g = s.group("Projection reel", at)
    s.cyl("Film roll", (0, 0, 0.067), 0.366, 0.089, "ink", g)
    for j in range(9):
        r = 0.25 + j * 0.012
        lathe(
            "Wound film",
            [(0.111, r), (0.114, r), (0.114, r - 0.002), (0.111, r - 0.002)],
            s.m["clay"],
            loop=True,
            shadow=True,
        ).parent = g
    for z in (0.012, 0.125):
        lathe(
            "Rim",
            [(z, 0.43), (z + 0.019, 0.43), (z + 0.019, 0.378), (z, 0.378)],
            s.m["nickel"],
            loop=True,
            shadow=True,
        ).parent = g
        for i in range(8):
            a = i * tau / 8
            s.block(
                "Spoke",
                (0.238 * cos(a), 0.238 * sin(a), z + 0.009),
                (0.3, 0.082, 0.018),
                "nickel",
                g,
                0.007,
                (0, 0, a),
            )
            s.cyl(
                "Rivet",
                (0.399 * cos(a), 0.399 * sin(a), z + 0.02),
                0.009,
                0.006,
                "ink",
                g,
            )
    s.cyl("Hub", (0, 0, 0.08), 0.126, 0.148, "nickel", g)
    s.cyl("Bearing", (0, 0, 0.165), 0.074, 0.022, "brass", g)
    s.cyl("Spindle", (0, 0, 0.18), 0.036, 0.02, "coal", g)
    return g


def atlas(s):
    """Schematic national outline. Regional emphasis indicates geography only."""
    import json
    from pathlib import Path

    from studio.geometry import mesh

    path = Path(__file__).resolve().parents[1] / "assets/series/ukraine.json"
    lines = json.loads(path.read_text(encoding="utf-8"))
    g = s.group("Ukraine silhouette", (5, 0, 0.002))
    s.block("Plate", (0, 0, 0.023), (1.54, 1.086, 0.046), "ink", g, 0.016)
    s.block("Paper", (0, 0, 0.048), (1.47, 1.025, 0.004), "ivory", g)
    for i in range(-6, 7):
        s.block("Grid", (0.106 * i, 0, 0.051), (0.001, 1, 0.001), "sand", g, 0)
    for j in range(-4, 5):
        s.block("Grid", (0, 0.106 * j, 0.051), (1.44, 0.001, 0.001), "sand", g, 0)
    pts = [(x, y, 0.064) for x, y in lines["outline"][:-1]]
    face = mesh("Ukraine", pts, [tuple(reversed(range(len(pts))))], s.m["teal"])
    face.parent = g
    solid = face.modifiers.new("Board thickness", "SOLIDIFY")
    solid.thickness = 0.01
    s.line("Border", [(x, y, 0.065) for x, y in lines["outline"]], 0.0025, "brass", g)
    s.line(
        "Crimea focus",
        [(x, y, 0.069) for x, y in lines["peninsula"]],
        0.004,
        "ochre",
        g,
    )
    s.light((4.5, -0.4, 1.75), 88, 1.4, (1, 0.86, 0.63), (5, 0, 0))
    s.light((5.64, 0.6, 1.35), 55, 1.6, (0.63, 0.8, 1), (5, 0, 0))


def timeline(s):
    s.ground("linen")
    s.rig(0.86)
    s.block("Lightbox", (0.14, -0.38, 0.011), (0.445, 1.14, 0.021), "coal")
    s.block("Diffuser", (0.14, -0.38, 0.023), (0.346, 1.07, 0.004), "warm")
    spool = reel(s, (-0.433, 0.443, 0.003))
    for x in (-0.06, 0.051, 0.157, 0.267):
        s.block("Vent", (x, 0.635, 0.21), (0.028, 0.44, 0.01), "ink")
    strip = s.group("Perforated film", (0.144, 0.405, 0.032))
    for i in range(-2, 10):
        y = -0.13 - i * 0.26
        s.block("Negative", (0, y, 0), (0.248, 0.26, 0.004), "clay", strip, 0.001)
        s.block("Frame", (0, y, 0.003), (0.216, 0.224, 0.002), "pane", strip, 0)
        for k in (-1, 1):
            s.block("Rail", (k * 0.15, y, 0), (0.01, 0.26, 0.004), "clay", strip, 0)
            for j in range(6):
                s.block(
                    "Bridge",
                    (k * 0.134, y + (j - 2.5) * 0.26 / 6, 0),
                    (0.022, 0.022, 0.004),
                    "clay",
                    strip,
                    0,
                )
    # The tangent speed of the outer roll matches the strip.
    for f, travel in [(1, 0), (78, 0.47), (265, 0.47), (345, 0), (529, 0), (658, 0.47)]:
        key(spool, "rotation_euler", (0, 0, -travel / 0.366), f)
        key(strip, "location", (0.144, 0.405 - travel, 0.032), f)
    # More film unrolls at the tangent, hidden under the feed gate.
    s.block("Feed housing", (0.15, 0.64, 0.12), (0.335, 0.708, 0.18), "coal", b=0.032)
    s.block("Drive housing", (-0.046, 0.6, 0.078), (0.091, 0.422, 0.14), "coal")
    s.block("Gate", (0.15, 0.285, 0.126), (0.345, 0.023, 0.165), "nickel")
    for x in (-0.03, 0.327):
        s.cyl("Roller", (x, 0.252, 0.07), 0.033, 0.132, "brass")
        s.cyl("Pin", (x, 0.252, 0.141), 0.016, 0.016, "ink")
    # The paper and the lightbox share the desk. Use the actual source in post.
    file = sheets(s, (-0.514, -0.63, 0.001), -0.056)
    mark = s.block(
        "Paragraph marker", (-0.24, 0.148, 0.055), (0.48, 0.009, 0.002), "red", file, 0
    )
    for f, v in [(361, 0.001), (478, 1)]:
        key(mark, "scale", (v, 1, 1), f)
        key(mark, "location", (-0.24 + 0.24 * v, 0.148, 0.055), f)
    atlas(s)
    s.light((-0.44, -0.58, 0.44), 24, 0.27, (1, 0.51, 0.21))
    s.camera(
        (0.51, -0.89, 1.21),
        (0.015, -1.32, 2.55),
        (0.106, -0.135, 0.052),
        (-0.168, -0.065, 0.05),
        stop=3,
    )


def ballots(s):
    s.ground("floor")
    s.rig(1.3)
    for j, (x, y) in enumerate([(-0.238, 0.28), (0.227, -0.25)]):
        g = s.group("Voting box", (x, y, 0))
        g.rotation_euler.z = (-0.1, 0.1)[j]
        s.block(
            "Body", (0, 0, 0.295), (0.495, 0.413, 0.59), ("teal", "fog")[j], g, 0.028
        )
        for k in (-1, 1):
            s.block("Slot lip", (0, k * 0.119, 0.606), (0.52, 0.208, 0.039), "ivory", g)
            s.block("Slot end", (k * 0.23, 0, 0.606), (0.06, 0.041, 0.039), "ivory", g)
            s.block(
                "Clip", (k * 0.193, -0.222, 0.564), (0.051, 0.026, 0.1), "nickel", g
            )
        s.block("Slot", (0, 0, 0.594), (0.4, 0.033, 0.004), "ink", g)
        paper = s.group("Ballot", (0, 0, 0.855), g)
        s.block("Slip", (0, 0, 0), (0.31, 0.005, 0.429), "paper", paper)
        s.block(
            "Tab", (0, -0.003, 0.163), (0.28, 0.002, 0.021), ("blue", "ochre")[j], paper
        )
        for k in range(3):
            s.block(
                "Field",
                (-0.103, -0.003, 0.075 - 0.066 * k),
                (0.035, 0.002, 0.035),
                "stone",
                paper,
            )
        key(paper, "location", (0, 0, 0.86), 1 + j * 31)
        key(paper, "location", (0, 0, 0.32), 54 + j * 34)
    s.camera((0.45, -2.36, 1.79), (-0.34, -2.15, 1.87), (0, 0, 0.51), lens=46)


def minsk(s):
    s.ground("wood")
    s.rig(1.1)
    g = sheets(s, (0.03, -0.084, 0), -0.18)
    s.block("First paragraph", (0, 0.223, 0.053), (0.49, 0.074, 0.002), "ivory", g, 0)
    mark = s.block(
        "Underline", (-0.24, 0.185, 0.055), (0.48, 0.012, 0.002), "red", g, 0
    )
    for f, v in [(1, 0.002), (63, 1)]:
        key(mark, "scale", (v, 1, 1), f)
        key(mark, "location", (-0.24 + 0.24 * v, 0.185, 0.055), f)
    clock(s, (-0.076, 0.55, 0))
    pen = s.group("Fountain pen", (0.224, -0.17, 0.071))
    pen.rotation_euler.z = -0.42
    for y, r, h, m in [
        (0, 0.019, 0.36, "ink"),
        (0.164, 0.02, 0.016, "brass"),
        (-0.16, 0.02, 0.01, "brass"),
        (0.205, 0.012, 0.057, "brass"),
    ]:
        s.cyl("Pen", (0, y, 0), r, h, m, pen, Y)
    s.camera(
        (0.31, -1.26, 1.25),
        (-0.23, -1.58, 1.07),
        (0.024, 0.068, 0.058),
        (-0.02, 0.212, 0.242),
        lens=46,
        stop=3,
    )


def press(s):
    s.ground()
    s.rig(1.7)
    for j in range(43):
        s.cyl(
            "Drape",
            ((j - 21) * 0.127, 1.47, 1.4),
            0.083,
            3.8,
            "teal" if j % 2 else "blue",
            n=20,
        )
    s.block("Lectern", (0, 0, 0.49), (0.845, 0.46, 0.98), "wood", b=0.043)
    s.block("Top", (0, 0, 1.015), (1.05, 0.582, 0.084), "coal", b=0.022)
    s.block("Face", (0, -0.241, 0.724), (0.659, 0.025, 0.298), "teal")
    s.block("Trim", (0, -0.26, 0.875), (0.664, 0.01, 0.022), "brass")
    for k in (-1, 1):
        x = k * 0.31
        s.cyl("Socket", (x, -0.115, 1.078), 0.05, 0.05, "ink")
        s.line(
            "Gooseneck",
            [
                (x, -0.115, 1.081),
                (x, -0.115, 1.21),
                (0.79 * x, -0.08, 1.315),
                (0.5 * x, 0.036, 1.425),
            ],
            0.012,
            "ink",
        )
        g = s.group("Microphone", (0.5 * x, 0.036, 1.425))
        g.rotation_euler = (-0.78, -0.32 * k, 0)
        s.cyl("Collar", (0, 0, 0), 0.021, 0.069, "nickel", g)
        s.cyl("Foam", (0, 0, 0.08), 0.043, 0.133, "linen", g, b=0.032)
    s.camera(
        (0.85, -2.35, 1.51), (-0.28, -2.03, 1.36), (0, 0, 1.12), (0, 0, 1.27), stop=2
    )


def shift(s):
    s.ground("linen")
    s.rig(0.96, 0.2)
    clock(s, (0.178, 0.34, 0), 0.73)
    calendar = s.group("Calendar", (-0.181, 0.27, 0))
    calendar.rotation_euler.x = -0.19
    s.block("Calendar base", (-0.16, 0.325, 0.013), (0.37, 0.2, 0.026), "ink")
    s.block("Page", (0, 0, 0.166), (0.324, 0.03, 0.287), "ivory", calendar)
    s.block("Band", (0, -0.018, 0.276), (0.32, 0.008, 0.044), "wine", calendar)
    for j in range(28):
        s.block(
            "Day",
            ((j % 7 - 3) * 0.039, -0.019, 0.211 - 0.041 * (j // 7)),
            (0.027, 0.008, 0.028),
            "ochre" if j % 7 == 6 else "stone",
            calendar,
        )
    for j in range(9):
        s.cyl("Binding", ((j - 4) * 0.03, 0, 0.313), 0.006, 0.049, "brass", calendar, Y)
    s.line(
        "Lanyard",
        [
            (-0.087, -0.014, 0.016),
            (-0.273, 0.083, 0.01),
            (-0.48, 0.051, 0.011),
            (-0.5, -0.35, 0.014),
            (-0.327, -0.54, 0.014),
        ],
        0.013,
        "blue",
    )
    g = s.group("Badge", (-0.014, -0.129, 0.012))
    g.rotation_euler.z = 0.49
    s.block("Holder", (0, 0, 0), (0.245, 0.336, 0.018), "blue", g)
    s.block("Insert", (0, -0.005, 0.011), (0.22, 0.29, 0.007), "paper", g)
    s.block("Photo", (-0.045, 0.056, 0.016), (0.102, 0.12, 0.004), "stone", g)
    s.block("Clip", (0, 0.161, 0.021), (0.045, 0.071, 0.016), "nickel", g)
    sun = s.light((-0.7, 0.45, 0.8), 120, 0.42, (1, 0.71, 0.39))
    for f, e in [(1, 105), (34, 0), (65, 105), (96, 0)]:
        key(sun.data, "energy", e, f)
    s.camera(
        (0.36, -1.28, 1.36),
        (0.01, -1.38, 1.05),
        (0, 0, 0.082),
        (0.018, 0.087, 0.126),
        lens=45,
    )
