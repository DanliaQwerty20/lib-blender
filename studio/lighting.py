"""Cool overcast sky with a break in the cloud on camera right."""

import bpy
from mathutils import Vector


def overcast(scene, *, strength=2.2, direction=(5, 4, 4)):
    world = scene.world = bpy.data.worlds.new("Cloud cover")
    world.use_nodes = True
    tree = world.node_tree
    sky = tree.nodes.get("Background")
    tex = tree.nodes.new("ShaderNodeTexCoord")
    separate = tree.nodes.new("ShaderNodeSeparateXYZ")
    ramp = tree.nodes.new("ShaderNodeValToRGB")
    tex.location, separate.location, ramp.location = (-950, 0), (-730, 0), (-530, 0)
    tree.links.new(tex.outputs["Normal"], separate.inputs[0])
    # World normals point back toward the camera.
    invert = tree.nodes.new("ShaderNodeMath")
    invert.location = (-700, -250)
    invert.operation = "MULTIPLY"
    invert.inputs[1].default_value = -1
    tree.links.new(separate.outputs[2], invert.inputs[0])
    tree.links.new(invert.outputs[0], ramp.inputs[0])
    low, high = ramp.color_ramp.elements
    low.color = (1.45, 1.48, 1.42, 1)
    high.position, high.color = 0.32, (0.25, 0.38, 0.52, 1)
    tree.links.new(ramp.outputs[0], sky.inputs[0])
    sky.inputs[1].default_value = 0.65
    bpy.ops.object.light_add(type="SUN", location=direction)
    sun = bpy.context.object
    sun.rotation_euler = (-Vector(direction)).to_track_quat("-Z", "Y").to_euler()
    sun.data.energy, sun.data.angle, sun.data.color = strength, 0.22, (1, 0.84, 0.64)
