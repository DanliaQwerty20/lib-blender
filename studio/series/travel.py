"""Public transport, tickets and waiting spaces."""

from math import pi, sin

from .set import X, key


def luggage(s, at, paint="teal", angle=0):
    g = s.group("Suitcase", at)
    g.rotation_euler.z = angle
    for side in (-1, 1):
        for k in (-1, 1):
            s.cyl(
                "Caster", (0.175 * k, 0.085 * side, 0.036), 0.036, 0.039, "rubber", g, X
            )
        s.block(
            "Shell", (0, side * 0.063, 0.369), (0.462, 0.126, 0.623), paint, g, 0.054
        )
        s.block(
            "Handle rail", (0.078 * side, 0, 0.79), (0.021, 0.027, 0.29), "nickel", g
        )
        s.block("Lock", (0.078 * side, 0, 0.684), (0.031, 0.039, 0.037), "ink", g)
    s.block("Zip", (0, 0, 0.363), (0.46, 0.018, 0.615), "ink", g)
    for i in range(-3, 4):
        s.block(
            "Rib", (i * 0.054, -0.126, 0.367), (0.027, 0.018, 0.51), paint, g, 0.009
        )
    s.block("Handle", (0, 0, 0.949), (0.194, 0.041, 0.046), "ink", g)
    s.line(
        "Loop",
        [
            (0.079, 0, 0.86),
            (0.139, -0.043, 0.911),
            (0.19, -0.12, 0.76),
            (0.076, 0, 0.85),
        ],
        0.004,
        "clay",
        g,
    )
    s.block(
        "Tag",
        (0.186, -0.126, 0.698),
        (0.082, 0.011, 0.158),
        "ochre",
        g,
        0.008,
        (0, -0.17, 0),
    )
    return g


def ticket(s, at, angle=0, paint="teal"):
    g = s.group("Ticket", at)
    g.rotation_euler.z = angle
    s.block("Boarding card", (0, 0, 0), (0.31, 0.142, 0.004), "ivory", g, 0.002)
    s.block("Stripe", (0, 0.05, 0.002), (0.309, 0.025, 0.002), paint, g)
    s.block("Stub", (0.118, -0.012, 0.003), (0.067, 0.115, 0.002), "paper", g)
    for i in range(10):
        s.block(
            "Perforation",
            (0.083, i * 0.0135 - 0.061, 0.004),
            (0.002, 0.006, 0.001),
            "coal",
            g,
            0,
        )
    for i in range(17):
        s.block(
            "Bars",
            (0.095 + i * 0.0029, -0.009, 0.005),
            (0.001 + i % 3 * 0.00043, 0.067, 0.001),
            "coal",
            g,
            0,
        )
    return g


def bus(s, at, paint="teal", parent=None):
    """Coach points along +Y. Units are metres."""
    g = s.group("Coach", at, parent)
    s.block("Body", (0, 0, 1.67), (2.38, 9, 2.64), "ivory", g, 0.23)
    s.block("Skirt", (0, 0, 0.898), (2.414, 8.96, 0.97), paint, g, 0.095)
    for k in (-1, 1):
        for i in range(7):
            y = (i - 3) * 1.198
            s.block(
                "Side glass",
                (1.188 * k, y, 2.127),
                (0.047, 1.134, 1.17),
                "pane",
                g,
                0.021,
            )
            s.block("Marker", (1.212 * k, y, 0.938), (0.036, 0.103, 0.057), "ochre", g)
        for y in (-2.85, 2.89):
            s.cyl("Tire", (1.19 * k, y, 0.476), 0.475, 0.271, "rubber", g, X, 0.049)
            s.cyl("Wheel", (1.34 * k, y, 0.476), 0.297, 0.03, "nickel", g, X)
            s.cyl("Hub", (1.366 * k, y, 0.476), 0.134, 0.05, "coal", g, X)
        s.block("Glass", (0, 4.49 * k, 2.054), (2.13, 0.089, 1.355), "pane", g, 0.041)
        s.block("Bumper", (0, 4.507 * k, 0.571), (2.29, 0.138, 0.222), "coal", g)
        for j in (-1, 1):
            s.block(
                "Lights",
                (0.82 * j, 4.487 * k, 1.037),
                (0.384, 0.086, 0.2),
                "warm" if k == 1 else "red",
                g,
            )
        s.block("Roof hatch", (0, 1.873 * k, 3.015), (1.41, 1.45, 0.115), "stone", g)
    return g


def lounge(s):
    s.ground()
    s.rig(3.2)
    s.block("Daylight", (0, 4, 2.1), (28, 0.1, 6), "sky")
    for j in range(19):
        x = (j - 9) * 0.74
        s.block("Window stile", (x, 2.7, 2.07), (0.054, 0.13, 4.4), "nickel")
        s.block(
            "Apron",
            (x, 3.5, 0.436 + 0.136 * sin(j * 4)),
            (0.71, 0.34, 1.089 + 0.28 * sin(j * 4)),
            "fog",
        )
    for row in (0, 1.47):
        for j in range(-4, 5):
            g = s.group("Terminal seat", (j * 0.65, row, 0))
            s.block("Seat", (0, 0, 0.441), (0.578, 0.554, 0.123), "blue", g, 0.057)
            s.block(
                "Back",
                (0, 0.283, 0.752),
                (0.578, 0.118, 0.612),
                "teal",
                g,
                0.055,
                (-0.13, 0, 0),
            )
            s.block("Crossbar", (0, 0, 0.344), (0.65, 0.127, 0.069), "nickel", g)
            s.block("Leg", (0, 0, 0.17), (0.069, 0.14, 0.338), "coal", g)
            s.block("Foot", (0, 0, 0.028), (0.092, 0.519, 0.055), "nickel", g)
            s.line(
                "Arm",
                [
                    (0.316, -0.195, 0.394),
                    (0.316, -0.195, 0.598),
                    (0.316, 0.189, 0.598),
                    (0.316, 0.189, 0.4),
                ],
                0.023,
                "nickel",
                g,
            )
    for k in (-1, 1):
        s.line("Hanger", [(0.745 * k, 0.52, 1.96), (0.745 * k, 0.52, 4)], 0.014, "coal")
    s.block("Arrival sign", (0, 0.52, 1.838), (1.93, 0.16, 0.41), "ink")
    s.block("Status bar", (-0.837, 0.43, 1.838), (0.087, 0.025, 0.26), "ochre")
    s.camera(
        (1.17, -2.14, 0.86), (0.115, -3.76, 1.04), (0, 0, 0.732), (0, 0, 1.01), lens=45
    )


