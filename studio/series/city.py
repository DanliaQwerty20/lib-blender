"""Kitchen, public square, retail and distribution props."""

from math import cos, pi, sin, tau

from studio.geometry import mesh

from .set import X, key


def lamp(s, at):
    g = s.group("Table lamp", at)
    s.cyl("Base", (0, 0, 0.026), 0.146, 0.052, "teal", g, b=0.016)
    s.cyl("Stand", (0, 0, 0.264), 0.017, 0.44, "brass", g)
    s.cyl("Switch", (0, -0.077, 0.059), 0.017, 0.019, "brass", g)
    from studio.glassware import lathe

    lathe(
        "Shade",
        [
            (0.356, 0.186),
            (0.367, 0.186),
            (0.575, 0.102),
            (0.58, 0.095),
            (0.575, 0.09),
            (0.366, 0.177),
        ],
        s.m["teal"],
        loop=True,
        shadow=True,
    ).parent = g
    strength = s.glow("Bulb", (1, 0.63, 0.24), 5)
    s.cyl("Diffuser", (0, 0, 0.37), 0.173, 0.019, "Bulb", g)
    glow = s.light(
        (at[0], at[1], at[2] + 0.35), 12, 0.215, (1, 0.55, 0.177), (0.06, -0.2, at[2])
    )
    for f, power in [(1, 1), (39, 1), (40, 0), (96, 0)]:
        key(glow.data, "energy", power * 16, f)
        key(strength, "default_value", power * 5, f)


def keys(s, at):
    g = s.group("House key", at)
    g.rotation_euler.z = 0.52
    for radius, x, m in [(0.046, 0, "nickel"), (0.032, 0.065, "brass")]:
        s.line(
            "Ring",
            [
                (x + radius * cos(i * tau / 48), radius * sin(i * tau / 48), 0.007)
                for i in range(49)
            ],
            0.004,
            m,
            g,
        )
    s.block("Blade", (0.161, 0, 0.007), (0.151, 0.028, 0.012), "brass", g)
    for i in range(4):
        s.block(
            "Tooth",
            (0.173 + 0.017 * i, -0.018, 0.007),
            (0.01, 0.012 + i % 2 * 0.013, 0.012),
            "brass",
            g,
        )
    s.block(
        "Tag",
        (-0.067, -0.047, 0.008),
        (0.132, 0.076, 0.014),
        "jade",
        g,
        0.006,
        (0, 0, 0.67),
    )
    s.cyl("Eyelet", (-0.026, -0.018, 0.016), 0.009, 0.003, "brass", g)


def kitchen(s):
    s.scene.world.color = (0.048, 0.079, 0.153)
    s.ground("wood")
    s.block("Wall", (0, 1.58, 1.35), (7, 0.116, 3.8), "teal")
    s.block("Window", (-0.39, 1.498, 1.63), (1.54, 0.065, 1.37), "pane")
    for j in range(7):
        for i in range(8):
            s.block(
                "Opposite window",
                (-1.061 + 0.187 * i, 1.455, 1.091 + 0.159 * j),
                (0.08, 0.011, 0.106),
                "warm" if (13 * j + 7 * i) % 6 == 0 else "coal",
            )
    for x in (-1.158, -0.398, 0.365):
        s.block("Frame", (x, 1.426, 1.634), (0.055, 0.122, 1.421), "ivory")
    s.block("Sill", (-0.394, 1.388, 0.928), (1.72, 0.314, 0.083), "ivory")
    for i in range(14):
        s.block(
            "Radiator",
            (-0.965 + 0.083 * i, 1.306, 0.545),
            (0.072, 0.169, 0.626),
            "paper",
            b=0.032,
        )
    s.block("Cabinet", (0.954, 1.152, 0.469), (1.096, 0.676, 0.938), "stone")
    s.block("Worktop", (0.954, 1.152, 0.956), (1.15, 0.709, 0.054), "wood")
    s.block("Basin", (0.784, 1.122, 0.99), (0.58, 0.465, 0.023), "nickel")
    s.block("Sink", (0.784, 1.122, 1.003), (0.533, 0.422, 0.012), "coal")
    s.line(
        "Faucet",
        [(0.635, 1.345, 0.986), (0.635, 1.345, 1.237)]
        + [
            (0.635, 1.235 + 0.11 * cos(i * pi / 20), 1.237 + 0.11 * sin(i * pi / 20))
            for i in range(21)
        ]
        + [(0.635, 1.125, 1.18)],
        0.018,
        "nickel",
    )
    s.block("Kitchen table", (0, -0.138, 0.704), (1.556, 0.862, 0.065), "wood", b=0.019)
    for x in (-0.64, 0.64):
        for y in (-0.451, 0.193):
            s.block("Leg", (x, y, 0.343), (0.075, 0.075, 0.694), "wood")
    lamp(s, (0.217, -0.038, 0.737))
    keys(s, (-0.155, -0.266, 0.737))
    s.light((-0.733, 0.886, 1.937), 54, 1.06, (0.32, 0.56, 1), (0, 0, 0.71))
    s.light((0.285, -1.47, 2.54), 29, 1.4, (0.51, 0.69, 1), (0, 1.4, 1.05))
    s.camera(
        (-0.294, -1.271, 1.285),
        (-0.39, -2.576, 1.68),
        (0.028, -0.149, 0.932),
        (0.173, 0.342, 1.076),
        lens=39,
        stop=3.1,
    )


