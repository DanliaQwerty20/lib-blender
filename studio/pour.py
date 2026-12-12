"""A gravity-driven free jet, SI units. No Blender dependency."""

from math import cos, exp, hypot, pi, sin, sqrt

G = 9.81
START, STOP = 0.68, 4.77
BASE, RIM = 0.008, 0.112
RADIUS = 0.031
RATE = 62e-6  # cubic metres / s
DT = 1 / 480


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def pose(t):
    """Lip centre and elevation of the bottle axis (toward the base)."""
    enter = ease(t / 0.68)
    leave = ease((t - 4.77) / 0.91)
    tilt = ease((t - 0.52) / 0.65) - ease((t - 4.27) / 0.64)
    angle = -0.19 + 0.33 * (enter - leave) + 0.29 * tilt + 0.009 * sin(4 * t)
    return (
        0.024 + 0.044 * (1 - enter) + 0.080 * leave + 0.001 * sin(4 * t),
        0.187 + 0.024 * (1 - enter) + 0.05 * leave + 0.0012 * cos(3 * t),
        angle,
    )


def flux(t):
    return (
        RATE
        * ease((t - START) / 0.27)
        * ease((STOP - t) / 0.26)
        * (1 + 0.045 * sin(12 * t))
    )


def particle(emission, age):
    """Return x,y,z and cross-section radius of the travelling parcel."""
    x, z, a = pose(emission)
    speed = 0.27 + 0.012 * sin(8 * emission)
    vx, vz = -speed * cos(a), -speed * sin(a)
    r = sqrt(flux(emission) / (pi * hypot(vx, vz - G * age)))
    return (
        x + 0.005 * sin(a) + age * vx,
        0.00042 * sin(16 * emission),
        z - 0.005 * cos(a) + age * vz - 0.5 * G * age**2,
        r,
    )


def levels(frames=144, fps=24):
    """Integrate only parcels that have reached the rising surface."""
    level = BASE
    flying = []
    step = 0
    for frame in range(frames):
        t = frame / fps
        while step * DT < t:
            now = step * DT
            if START < now < STOP:
                flying.append(now)
            while flying and particle(flying[0], now - flying[0])[2] <= level:
                level += flux(flying.pop(0)) * DT / (pi * RADIUS**2)
            step += 1
        yield level


def jet(t, level, count=44):
    """Centreline with a travelling head and detached tail, from lip to pool."""
    if t <= START or t >= STOP + 0.25:
        return []
    lo, hi = max(0.0, t - STOP), min(0.25, t - START)

    def point(age):
        return particle(t - age, age)

    if point(lo)[2] <= level:
        return []
    if point(hi)[2] < level:
        left, right = lo, hi
        for _ in range(18):
            mid = (left + right) * 0.5
            if point(mid)[2] > level:
                left = mid
            else:
                right = mid
        hi = right
    return [point(lo + (hi - lo) * i / (count - 1)) for i in range(count)]


def ripple(x, y, t):
    """Damped waves and a depression around the impact point."""
    d = hypot(x + 0.013, y)
    strength = ease((t - 0.86) / 0.22) * exp(-max(0, t - 4.83) * 6)
    return strength * (
        0.00165 * sin(530 * d - 34 * t) * exp(-38 * d)
        - 0.002 * exp(-19000 * d * d)
        + 0.00055 * sin(310 * y + 28 * t)
    )
