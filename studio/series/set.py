"""Shared set, palette and camera. Z up, the front of a set faces -Y."""

from math import pi

import bpy
from mathutils import Vector

from studio.geometry import box, pipe
from studio.materials import surface, weathered

END = 96
X = (0, pi / 2, 0)
Y = (pi / 2, 0, 0)


def key(obj, prop, value, frame):
    setattr(obj, prop, value)
    obj.keyframe_insert(prop, frame=frame)


def point(obj, target):
    delta = Vector(target) - obj.location
    obj.rotation_euler = delta.to_track_quat("-Z", "Y").to_euler()
    return delta.length


class Set:
    def __init__(self):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s = self.scene = bpy.context.scene
        s.render.engine = "CYCLES"
        s.render.resolution_x, s.render.resolution_y = 432, 768
        s.render.resolution_percentage = 100
        s.render.fps = 24
        s.frame_end = END
        s.cycles.samples = 8
        s.cycles.max_bounces = 4
        s.cycles.diffuse_bounces = 2
        s.world = bpy.data.worlds.new("Blue hour")
        s.world.color = (0.135, 0.19, 0.25)
        self.m = {}
        for name, rgb in {
            "ink": (0.012, 0.022, 0.03),
            "coal": (0.035, 0.052, 0.059),
            "teal": (0.018, 0.138, 0.152),
            "jade": (0.07, 0.29, 0.26),
            "blue": (0.03, 0.135, 0.255),
            "ochre": (0.78, 0.29, 0.047),
            "wine": (0.31, 0.052, 0.032),
            "red": (0.64, 0.082, 0.035),
            "ivory": (0.83, 0.774, 0.62),
            "paper": (0.81, 0.825, 0.755),
            "stone": (0.335, 0.39, 0.39),
            "fog": (0.45, 0.545, 0.56),
            "clay": (0.36, 0.178, 0.073),
            "sand": (0.65, 0.39, 0.167),
            "rubber": (0.007, 0.009, 0.012),
        }.items():
            self.m[name] = surface(name, rgb, 0.46)
        self.m["nickel"] = surface("Anodized silver", (0.5, 0.58, 0.61), 0.26, 0.83)
        self.m["brass"] = surface("Brass", (0.67, 0.362, 0.096), 0.24, 0.75)
        self.m["pane"] = surface("Smoked glass", (0.013, 0.039, 0.056), 0.135, 0.46)
        self.m["wood"] = weathered(
            "Oiled walnut",
            (0.045, 0.018, 0.009),
            (0.275, 0.126, 0.05),
            (0.65, 55, 6),
            0.42,
            0.006,
        )
        self.m["floor"] = weathered(
            "Fine concrete",
            (0.052, 0.073, 0.082),
            (0.18, 0.21, 0.205),
            (2, 2, 2),
            0.53,
            0.014,
        )
        self.m["linen"] = weathered(
            "Dark felt",
            (0.013, 0.025, 0.034),
            (0.052, 0.081, 0.082),
            (48, 48, 48),
            0.82,
            0.003,
        )
        self.glow("warm", (1, 0.64, 0.27), 3)
        self.glow("sky", (0.55, 0.79, 1), 1.9)
        self.solids = {}

    def glow(self, name, rgb, power):
        mat = surface(name, rgb)
        bs = mat.node_tree.nodes.get("Principled BSDF")
        bs.inputs["Emission Color"].default_value = (*rgb, 1)
        bs.inputs["Emission Strength"].default_value = power
        self.m[name] = mat
        return bs.inputs["Emission Strength"]

    def add(self, obj, parent):
        obj.parent = parent
        return obj

    def group(self, name, at=(0, 0, 0), parent=None):
        obj = bpy.data.objects.new(name, None)
        self.scene.collection.objects.link(obj)
        obj.location = at
        obj.empty_display_size = 0.08
        return self.add(obj, parent)

    def block(self, name, at, dims, mat, parent=None, b=0.012, rot=(0, 0, 0)):
        bevel = min(b, min(dims) * 0.43)
        k = (name, dims, mat, bevel)
        if k not in self.solids:
            obj = box(name, at, dims, self.m[mat], bevel)
            self.solids[k] = obj
        else:
            obj = self.solids[k].copy()
            obj.animation_data_clear()
            obj.scale = (1, 1, 1)
            obj.location = at
            self.scene.collection.objects.link(obj)
        obj.rotation_euler = rot
        return self.add(obj, parent)

    def cyl(self, name, at, r, h, mat, parent=None, rot=(0, 0, 0), b=0.005, n=48):
        k = (name, r, h, mat, b, n)
        if k not in self.solids:
            bpy.ops.mesh.primitive_cylinder_add(
                vertices=n, radius=r, depth=h, location=at
            )
            obj = bpy.context.object
            obj.name = name
            obj.data.materials.append(self.m[mat])
            for f in obj.data.polygons:
                f.use_smooth = len(f.vertices) == 4
            if b:
                mod = obj.modifiers.new("Edge", "BEVEL")
                mod.width, mod.segments = min(b, h * 0.33, r * 0.3), 3
                mod.harden_normals = True
            self.solids[k] = obj
        else:
            obj = self.solids[k].copy()
            obj.animation_data_clear()
            obj.scale = (1, 1, 1)
            self.scene.collection.objects.link(obj)
            obj.location = at
        obj.rotation_euler = rot
        return self.add(obj, parent)

    def line(self, name, pts, r, mat, parent=None):
        line = pipe(name, pts, r, self.m[mat])
        return self.add(line, parent)

    def light(self, at, power, size, rgb, target=(0, 0, 0)):
        bpy.ops.object.light_add(type="AREA", location=at)
        light = bpy.context.object
        light.data.energy, light.data.size, light.data.color = power, size, rgb
        point(light, target)
        return light

    def rig(self, span=1, warm=1):
        self.light(
            (-1.4 * span, -0.8 * span, 2.1 * span),
            95 * span**2 * warm,
            span,
            (1, 0.72, 0.44),
        )
        self.light(
            (0.9 * span, 1.3 * span, 1.7 * span),
            150 * span**2,
            1.25 * span,
            (0.55, 0.76, 1),
        )
        self.light(
            (0.3 * span, -1.7 * span, 1.55 * span),
            28 * span**2,
            1.5 * span,
            (0.73, 0.87, 1),
        )

    def camera(self, start, end, target, look_end=None, lens=50, stop=4):
        bpy.ops.object.camera_add()
        cam = self.scene.camera = bpy.context.object
        cam.data.lens = lens
        cam.data.dof.use_dof = True
        cam.data.dof.aperture_fstop = stop
        for f, loc, focus in [(1, start, target), (END, end, look_end or target)]:
            key(cam, "location", loc, f)
            cam.data.dof.focus_distance = point(cam, focus)
            cam.data.keyframe_insert("dof.focus_distance", frame=f)
            cam.keyframe_insert("rotation_euler", frame=f)

    def pack(self, name):
        """Keep a whole prop together for Append, Asset Browser and render.prop."""
        root = self.scene.objects[name]
        if root.parent or root.type != "EMPTY":
            raise ValueError(f"{name} must be a top-level group")
        collection = bpy.data.collections.new(name)
        self.scene.collection.children.link(collection)
        collection.instance_offset = root.location
        for item in [root, *root.children_recursive]:
            collection.objects.link(item)
            self.scene.collection.objects.unlink(item)
        collection.asset_mark()

    def ground(self, mat="floor"):
        self.block("Ground", (0, 0, -0.076), (500, 500, 0.15), mat, b=0)
