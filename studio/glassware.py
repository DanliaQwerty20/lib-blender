"""Transparent solids, open containers and baked shape animation."""

from math import cos, sin, tau

from .geometry import mesh
from .materials import surface


def clear(name, ior, tint=(1, 1, 1), rough=0.018):
    mat = surface(name, tint, rough)
    bs = mat.node_tree.nodes.get("Principled BSDF")
    bs.inputs["IOR"].default_value = ior
    bs.inputs["Transmission Weight"].default_value = 1
    return mat


def ring(r, z, n):
    return [(r * cos(tau * i / n), r * sin(tau * i / n), z) for i in range(n)]


def rings(name, verts, n, mat, *, loop=False, shadow=False):
    """Connect successive meridians. Loop for a hollow tube, cap for a solid."""
    k = len(verts) // n
    faces = [
        (
            j * n + i,
            j * n + (i + 1) % n,
            ((j + 1) % k) * n + (i + 1) % n,
            ((j + 1) % k) * n + i,
        )
        for j in range(k if loop else k - 1)
        for i in range(n)
    ]
    if not loop:
        faces.extend([tuple(reversed(range(n))), tuple(range((k - 1) * n, k * n))])
    obj = mesh(name, verts, faces, mat)
    for face in obj.data.polygons:
        face.use_smooth = loop or face.index < len(faces) - 2
    obj.visible_shadow = shadow
    return obj


def lathe(name, profile, mat, n=96, **kwargs):
    return rings(name, [p for z, r in profile for p in ring(r, z, n)], n, mat, **kwargs)


def bake(obj, frame, points):
    """Absolute keys make the blend self-contained and safe to open without drivers."""
    if not obj.data.shape_keys:
        obj.shape_key_add(name="Basis")
        obj.data.shape_keys.use_relative = False
    key = obj.shape_key_add(name=f"F{frame:03}", from_mix=False)
    key.interpolation = "KEY_LINEAR"
    key.data.foreach_set("co", [v for p in points for v in p])
    keys = obj.data.shape_keys
    keys.eval_time = key.frame
    keys.keyframe_insert("eval_time", frame=frame)
