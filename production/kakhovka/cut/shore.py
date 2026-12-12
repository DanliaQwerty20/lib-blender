"""Generate the editable A6 scene in the studio catalogue."""

import sys
from math import cos, pi, sin
from pathlib import Path
from random import Random

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from studio.lighting import overcast
from studio.materials import surface, weathered

rng = Random(606)
rand = rng.uniform


def mesh(name, verts, faces, mat):
    data = bpy.data.meshes.new(name)
    data.from_pydata(verts, [], faces)
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    data.materials.append(mat)
    return obj


def box(name, pos, dims, mat, bevel=0.009):
    x, y, z = (d / 2 for d in dims)
    verts = [
        (a, b, c) for c in (-z, z) for a, b in [(-x, -y), (x, -y), (x, y), (-x, y)]
    ]
    faces = [(3, 2, 1, 0), (4, 5, 6, 7)] + [
        (i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4)
    ]
    obj = mesh(name, verts, faces, mat)
    obj.location = pos
    if bevel:
        edge = obj.modifiers.new("Worn edges", "BEVEL")
        edge.width, edge.segments = bevel, 3
    return obj


def pipe(name, points, radius, mat):
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth, curve.bevel_resolution = radius, 3
    line = curve.splines.new("POLY")
    line.points.add(len(points) - 1)
    for pt, co in zip(line.points, points):
        pt.co = (*co, 1)
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    curve.materials.append(mat)


def bed(x, y):
    return (
        0.047 * sin(2 * x + y) * cos(1.7 * y)
        + 0.018 * sin(6 * x - y) * cos(4 * y)
        + 0.008 * cos(14 * y + 5 * x)
        + 0.004 * sin(40 * x + 17 * y)
        - 0.035 * max(y - 6, 0)
    )


def shore():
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
    for i in range(430):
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
    for _ in range(35):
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


def pier():
    timber = weathered(
        "Watermarked oak",
        (0.028, 0.014, 0.006),
        (0.4, 0.245, 0.13),
        (32, 32, 1.4),
        0.62,
        0.023,
        tide=0.84,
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


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    overcast(s)
    shore()
    pier()
    bpy.ops.object.camera_add()
    cam = s.camera = bpy.context.object
    cam.data.lens = 42
    cam.data.dof.use_dof = True
    cam.data.dof.aperture_fstop = 4
    for frame, x in [(1, 1.45), (144, 3.55)]:
        cam.location = (x, -3.65, 1.13)
        delta = Vector((0.45, 0.65, 0.88)) - cam.location
        cam.rotation_euler = delta.to_track_quat("-Z", "Y").to_euler()
        cam.data.dof.focus_distance = delta.length
        cam.data.keyframe_insert("dof.focus_distance", frame=frame)
        for path in ("location", "rotation_euler"):
            cam.keyframe_insert(path, frame=frame)
    s.frame_start, s.frame_end = 1, 144
    s.frame_set(1)
    s.render.engine = "CYCLES"
    s.render.resolution_x, s.render.resolution_y = 432, 768
    s.render.resolution_percentage, s.render.fps = 100, 24
    s.cycles.samples, s.cycles.max_bounces = 8, 3
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(
        filepath=str(ROOT / "studio/assets/shore.blend"), compress=True
    )


if __name__ == "__main__":
    build()
