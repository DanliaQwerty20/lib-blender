"""JSON to Blender. Run with the isolated studio Python from the project root."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
import time

ROOT = Path(__file__).resolve().parent
CAT = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))
PROFILES = {"preview": (180, 2), "draft": (432, 8), "final": (1080, 32)}


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def asset_path(name):
    item = CAT[name]
    path = (ROOT / item["file"]).resolve()
    if not path.is_relative_to(ROOT.parent):
        raise ValueError("Asset outside project")
    if item["license"] not in {"project", "CC0-1.0"}:
        raise ValueError(f"Unreviewed license: {name}")
    if item["license"] != "project" and digest(path) != item["sha256"]:
        raise ValueError(f"Checksum mismatch: {path}")
    return path


def read(name):
    if not re.fullmatch(r"[a-z0-9_-]+", name):
        raise ValueError("Use a scene ID, for example flood")
    cfg = json.loads((ROOT / "scenes" / (name + ".json")).read_text(encoding="utf-8"))
    unknown = cfg.keys() - {"frames","preview","base","camera","objects","exposure","hide"}
    if unknown:
        raise ValueError(f"Unknown settings: {unknown}")
    a, b = cfg["frames"]
    if not 1 <= a <= b or not cfg["preview"] or any(not isinstance(i,int) or not a <= i <= b for i in cfg["preview"]):
        raise ValueError("Invalid preview or frame range")
    if "base" in cfg and asset_path(cfg["base"]).suffix != ".blend":
        raise ValueError("Expected a .blend base")
    if not cfg.get("base") and not cfg.get("camera"):
        raise ValueError("Need camera or base")
    for item in cfg.get("objects", []):
        if item.keys() - {"asset","at","height","yaw"} or item["height"] <= 0 or len(item["at"]) != 3:
            raise ValueError(f"Invalid object {item}")
        if asset_path(item["asset"]).suffix != ".glb" and not CAT[item["asset"]].get("collection"):
            raise ValueError("Expected GLB or local collection")
    return cfg


def point(obj, target):
    from mathutils import Vector
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z","Y").to_euler()


def prop(item):
    import bpy
    from mathutils import Vector
    before = set(bpy.data.objects)
    file = str(asset_path(item["asset"]))
    collection = CAT[item["asset"]].get("collection")
    if collection:
        with bpy.data.libraries.load(file, link=False) as (source, dest):
            if collection not in source.collections:
                raise ValueError(collection)
            dest.collections = [collection]
        bpy.context.scene.collection.children.link(dest.collections[0])
    else:
        result = bpy.ops.import_scene.gltf(filepath=file)
        if "FINISHED" not in result:
            raise RuntimeError(f"Cannot import {item['asset']}")
    imported = set(bpy.data.objects) - before
    group = bpy.data.objects.new(item["asset"], None)
    bpy.context.scene.collection.objects.link(group)
    for obj in imported:
        if not obj.parent:
            obj.parent = group
    group.rotation_euler.z = math.radians(item.get("yaw", 0))
    bpy.context.view_layer.update()
    corners = [obj.matrix_world @ Vector(v) for obj in imported if obj.type=="MESH" for v in obj.bound_box]
    lo, hi = [Vector([fn(c[i] for c in corners) for i in range(3)]) for fn in (min,max)]
    scale = item["height"] / (hi.z - lo.z)
    group.scale = (scale,) * 3
    anchor = (lo + hi) / 2
    anchor.z = lo.z
    group.location = Vector(item["at"]) - anchor * scale


def setup(cfg):
    import bpy
    if "base" in cfg:
        bpy.ops.wm.open_mainfile(filepath=str(asset_path(cfg["base"])), load_ui=False, use_scripts=False)
        scene = bpy.context.scene
        if not scene.frame_start <= cfg["frames"][0] <= cfg["frames"][1] <= scene.frame_end:
            raise ValueError("Outside base animation")
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        scene = bpy.context.scene
        scene.world = bpy.data.worlds.new("Soft studio")
        scene.world.color = (.14,.17,.22)
        bpy.ops.mesh.primitive_plane_add(size=100)
        floor = bpy.data.materials.new("Slate")
        floor.diffuse_color = (.055,.072,.089,1)
        bpy.context.object.data.materials.append(floor)
        for loc, power, color in [((-2,-2,3),145,(1,.86,.72)),((1,1,2),110,(.7,.83,1))]:
            bpy.ops.object.light_add(type="AREA", location=loc)
            lamp = bpy.context.object
            lamp.data.energy, lamp.data.size, lamp.data.color = power, 2, color
            point(lamp, (0,0,.4))
    scene.frame_start, scene.frame_end = cfg["frames"]
    for item in cfg.get("objects", []):
        prop(item)
    for name in cfg.get("hide", []):
        obj = scene.objects[name]
        for sub in [obj, *obj.children_recursive]:
            sub.hide_render = True
    if "camera" in cfg:
        cam = cfg["camera"]
        bpy.ops.object.camera_add()
        scene.camera = view = bpy.context.object
        view.data.lens = cam.get("lens", 48)
        for frame, position in zip(cfg["frames"], [cam["from"],cam.get("to",cam["from"])]):
            view.location = position
            point(view, cam["target"])
            for attr in ("location","rotation_euler"):
                view.keyframe_insert(data_path=attr,frame=frame)
    scene.view_settings.exposure += cfg.get("exposure", 0)
    return scene


def build(name, mode):
    start = time.monotonic()
    cfg = read(name)
    import bpy
    used = {i["asset"] for i in cfg.get("objects", [])}
    if "base" in cfg:
        used.add(cfg["base"])
    key = [cfg,mode,bpy.app.version_string,digest(Path(__file__)),[digest(asset_path(i)) for i in sorted(used)]]
    version = hashlib.sha256(json.dumps(key,sort_keys=True).encode()).hexdigest()[:12]
    out = ROOT/"out"/name/(mode+"-"+version)
    out.mkdir(parents=True,exist_ok=True)
    target = out/("sheet.jpg" if mode=="preview" else "video.mp4")
    if target.is_file() and target.stat().st_size:
        print("Cached",target)
        return target
    scene = setup(cfg)
    width,samples = PROFILES[mode]
    scene.render.engine = "CYCLES"
    scene.render.resolution_x,scene.render.resolution_y = width,width*16//9
    scene.render.resolution_percentage = 100
    scene.render.use_persistent_data = True
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.fps = 24
    scene.render.fps_base = 1
    scene.render.use_sequencer = False
    a,b = cfg["frames"]
    frames = cfg["preview"] if mode=="preview" else range(a,b+1)
    for i,frame in enumerate(frames):
        file = out/f"{i:05d}.png"
        if file.is_file() and file.stat().st_size:
            continue
        scene.frame_set(frame)
        tmp = out/"part.png"
        scene.render.filepath = str(tmp)
        bpy.ops.render.render(write_still=True)
        tmp.replace(file)
    args = ["ffmpeg","-v","error","-y","-framerate","24","-i",str(out/"%05d.png")]
    if mode=="preview":
        args += ["-vf",f"tile={len(frames)}x1:padding=4","-frames:v","1","-q:v","2"]
    else:
        args += ["-an","-c:v","libx264","-pix_fmt","yuv420p","-crf","17","-movflags","+faststart"]
    tmp = out/("part"+target.suffix)
    subprocess.run(args+[str(tmp)],check=True)
    tmp.replace(target)
    elapsed=round(time.monotonic()-start,2)
    (out/"build.json").write_text(json.dumps(dict(scene=cfg,mode=mode,seconds=elapsed,assets=sorted(used)),indent=2))
    print(elapsed,"seconds",target)
    return target


if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("scene")
    cli.add_argument("mode",nargs="?",choices=PROFILES,default="preview")
    options=cli.parse_args()
    build(options.scene,options.mode)
