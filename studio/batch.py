"""List, validate or render the shots for selected topics. Run from repository root."""

import argparse
import json
import sys
from importlib import import_module
from pathlib import Path

import render

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))


def load_plan():
    rows = json.loads((ROOT / "series/topics.json").read_text(encoding="utf-8"))
    if [t["id"] for t in rows] != list(range(1, len(rows) + 1)):
        raise ValueError("Check topic order and duplicate numbers")
    if len({t["slug"] for t in rows}) != len(rows):
        raise ValueError("Repeated topic slug")
    return {t["id"]: t for t in rows}


TOPICS = load_plan()


def generate(topic):
    slug = topic["slug"]
    if slug == "kakhovka":
        print("Keeping existing episode assets")
        return
    import bpy

    from studio.series.set import Set

    base = render.CAT["topic_" + slug]
    module = Path(base["source"]).stem
    builder = getattr(import_module(f"studio.series.{module}"), slug)
    s = Set()
    builder(s)
    # Later camera-only shots use the settled props after frame 96.
    s.scene.frame_end = max(render.read(key)["frames"][1] for key in topic["scenes"])
    s.scene.frame_set(1)
    for asset in render.CAT.values():
        if asset["file"] == base["file"] and "collection" in asset:
            s.pack(asset["collection"])
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                area.spaces.active.region_3d.view_perspective = "CAMERA"
    bpy.context.preferences.filepaths.save_version = 0
    target = render.asset_path("topic_" + slug)
    target.parent.mkdir(exist_ok=True, parents=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(target), compress=True)


def validate(topic):
    if not topic["scenes"]:
        raise ValueError(f"No scenes for {topic['slug']}")
    for scene in topic["scenes"]:
        cfg = render.read(scene)
        for key in ([cfg["base"]] if "base" in cfg else []) + [
            o["asset"] for o in cfg.get("objects", [])
        ]:
            if not render.asset_path(key).is_file():
                raise FileNotFoundError(key)
            asset = render.CAT[key]
            if asset["license"] == "project" and not (ROOT / asset["source"]).is_file():
                raise FileNotFoundError(asset["source"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("numbers", nargs="*", type=int, metavar="N")
    parser.add_argument("--all", action="store_true")
    parser.add_argument(
        "--generate",
        action="store_true",
        help="Overwrite selected generated .blend files",
    )
    parser.add_argument("--mode", choices=render.PROFILES, default="preview")
    parser.add_argument(
        "--check", action="store_true", help="Check files without Blender or rendering"
    )
    parser.add_argument(
        "--gallery",
        action="store_true",
        help="Refresh the tracked previews for all topics",
    )
    args = parser.parse_args()
    if args.check and (args.generate or args.gallery or args.mode != "preview"):
        parser.error("--check only validates existing files")
    if args.gallery and (args.mode != "preview" or not args.all):
        parser.error("Use --all --gallery with preview mode")
    if (args.all and args.numbers) or any(i not in TOPICS for i in args.numbers):
        parser.error(f"Choose --all or explicit numbers from 1 to {len(TOPICS)}")
    ids = list(TOPICS) if args.all else list(dict.fromkeys(args.numbers))
    if not ids and (args.generate or args.check or args.mode != "preview"):
        parser.error("Choose --all or explicit numbers")
    results = {}
    for i in ids or TOPICS:
        t = TOPICS[i]
        print(f"{i:02} · {t['title']} · {', '.join(t['scenes'])}", flush=True)
        if not ids:
            continue
        if args.generate:
            generate(t)
        validate(t)
        if not args.check:
            for scene in t["scenes"]:
                results[scene] = render.build(scene, args.mode)
    if args.gallery:
        from studio.series.gallery import build

        build(list(TOPICS.values()), results)


if __name__ == "__main__":
    main()
