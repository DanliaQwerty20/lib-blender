"""Metre-scale geometry in the active Blender collection."""

import bpy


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
    return obj
