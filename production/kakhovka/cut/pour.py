"""Generate A8 in metres. The animated blend runs without external scripts."""

import sys
from math import atan2, cos, pi, sin, tau
from pathlib import Path
from random import Random

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from studio.geometry import box, pipe
from studio.glassware import bake, clear, lathe, ring, rings
from studio.materials import surface, weathered
from studio.pour import BASE, RADIUS, RIM, ease, jet, levels, pose, ripple


def bottle(blue):
    pet = clear("PET", 1.56, (0.968, 0.992, 1), 0.027)
    # Reverse the B1 shoulder profile from opening.py, measured from the mouth.
    outside = [
        (0, 0.0159),
        (0.0006, 0.0166),
        (0.013, 0.0166),
        (0.016, 0.017),
        (0.0164, 0.02),
        (0.018, 0.02),
        (0.0185, 0.0168),
        (0.023, 0.017),
        (0.028, 0.021),
        (0.045, 0.039),
        (0.052, 0.044),
        (0.064, 0.047),
        (0.078, 0.048),
        (0.084, 0.044),
        (0.09, 0.048),
        (0.101, 0.048),
        (0.107, 0.044),
        (0.113, 0.048),
        (0.285, 0.048),
        (0.302, 0.046),
    ]
    inside = [(0.301, 0.045)] + [(z, r - 0.00065) for z, r in reversed(outside[7:-1])]
    body = lathe(
        "B1 · open neck",
        outside + inside + [(0.014, 0.014), (0.0006, 0.014), (0, 0.0145)],
        pet,
        loop=True,
    )
    band = lathe(
        "B1 · tamper ring",
        [(0.011, 0.0172), (0.0115, 0.0186), (0.0153, 0.0186), (0.0158, 0.0172)],
        blue,
        loop=True,
        shadow=True,
    )
    band.parent = body
    pipe(
        "Thread",
        [
            (0.0166 * cos(i * 0.1), 0.0166 * sin(i * 0.1), 0.0027 + 0.000052 * i)
            for i in range(150)
        ],
        0.00085,
        pet,
    )
    thread = bpy.context.collection.objects["Thread"]
    thread.parent = body
    thread.visible_shadow = False
    cap = lathe(
        "B1 · blue cap",
        [(0, 0.0175), (0.0007, 0.0187), (0.017, 0.0187), (0.018, 0.0176)],
        blue,
        shadow=True,
    )
    cap.location = (-0.054, -0.017, 0.0001)
    for i in range(80):
        a = tau * i / 80
        ridge = box(
            "Fluting",
            (0.0186 * cos(a), 0.0186 * sin(a), 0.009),
            (0.0008, 0.00065, 0.014),
            blue,
            0.00017,
        )
        ridge.rotation_euler.z = a
        ridge.parent = cap
    # Wetted interior of the neck with an inset meniscus at the lip.
    inner = clear("Water inside PET", 1.333, (0.87, 0.961, 0.99))
    core = lathe(
        "B1 · wetted shoulder",
        [(0.001, 0.0137), (0.014, 0.0139)] + [(z, r - 0.0008) for z, r in outside[7:]],
        inner,
    )
    core.parent = body
    return body, core


def stream_vertices(path, t, n):
    verts = []
    # Rings perpendicular to local velocity. Reverse the order for outward normals.
    for i, (x, y, z, r) in enumerate(path):
        before = path[max(i - 1, 0)]
        after = path[min(i + 1, len(path) - 1)]
        angle = atan2(after[2] - before[2], after[0] - before[0])
        for k in range(n):
            a = tau * k / n
            radius = max(0.00001, r) * (
                1
                + 0.054 * sin(3 * a + 37 * t - i * 0.5)
                + 0.028 * sin(2 * a - 44 * t + i * 0.72)
            )
            verts.append(
                (
                    x + radius * sin(angle) * cos(a),
                    y + radius * sin(a),
                    z - radius * cos(angle) * cos(a),
                )
            )
    return verts


def pool_vertices(t, level, n):
    pts = ring(RADIUS + 0.00006, BASE - 0.00008, n)
    for j in range(19, -1, -1):
        radius = RADIUS * j / 19 + 0.00006
        for x, y, z in ring(radius, level, n):
            pts.append(
                (
                    x,
                    y,
                    max(
                        BASE + 0.00002, z + ripple(x, y, t) + (0.001 if j == 19 else 0)
                    ),
                )
            )
    return pts


