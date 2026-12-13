"""Render a fully registered timeline and join its silent shots without re-encoding."""

import argparse
import json
import shutil
import subprocess
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory

import batch
import episode
import render


def timeline(number):
    slug = batch.TOPICS[number]["slug"]
    shots = episode.load(render.ROOT.parent / "production" / slug / "episode.json")
    missing = [key for key, shot in shots.items() if not shot.get("scene")]
    if missing:
        raise ValueError(f"{slug} still needs scenes for {', '.join(missing)}")
    spans = []
    for shot in shots.values():
        scene = shot["scene"]
        a, _ = render.read(scene)["frames"]
        start, end = shot["frames"]
        if start == a:
            spans.append([scene, start, end])
        elif spans and spans[-1][0] == scene and spans[-1][2] + 1 == start:
            spans[-1][2] = end
        else:
            raise ValueError(f"Cannot copy a partial clip for {scene}")
    for scene, first, last in spans:
        if [first, last] != render.read(scene)["frames"]:
            raise ValueError(f"Cannot copy a partial clip for {scene}")
    return slug, spans


def check(path, count, width):
    result = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-show_entries",
            "stream=codec_name,width,height,nb_frames,avg_frame_rate",
            "-of",
            "json",
            str(path),
        ]
    )
    info = json.loads(result)["streams"][0]
    if (
        info["codec_name"] != "h264"
        or int(info["nb_frames"]) != count
        or Fraction(info["avg_frame_rate"]) != 24
        or (info["width"], info["height"]) != (width, width * 16 // 9)
    ):
        raise ValueError(f"Unexpected stream {path}: {info}")


def join(clips, target, width):
    target.parent.mkdir(exist_ok=True, parents=True)
    total = 0
    with TemporaryDirectory(dir=target.parent) as temp:
        folder = Path(temp)
        rows = []
        for i, (path, count) in enumerate(clips):
            check(path, count, width)
            name = f"{i:04}.mp4"
            shutil.copyfile(path, folder / name)
            rows.extend([f"file {name}", f"duration {count / 24:.9f}"])
            total += count
        (folder / "clips.txt").write_text("\n".join(rows) + "\n", encoding="ascii")
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-nostdin",
                "-f",
                "concat",
                "-i",
                "clips.txt",
                "-an",
                "-c:v",
                "copy",
                "-movflags",
                "+faststart",
                "edit.mp4",
            ],
            check=True,
            cwd=folder,
        )
        check(folder / "edit.mp4", total, width)
        (folder / "edit.mp4").replace(target)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("number", type=int, choices=batch.TOPICS)
    parser.add_argument("--mode", choices=("draft", "final"), default="draft")
    parser.add_argument(
        "--check", action="store_true", help="Print the edit list without rendering"
    )
    args = parser.parse_args()
    try:
        slug, spans = timeline(args.number)
    except ValueError as exc:
        parser.error(str(exc))
    for name, start, end in spans:
        print(f"{name} · {start}–{end}")
    if args.check:
        return
    clips = [
        (render.build(name, args.mode), end - start + 1) for name, start, end in spans
    ]
    target = render.ROOT / "out" / "edits" / slug / (args.mode + ".mp4")
    join(clips, target, render.PROFILES[args.mode][0])
    print(target)


if __name__ == "__main__":
    main()