def theatre(s):
    s.ground()
    s.rig(19)
    for j in range(12):
        s.block(
            "Paving joint",
            (0, -0.67 - j * 1.35, 0.002),
            (30, 0.016, 0.005),
            "stone",
            b=0,
        )
    for j in range(21):
        s.block(
            "Paving joint",
            ((j - 10) * 1.44, -7, 0.002),
            (0.012, 16, 0.005),
            "stone",
            b=0,
        )
    s.block("Auditorium", (0, 4.41, 2.54), (12.48, 7.84, 5.08), "ivory", b=0.041)
    s.block("Roof", (0, 4.46, 5.13), (12.88, 8.24, 0.324), "coal")
    for j in range(5):
        s.block(
            "Step",
            (0, -0.624, 0.078 + j * 0.154),
            (8.44 - 0.156 * j, 3.65 - 0.36 * j, 0.158),
            "fog",
        )
    for i in range(-2, 3):
        x = i * 1.378
        s.block("Door", (x, 0.456, 1.964), (1.13, 0.14, 2.425), "ink")
        s.block("Mullion", (x, 0.376, 1.947), (0.044, 0.045, 2.42), "brass")
        s.block("Transom", (x, 0.401, 3.78), (1.1, 0.132, 0.702), "pane")
    for x in (-4.55, 4.55, -5.593, 5.593):
        for z in (1.81, 3.77):
            s.block("Window", (x, 0.44, z), (0.685, 0.137, 1.36), "teal")
            s.block("Sill", (x, 0.396, z - 0.701), (0.851, 0.382, 0.121), "fog")
    for j in range(6):
        x = (j - 2.5) * 1.378
        s.block("Plinth", (x, -1.16, 0.889), (0.622, 0.621, 0.25), "ivory")
        s.cyl("Column", (x, -1.16, 2.821), 0.211, 3.65, "paper")
        for z in (1.04, 1.192, 4.42, 4.56):
            s.cyl("Capital", (x, -1.16, z), 0.274, 0.137, "ivory")
    s.block("Frieze", (0, -0.54, 4.833), (8.15, 2.28, 0.421), "ivory")
    s.block("Cornice", (0, -0.54, 5.123), (8.481, 2.46, 0.178), "paper")
    pts = [
        (x, y, z)
        for y in (-1.65, 0.53)
        for x, z in [(-4.178, 5.182), (4.178, 5.182), (0, 6.807)]
    ]
    mesh(
        "Pediment",
        pts,
        [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)],
        s.m["ivory"],
    )
    for k in (-1, 1):
        s.block(
            "Coping",
            (k * 2.15, -0.551, 6.014),
            (4.732, 2.45, 0.14),
            "paper",
            rot=(0, k * 0.369, 0),
        )
    s.camera(
        (3.414, -19.55, 11.38),
        (0.42, -13.22, 23.33),
        (0, -0.975, 2),
        (0, -2.21, 1.09),
        lens=38,
    )


def station(s):
    s.ground()
    s.rig(3.2)
    s.block("Twilight", (0, 10, 3), (50, 0.3, 12), "teal")
    for j in range(-10, 11):
        s.block("Storefront", (j * 0.95, 7, 1.64), (0.919, 0.14, 3.28), "pane")
        s.block("Reflection", (j * 0.95, 6.91, 2.52), (0.7, 0.025, 0.085), "warm")
    s.block("Island", (0, 0, 0.094), (2.72, 1.576, 0.191), "fog", b=0.082)
    s.block("Fuel dispenser", (0, 0, 0.954), (1.02, 0.531, 1.53), "teal", b=0.053)
    s.block("Meter", (0, 0, 1.489), (1.055, 0.565, 0.598), "paper", b=0.06)
    s.block("Display", (0, -0.287, 1.537), (0.81, 0.021, 0.315), "pane")
    for j in range(3):
        s.block(
            "Selector",
            (-0.316 + 0.103 * j, -0.29, 1.291),
            (0.075, 0.02, 0.048),
            "ochre" if j == 0 else "coal",
        )
    s.block("Band", (0, -0.274, 0.452), (1.009, 0.057, 0.127), "ochre")
    for k in (-1, 1):
        s.line(
            "Hose",
            [(k * 0.47, 0, 1.57), (k * 0.697, 0, 1.57), (k * 0.737, 0, 0.641)]
            + [
                (
                    k * (0.616 + 0.121 * cos(i * pi / 20)),
                    0,
                    0.641 - 0.23 * sin(i * pi / 20),
                )
                for i in range(21)
            ]
            + [(k * 0.5, -0.182, 1.01)],
            0.022,
            "rubber",
        )
        s.block(
            "Grip",
            (k * 0.527, -0.163, 1.145),
            (0.10, 0.145, 0.339),
            "ink",
            rot=(-0.3, 0, 0),
        )
        s.block("Post", (k * 1.044, 0, 1.575), (0.13, 0.21, 3.15), "nickel")
    s.block("Canopy", (0, 0, 3.147), (5.882, 4.661, 0.282), "teal")
    s.block("Strip", (0, -0.651, 3), (2.25, 0.182, 0.047), "sky")
    s.light((0, -0.66, 2.965), 61, 1.5, (0.63, 0.93, 1), (0, 0, 1))
    g = s.group("Notice pivot", (0, -0.316, 1.28))
    s.line(
        "String", [(-0.254, 0, -0.259), (0, 0, 0), (0.254, 0, -0.259)], 0.005, "clay", g
    )
    s.block("Notice", (0, 0, -0.349), (0.618, 0.023, 0.24), "ivory", g)
    s.block("Edge", (0, -0.014, -0.443), (0.608, 0.01, 0.038), "red", g)
    for f, a in [(1, -0.28), (32, 0.16), (64, -0.07), (96, 0.012)]:
        key(g, "rotation_euler", (0, a, 0), f)
    s.camera(
        (1.38, -3.87, 1.75),
        (0.149, -2.81, 1.37),
        (0, 0, 1.199),
        (0, -0.281, 1.15),
        lens=45,
    )