def foam(water, heights):
    """Entrained air rises from the moving point of impact, then clears."""
    rng = Random(81)
    for i in range(52):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1)
        obj = bpy.context.object
        obj.name = "Entrained air"
        for poly in obj.data.polygons:
            poly.flip()
            poly.use_smooth = True
        obj.visible_shadow = False
        obj.data.materials.append(water)
        period = rng.uniform(0.25, 0.68)
        phase = rng.random() * period
        radius = rng.uniform(0.00048, 0.00155)
        direction = rng.random() * tau
        depth = rng.uniform(0.004, 0.023)
        distance = rng.uniform(0.003, 0.011)
        for f, level in enumerate(heights, 1):
            t = (f - 1) / 24
            q = ((t - phase) % period) / period
            active = ease((t - 1.08) / 0.42) * (1 - ease((t - 4.9) / 0.54))
            offset = distance * (0.5 + q)
            x = -0.019 + 0.012 * ease((t - 1) / 3.9) + offset * cos(direction)
            y = offset * sin(direction)
            z = level - min(depth, (level - BASE) * 0.75) * (1 - q) - 0.001
            size = max(1e-7, radius * active * min(1, q * 8, (1 - q) * 9))
            obj.location = x, y, z
            obj.scale = size, size, size * 1.14
            obj.keyframe_insert("location", frame=f)
            obj.keyframe_insert("scale", frame=f)


def animate():
    glass = clear("Glass", 1.51, (0.99, 0.998, 1), 0.013)
    water = clear("Water", 1.333, (0.963, 0.994, 1), 0.012)
    lathe(
        "Tumbler",
        [
            (0, 0.029),
            (0.0006, 0.031),
            (0.0018, 0.0328),
            (0.004, 0.0333),
            (0.007, 0.0333),
            (0.109, 0.0333),
            (0.111, 0.0333),
            (RIM, 0.0328),
            (0.1122, 0.0321),
            (RIM, 0.0315),
            (0.111, RADIUS),
            (0.109, RADIUS),
            (0.011, RADIUS),
            (0.009, 0.0307),
            (BASE, 0.029),
            (BASE, 0.025),
        ],
        glass,
    )
    body, core = bottle(surface("Cobalt", (0.004, 0.064, 0.47), 0.31))
    pool = stream = None
    heights = list(levels())
    foam(water, heights)
    for frame, level in enumerate(heights, 1):
        t = (frame - 1) / 24
        x, z, a = pose(t)
        body.rotation_euler.y = pi / 2 - a
        body.location = (x, 0, z)
        for key in ("location", "rotation_euler"):
            body.keyframe_insert(key, frame=frame)
        # Clip the liquid to a horizontal free surface as the neck tips.
        head = -0.071 + 0.164 * ease((t - 0.38) / 0.69) * (1 - ease((t - 4.34) / 0.78))
        coords = []
        for v in core.data.vertices:
            u, vv, w = v.co
            radius = (u * u + vv * vv) ** 0.5
            edge = (w * sin(a) - head) / cos(a)
            if edge >= radius:
                coords.append((radius, 0, w))
            elif u < edge:
                span = (radius**2 - edge**2) ** 0.5
                coords.append((edge, max(-span, min(span, vv)), w))
            else:
                coords.append((u, vv, w))
        bake(core, frame, coords)
        core.hide_render = head < -0.06
        core.keyframe_insert("hide_render", frame=frame)
        core.hide_viewport = core.hide_render
        core.keyframe_insert("hide_viewport", frame=frame)
        pts = pool_vertices(t, level, 56)
        if pool is None:
            pool = rings("Drink", pts, 56, water)
        bake(pool, frame, pts)
        pool.hide_render = level <= BASE
        pool.keyframe_insert("hide_render", frame=frame)
        pool.hide_viewport = pool.hide_render
        pool.keyframe_insert("hide_viewport", frame=frame)
        path = jet(t, level)
        if path:
            px, py, pz, pr = path[-1]
            if abs(pz - level) < 0.0001:
                path[-1] = (px, py, level + ripple(px, py, t) - 0.001, pr)
            pts = stream_vertices(path, t, 20)
            if stream is None:
                stream = rings("Jet", pts, 20, water)
                stream.hide_render = True
                stream.keyframe_insert("hide_render", frame=frame - 1)
                stream.hide_viewport = stream.hide_render
                stream.keyframe_insert("hide_viewport", frame=frame - 1)
            bake(stream, frame, pts)
        if stream is not None:
            stream.hide_render = not path
            stream.keyframe_insert("hide_render", frame=frame)
            stream.hide_viewport = stream.hide_render
            stream.keyframe_insert("hide_viewport", frame=frame)


