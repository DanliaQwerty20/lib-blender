"""Timber jetty, metal ladder and old piles. Z=0 at the exposed bed."""

from math import cos, pi, sin

from ..geometry import box, pipe
from ..materials import weathered


def pier(rng, *, waterline=0.84):
    rand = rng.uniform
    timber = weathered(
        "Watermarked oak",
        (0.028, 0.014, 0.006),
        (0.4, 0.245, 0.13),
        (32, 32, 1.4),
        0.62,
        0.023,
        tide=waterline,
    )
    plank = weathered(
        "Deck", (0.048, 0.025, 0.014), (0.32, 0.205, 0.135), (1.2, 32, 32), 0.58, 0.016
    )
    rust = weathered(
        "Oxidised steel",
        (0.022, 0.035, 0.038),
        (0.34, 0.102, 0.027),
        (14, 14, 14),
        0.46,
        0.008,
        metal=0.62,
    )
    rope = weathered(
        "Hemp", (0.115, 0.065, 0.028), (0.55, 0.38, 0.2), (75, 75, 75), 0.7, 0.006
    )
    for y in (0, 1.46):
        box("Beam", (-3, y, 1.15), (6.34, 0.16, 0.22), plank)
        for x in (-5.7, -3.8, -1.9, 0):
            box("Pile", (x, y, 0.82), (0.21, 0.21, 2.1), timber, 0.016)
            box("Collar", (x, y, 1.72), (0.228, 0.228, 0.082), rust)
            for z in (1.11, 1.2, 1.72):
                pipe("Bolt", [(x, y - 0.09, z), (x, y - 0.126, z)], 0.021, rust)
            if x:
                pipe(
                    "Hawser",
                    [
                        (x + 1.9 * t, y, 1.61 - 0.82 * t * (1 - t))
                        for t in (j / 40 for j in range(41))
                    ],
                    0.022,
                    rope,
                )
            pipe(
                "Lashing",
                [
                    (x + 0.155 * cos(t), y + 0.155 * sin(t), 1.53 + t * 0.006)
                    for t in (j * 0.12 for j in range(161))
                ],
                0.019,
                rope,
            )
    for i in range(9):
        box(
            "Plank",
            (-3, 0.01 + i * 0.18, 1.3 + rand(-0.004, 0.004)),
            (6.32, 0.166, 0.08),
            plank,
        )
    for y in (0.47, 1.01):
        pts = [(0.29, y, 0.23), (0.29, y, 1.48)]
        pts += [
            (0.15 + 0.14 * cos(i * pi / 20), y, 1.48 + 0.14 * sin(i * pi / 20))
            for i in range(21)
        ]
        pipe("Ladder", pts + [(0.01, y, 1.34)], 0.026, rust)
    for i in range(5):
        z = 0.31 + i * 0.23
        pipe("Rung", [(0.29, 0.47, z), (0.29, 1.01, z)], 0.022, rust)
    for y in (2.9, 4.35, 5.8, 7.25, 8.7, 10.15):
        for x in (0, 1.55):
            h = rand(0.68, 1.26)
            obj = box("Remnant", (x, y, h / 2 - 0.15), (0.18, 0.18, h + 0.3), timber)
            obj.rotation_euler.y = rand(-0.14, 0.14)