def week(s):
    s.ground()
    s.rig(1.37)
    luggage(s, (0.05, 0.06, 0), "teal", -0.24)
    luggage(s, (-0.422, 0.58, 0), "clay", 0.16)
    for i in range(7):
        t = ticket(
            s,
            (-0.255 + i * 0.074, -0.267 - i * 0.025, 0.005 + 0.007 * i),
            -0.3 + i * 0.14,
            "blue" if i < 6 else "ochre",
        )
        key(t, "location", tuple(t.location), 6 * i + 1)
        key(t, "location", (-0.02, -0.31, 0.005 + i * 0.007), 6 * i + 43)
        key(t, "rotation_euler", tuple(t.rotation_euler), 6 * i + 1)
        key(t, "rotation_euler", (0, 0, -0.14), 6 * i + 43)
    s.camera(
        (0.85, -1.81, 1.41),
        (0.42, -1.24, 0.975),
        (0, -0.11, 0.34),
        (0, -0.26, 0.158),
        lens=42,
    )


def exchange(s):
    s.ground()
    s.rig(18)
    s.block("Road", (0, 0, 0.002), (8.2, 80, 0.006), "coal")
    for i in range(-11, 12):
        s.block("Mark", (0, i * 3.5, 0.009), (0.112, 1.61, 0.008), "ivory")
    for k in (-1, 1):
        s.block("Margin", (k * 3.76, 0, 0.01), (0.091, 80, 0.008), "paper")
        coach = bus(s, (1.89 * k, 0, 0.012), "teal" if k == 1 else "ochre")
        coach.rotation_euler.z = 0 if k == 1 else pi
        key(coach, "location", (1.89 * k, -7.3 * k, 0.012), 1)
        key(coach, "location", (1.89 * k, 7.3 * k, 0.012), 96)
    s.camera((4.7, -8.7, 20.5), (-1.5, -7.8, 23.2), (0, 0, 1.21), lens=38)


def evacuation(s):
    s.ground()
    s.rig(3.1)
    g = bus(s, (0, 2.28, 0), "teal")
    g.rotation_euler.z = pi / 2
    luggage(s, (-0.148, 0.18, 0), "ochre", -0.18)
    s.block("Bench", (0.04, -0.46, 0.25), (1.91, 0.427, 0.051), "wood")
    for k in (-1, 1):
        s.block("Support", (0.748 * k, -0.46, 0.131), (0.065, 0.312, 0.262), "coal")
    ticket(s, (-0.054, -0.426, 0.278), -0.185)
    ticket(s, (0.044, -0.52, 0.287), 0.134, "ochre")
    s.camera(
        (0.287, -1.34, 0.969),
        (-0.594, -2.13, 1.232),
        (0, -0.381, 0.406),
        (0.045, 0, 0.742),
        lens=45,
        stop=2.1,
    )


def ferry(s):
    s.rig(25)
    from studio.materials import weathered

    s.m["water"] = weathered(
        "Crossing",
        (0.012, 0.087, 0.113),
        (0.094, 0.247, 0.251),
        (0.53, 2, 1),
        0.18,
        0.18,
    )
    s.ground("water")
    g = s.group("Ferry")
    s.block("Hull", (0, 0, 0.25), (7.7, 17, 1.97), "teal", g, 0.81)
    s.block("Boot stripe", (0, 0, 0.543), (7.75, 16.75, 0.243), "red", g, 0.114)
    s.block("Deck", (0, 0, 1.24), (7.52, 16.51, 0.223), "stone", g)
    bus(s, (-0.795, -1.52, 1.36), "ochre", g)
    for side in (-1, 1):
        s.block("Bulwark", (3.611 * side, 0, 1.86), (0.22, 16, 0.98), "ivory", g)
        for i in range(8):
            s.cyl(
                "Fender",
                (3.855 * side, i * 1.94 - 6.64, 1.26),
                0.434,
                0.25,
                "rubber",
                g,
                X,
                0.108,
            )
        s.block("Pillar", (side * 3.15, 4.755, 3.04), (0.61, 1.81, 3.72), "ivory", g)
    s.block("Bridge", (0, 4.78, 5.63), (7.25, 2.86, 2.49), "ivory", g, 0.13)
    for j in range(-3, 4):
        s.block("Window", (j * 0.95, 3.347, 5.87), (0.795, 0.065, 0.975), "pane", g)
    s.block("Roof", (0, 4.78, 6.968), (7.582, 3.134, 0.23), "teal", g)
    s.cyl("Mast", (0, 4.75, 8.03), 0.088, 2.03, "coal", g)
    s.cyl("Lamp", (0, 4.75, 9.105), 0.139, 0.22, "warm", g)
    key(g, "location", (0, -1.54, 0), 1)
    key(g, "location", (0, 1.54, 0), 96)
    s.camera((11.52, -25, 19.9), (7, -25, 19.5), (0, 0, 2.67), lens=40)