def parcel(s, at, size=1, angle=0):
    g = s.group("Parcel", at)
    g.scale = (size,) * 3
    g.rotation_euler.z = angle
    s.block("Carton", (0, 0, 0.185), (0.61, 0.461, 0.37), "sand", g, 0.008)
    for k in (-1, 1):
        s.block("Tape", (0, 0.231 * k, 0.185), (0.076, 0.003, 0.37), "clay", g)
    s.block("Top tape", (0, 0, 0.372), (0.076, 0.461, 0.004), "clay", g)
    s.block("Sticker", (0.126, -0.232, 0.196), (0.219, 0.004, 0.119), "paper", g)
    for j in range(21):
        s.block(
            "Bars",
            (0.049 + j * 0.0074, -0.235, 0.196),
            (0.002 + j % 4 * 0.001, 0.003, 0.061),
            "ink",
            g,
            0,
        )
    return g


def shelf(s):
    s.ground()
    s.rig(2)
    s.block("Aisle", (0, 3, 2), (14, 0.1, 4), "teal")
    for j in (-1, 1):
        s.block("Upright", (1.71 * j, 0, 0.641), (0.042, 0.72, 1.281), "coal")
    for j in range(3):
        z = 0.31 + j * 0.416
        s.block("Shelf", (0, 0, z), (4, 0.77, 0.057), "paper")
        s.block("Price rail", (0, -0.393, z), (4, 0.021, 0.068), "teal")
        for i in range(-9, 10):
            x = i * 0.158
            if j == 1 and -2 <= i <= 2:
                continue
            paint = ["teal", "ochre", "wine"][(i // 4 + j) % 3]
            s.cyl("Tin", (x, -0.179, z + 0.159), 0.071, 0.258, paint)
            for h in (0.04, 0.28):
                s.cyl("Seam", (x, -0.179, z + h), 0.073, 0.018, "nickel")
            s.cyl("Label", (x, -0.179, z + 0.165), 0.0714, 0.106, "ivory")
            if i % 2 == 0:
                s.block("Price tag", (x, -0.406, z), (0.116, 0.004, 0.041), "ivory")
    for j in range(4):
        for i in range(-4, 5):
            parcel(s, (i * 0.71, 1.483, 0.37 * j))
    s.camera(
        (0.516, -2.723, 1.356),
        (0.033, -1.95, 1.051),
        (0, -0.21, 0.861),
        (0, -0.04, 0.862),
        lens=43,
        stop=2.3,
    )


def sorting(s):
    s.ground()
    s.rig(3)
    for k in (-1, 1):
        s.block("Rail", (0.515 * k, 0.5, 0.656), (0.093, 8.1, 0.18), "teal")
        for i in range(-3, 4):
            s.block("Leg", (0.515 * k, i, 0.331), (0.083, 0.084, 0.661), "ink")
    for j in range(-23, 31):
        axle = s.group("Axle", (0, j * 0.15, 0.691))
        s.cyl("Roller", (0, 0, 0), 0.067, 0.96, "nickel", axle, X)
        # +X rotation moves the top towards -Y at the same speed as the parcel.
        key(axle, "rotation_euler", (0, 0, 0), 1)
        key(axle, "rotation_euler", (1.8 / 0.067, 0, 0), 96)
    for i in range(3):
        g = parcel(s, (0, 0, 0.758), [1.13, 0.88, 1][i])
        for frame, y in [(1, 0.95), (96, -0.85)]:
            key(g, "location", (0, y + i * 1.51, 0.758), frame)
    for k in (-1, 1):
        for j in range(-2, 4):
            for i in range(3):
                parcel(s, (1.452 * k, j * 0.652, i * 0.37), 1, 0.018 * j)
    s.camera(
        (1.011, -2.377, 2.129),
        (0.634, -2.742, 1.842),
        (0, 0.785, 0.952),
        (0, -0.748, 0.96),
        lens=42,
        stop=2,
    )
