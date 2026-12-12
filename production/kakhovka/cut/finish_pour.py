"""Replace only A8. The first 864 pictures of v2 stay in their original H.264 stream."""

import argparse
import json
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from revise import HERE, check, title

SOURCE = HERE / "kakhovka-42s-v2.mp4"
OUTPUT = HERE / "kakhovka-42s-v3.mp4"


def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", *args], check=True)


def finish(clip):
    plan = json.loads((HERE.parent / "episode.json").read_text(encoding="utf-8"))
    last = plan["shots"][-1]
    if last["id"] != "A8" or last["range"] != [36, 42] or plan["fps"] != 24:
        raise ValueError("Recheck cut point, duration and fade after timeline changes")
    check(SOURCE, 1008, (1080, 1920))
    check(clip, 144)
    filters = ",".join(
        [
            "scale=1080:1920:flags=lanczos:out_color_matrix=bt709",
            "setsar=1",
            "format=yuv420p",
            "vignette=PI/7",
            title("ИЛЛЮСТРАЦИЯ", 146, 30),
            "fade=out:st=5.55:d=0.45",
        ]
    )
    with TemporaryDirectory(dir=HERE) as tmp:
        folder = Path(tmp)
        head, tail = folder / "intro.mp4", folder / "end.mp4"
        ffmpeg("-i", SOURCE, "-an", "-frames:v", "864", "-c:v", "copy", head)
        check(head, 864, (1080, 1920))
        ffmpeg(
            "-i",
            clip,
            "-an",
            "-vf",
            filters,
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "15",
            "-colorspace",
            "bt709",
            "-r",
            "24",
            "-video_track_timescale",
            "12288",
            tail,
        )
        check(tail, 144, (1080, 1920))
        manifest = folder / "cut.txt"
        manifest.write_text(
            "file intro.mp4\nduration 36\nfile end.mp4\n", encoding="ascii"
        )
        tmp_video = folder / "edit.mp4"
        ffmpeg(
            "-f",
            "concat",
            "-i",
            manifest,
            "-an",
            "-c:v",
            "copy",
            "-movflags",
            "+faststart",
            tmp_video,
        )
        check(tmp_video, 1008, (1080, 1920))
        tmp_video.replace(OUTPUT)
    print(OUTPUT)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "clip", type=Path, help="clean MP4 from studio/render.py pour draft"
    )
    finish(cli.parse_args().clip)
