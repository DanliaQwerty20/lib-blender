"""Generate the editable A6 scene in the studio catalogue."""

import sys
from pathlib import Path
from random import Random

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from studio.environment.pier import pier
from studio.environment.shore import shore
from studio.lighting import overcast


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    overcast(s)
    rng = Random(606)
    shore(rng)
    pier(rng, waterline=0.84)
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
