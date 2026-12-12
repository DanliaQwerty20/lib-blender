"""Validate the edit and resolve shot IDs without importing Blender."""

import argparse
import json
from pathlib import Path

import render


def load(path):
    episode = json.loads(path.read_text(encoding="utf-8"))
    if episode["fps"] != 24:
        raise ValueError("The studio renderer runs at 24 fps")
    if not (render.ROOT.parent / episode["storyboard"]).is_file():
        raise ValueError("Missing storyboard")
    end = 0
    shots = {}
    for shot in episode["shots"]:
        key = shot["id"]
        start, stop = shot["range"]
        if key in shots or start != end or stop <= start:
            raise ValueError(f"{key}: overlapping, missing or repeated shot")
        if not (path.parent / shot["source"]).is_file():
            raise ValueError(f"{key}: missing source")
        if "scene" in shot:
            cfg = render.read(shot["scene"])
            lo, hi = cfg["frames"]
            a, b = shot["frames"]
            if not lo <= a <= b <= hi or b - a + 1 != (stop - start) * episode["fps"]:
                raise ValueError(f"{key}: scene duration mismatch")
            if "base" in cfg and not render.asset_path(cfg["base"]).is_file():
                raise ValueError(f"{key}: missing base")
        shots[key] = shot
        end = stop
    if end != episode["seconds"]:
        raise ValueError("Incomplete timeline")
    return shots


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("file", type=Path)
    cli.add_argument("--shot")
    cli.add_argument("--mode", choices=render.PROFILES, default="preview")
    args = cli.parse_args()
    shots = load(args.file)
    if args.shot:
        shot = shots.get(args.shot)
        if not shot or "scene" not in shot:
            cli.error("Choose a shot with a registered scene")
        render.build(shot["scene"], args.mode)
    else:
        for shot in shots.values():
            start, stop = shot["range"]
            print(f"{shot['id']} {start:02}–{stop:02} {shot['name']} [{shot['state']}]")
            print("  ", shot["next"])
