"""Procedural reservoir bed with distant banks, reeds and standing water."""

from math import cos, pi, sin
from random import Random

from ..geometry import box, mesh, pipe
from ..materials import surface, weathered


def bed(x, y):
    return (
        0.047 * sin(2 * x + y) * cos(1.7 * y)
        + 0.018 * sin(6 * x - y) * cos(4 * y)
        + 0.008 * cos(14 * y + 5 * x)
        + 0.004 * sin(40 * x + 17 * y)
        - 0.035 * max(y - 6, 0)
    )


def shore(rng, *, stones_count=430, reeds_count=35):
    rand = rng.uniform
    mud = weathered(
        "Silt", (0.035, 0.022, 0.015), (0.24, 0.16, 0.095), (2, 3, 3), 0.38, 0.048
    )
    water = weathered(
        "Ripples", (0.045, 0.095, 0.102), (0.14, 0.23, 0.25), (2, 28, 2), 0.105, 0.006
    )
    pools = surface("Standing water", (0.07, 0.052, 0.034), 0.08)
    n = 280
    verts = []
    for j in range(361):
        for i in range(n):
            x, y = (i - 130) * 0.05, j * 0.05 - 5
            verts.append((x, y, bed(x, y)))
    faces = [(i, i + 1, i + n + 1, i + n) for i in range(n * 360) if (i + 1) % n]
    ground = mesh("Exposed bed", verts, faces, mud)
    for p in ground.data.polygons:
        p.use_smooth = True
    box("Pools", (0, 0.5, -0.046), (30, 12, 0.05), pools, 0)
    box("Reservoir", (0, 54, -0.093), (130, 96, 0.05), water, 0)
    for k in range(3):
        far = surface("Haze", (0.29 + k * 0.15, 0.35 + k * 0.14, 0.38 + k * 0.13))
        verts = []
        for i in range(-200, 201):
            x = i * 0.35
            h = (
                1.1
                + k * 1.65
                + 0.55 * sin(x * 0.13 + k * 4)
                + 0.3 * cos(x * 0.33)
                + rand(0, 0.35)
            )
            verts.extend([(x, 43 + k * 13, -1), (x, 43 + k * 13, h)])
        mesh(
            "Far bank", verts, [(i, i + 2, i + 3, i + 1) for i in range(0, 800, 2)], far
        )
    forest = Random(23)
    foliage = [
        surface("Willows", (c * 0.83, c, c * 0.95)) for c in (0.19, 0.23, 0.26, 0.31)
    ]
    for i in range(520):
        x = forest.uniform(-55, 18)
        y = forest.uniform(33, 41)
        h = forest.uniform(0.45, 1.3) * (1 + 0.4 * sin(x))
        verts = []
        for j in range(13):
            a = j * pi / 12
            verts.extend(
                [
                    (x + h * cos(a), y, -0.5),
                    (
                        x + h * cos(a),
                        y,
                        h * (0.42 + sin(a) * forest.uniform(0.75, 1.15)),
                    ),
                ]
            )
        mesh(
            "Willow crown",
            verts,
            [(j, j + 2, j + 3, j + 1) for j in range(0, 24, 2)],
            forest.choice(foliage),
        )
    stones = [
        surface("Pebble", (c, c * 0.87, c * 0.72)) for c in (0.045, 0.095, 0.18, 0.27)
    ]
    for i in range(stones_count):
        x, y = rand(-2, 5), rand(-3, 6)
        r = rand(0.012, 0.065)
        verts = [
            (
                rand(0.7, 1.3) * r * cos(a * pi / 4),
                r * 0.63 * sin(a * pi / 4),
                rand(-0.01, 0.01),
            )
            for a in range(8)
        ]
        verts.append((0, 0, r * 0.56))
        obj = mesh(
            "Pebble", verts, [(j, (j + 1) % 8, 8) for j in range(8)], rng.choice(stones)
        )
        obj.location = x, y, bed(x, y)
        obj.rotation_euler.z = rand(0, pi)
    reeds = surface("Dry rushes", (0.32, 0.19, 0.075))
    for _ in range(reeds_count):
        x, y = rand(-2, 5), rand(-2, 6)
        for _ in range(9):
            z = bed(x, y) - 0.035
            dx, dy = rand(-0.18, 0.18), rand(-0.1, 0.1)
            pipe(
                "Rush",
                [
                    (x, y, z),
                    (x + dx * 0.4, y + dy * 0.4, z + 0.08),
                    (x + dx, y + dy, z + rand(0.1, 0.38)),
                ],
                0.003,
                reeds,
            )