def area(pos, size, height, power, color):
    bpy.ops.object.light_add(type="AREA", location=pos)
    lamp = bpy.context.object
    lamp.data.shape = "RECTANGLE"
    lamp.data.size, lamp.data.size_y = size, height
    lamp.data.energy, lamp.data.color = power, color
    lamp.rotation_euler = (
        (Vector((0, 0, 0.1)) - lamp.location).to_track_quat("-Z", "Y").to_euler()
    )


def room():
    oak = weathered(
        "Oiled oak",
        (0.065, 0.027, 0.01),
        (0.40, 0.21, 0.094),
        (4, 160, 20),
        0.32,
        0.00075,
    )
    box("Window seat", (0, 0, -0.022), (0.95, 0.55, 0.044), oak, 0.003)
    frame = weathered(
        "Paint", (0.038, 0.063, 0.071), (0.107, 0.162, 0.164), (35, 40, 5), 0.44, 0.001
    )
    box("Sill", (0, 0.215, 0.014), (0.92, 0.065, 0.028), frame, 0.002)
    for x in (-0.107, 0.142):
        box("Mullion", (x, 0.22, 0.33), (0.022, 0.048, 0.64), frame, 0.002)
    plaster = surface("Plaster", (0.59, 0.48, 0.36))
    roof = surface("Slate", (0.043, 0.057, 0.063))
    for x in (-1.6, 0, 1.6):
        box("House", (x, 4.7, 0.1), (1.54, 1.25, 1.18), plaster)
        for sign in (-1, 1):
            box(
                "Roof", (x + sign * 0.43, 4.7, 0.89), (0.99, 1.45, 0.07), roof
            ).rotation_euler.y = sign * 0.51
            box("Window", (x + sign * 0.31, 4.05, 0.29), (0.31, 0.06, 0.47), frame)
    flood = weathered(
        "Flood outside",
        (0.043, 0.029, 0.017),
        (0.13, 0.087, 0.05),
        (4, 115, 3),
        0.15,
        0.003,
    )
    box("Flood", (0, 4, -0.14), (16, 7.4, 0.08), flood, 0)
    blue = surface("Gate", (0.018, 0.099, 0.149), 0.47)
    for i in range(11):
        box("Gate", (-0.55 + i * 0.04, 1.7, -0.018), (0.037, 0.045, 0.30), blue, 0.003)
    area((-0.33, 0.105, 0.28), 0.105, 0.48, 5, (0.72, 0.88, 1))
    area((0.39, 0.14, 0.22), 0.095, 0.44, 6, (1, 0.84, 0.59))
    area((-0.12, -0.32, 0.42), 0.34, 0.32, 2, (0.71, 0.85, 1))
    area((0, 1.8, 2.4), 3.2, 2.7, 245, (0.72, 0.86, 1))
    # Narrow highlights in the water and on the glass rim.
    area((0.26, -0.04, 0.16), 0.024, 0.37, 1.25, (0.75, 0.9, 1))


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.world = bpy.data.worlds.new("Sky")
    s.world.color = (0.41, 0.56, 0.69)
    room()
    animate()
    bpy.ops.object.camera_add(location=(0, -0.48, 0.188))
    cam = s.camera = bpy.context.object
    delta = Vector((0.002, 0, 0.114)) - cam.location
    cam.rotation_euler = delta.to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 62
    cam.data.dof.use_dof = True
    cam.data.dof.focus_distance = delta.length - 0.008
    cam.data.dof.aperture_fstop = 6.3
    s.frame_start, s.frame_end = 1, 144
    s.render.engine = "CYCLES"
    s.cycles.samples = 8
    s.cycles.max_bounces = 12
    s.cycles.transmission_bounces = 11
    s.cycles.glossy_bounces = 2
    s.cycles.diffuse_bounces = 1
    s.cycles.sample_clamp_indirect = 4
    s.cycles.caustics_reflective = False
    s.cycles.caustics_refractive = False
    s.render.resolution_x, s.render.resolution_y = 432, 768
    s.render.resolution_percentage, s.render.fps = 100, 24
    s.frame_set(1)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(
        filepath=str(ROOT / "studio/assets/pour.blend"), compress=True
    )


if __name__ == "__main__":
    build()
