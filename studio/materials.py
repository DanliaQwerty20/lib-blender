"""Outdoor Cycles materials. Texture coordinates in metres, Z up."""

import bpy


def surface(name, color, roughness=0.6, metal=0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Roughness"].default_value = roughness
    shader.inputs["Metallic"].default_value = metal
    return mat


def weathered(name, dark, light, scale, roughness, relief, *, tide=None, metal=0):
    """Anisotropic grain, optional dark wet band below a world-space waterline."""
    mat = surface(name, dark, roughness, metal)
    nodes, link = mat.node_tree.nodes, mat.node_tree.links.new
    shader = nodes.get("Principled BSDF")

    def node(kind, x, y):
        n = nodes.new("ShaderNode" + kind)
        n.location = (x, y)
        return n

    pos = node("NewGeometry", -1250, 0).outputs["Position"]
    stretch = node("VectorMath", -1050, 0)
    stretch.operation = "MULTIPLY"
    link(pos, stretch.inputs[0])
    stretch.inputs[1].default_value = scale
    noise = node("TexNoise", -850, 0)
    link(stretch.outputs[0], noise.inputs[0])
    noise.inputs["Scale"].default_value = 1
    noise.inputs["Detail"].default_value = 5
    noise.inputs["Roughness"].default_value = 0.63
    ramp = node("ValToRGB", -630, 170)
    link(noise.outputs[0], ramp.inputs[0])
    for stop, p, color in zip(ramp.color_ramp.elements, (0.32, 0.68), (dark, light)):
        stop.position, stop.color = p, (*color, 1)
    color = ramp.outputs[0]
    if tide is not None:
        z = node("SeparateXYZ", -900, 450)
        link(pos, z.inputs[0])
        wet = node("Math", -640, 450)
        wet.operation = "LESS_THAN"
        link(z.outputs[2], wet.inputs[0])
        wet.inputs[1].default_value = tide
        mix = node("MixRGB", -330, 300)
        mix.blend_type = "MULTIPLY"
        link(wet.outputs[0], mix.inputs[0])
        link(color, mix.inputs[1])
        mix.inputs[2].default_value = (0.22, 0.31, 0.29, 1)
        color = mix.outputs[0]
    link(color, shader.inputs["Base Color"])
    bump = node("Bump", -320, -150)
    bump.inputs["Distance"].default_value = relief
    bump.inputs["Strength"].default_value = 0.55
    link(noise.outputs[0], bump.inputs["Height"])
    link(bump.outputs[0], shader.inputs["Normal"])
    return mat
