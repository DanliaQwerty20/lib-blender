"""Insert the clean six-second shore render into the existing silent edit."""

import argparse
import json
import subprocess
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE / "kakhovka-42s.mp4"
OUTPUT = HERE / "kakhovka-42s-v2.mp4"


def check(path, frames, size=None):
    info = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-show_entries",
            "stream=width,height,nb_frames,r_frame_rate,avg_frame_rate",
            "-of",
            "json",
            str(path),
        ]
    )
    stream = json.loads(info)["streams"][0]
    if (
        int(stream["nb_frames"]) != frames
        or Fraction(stream["avg_frame_rate"]) != 24
        or Fraction(stream["r_frame_rate"]) != 24
    ):
        raise ValueError(f"{path} must have {frames} frames at 24 fps")
    w, h = stream["width"], stream["height"]
    if w * 16 != h * 9 or (size and (w, h) != size):
        raise ValueError(f"Unexpected size {w}×{h} for {path}")


def title(text, y, size, light=False):
    windows = Path("C:/Windows/Fonts/arialbd.ttf")
    if windows.exists():
        font = r"fontfile='C\:/Windows/Fonts/arialbd.ttf'"
    else:
        path = subprocess.check_output(
            ["fc-match", "-f", "%{file}", "Liberation Sans:style=Bold:lang=ru"],
            text=True,
        ).strip()
        if not path:
            raise RuntimeError("Install Liberation Sans with Cyrillic support")
        font = f"fontfile='{path}'"
    ink, bg = ("0x152d30", "0xf7efdf") if light else ("white", "0x0e2024@0.78")
    return (
        f"drawtext={font}:text='{text}':fontsize={size}:x=72:y={y}:"
        f"fontcolor={ink}:box=1:boxcolor={bg}:boxborderw=16"
    )


def revise(shore):
    check(ORIGINAL, 1008, (1080, 1920))
    check(shore, 144)
    graph = (
        "[0:v]split[head][tail];"
        "[head]trim=end_frame=552,setpts=PTS-STARTPTS[a];"
        "[1:v]scale=1080:1920:flags=lanczos,setsar=1,format=yuv420p,"
        "vignette=PI/7,"
        + title("ИЛЛЮСТРАЦИЯ", 146, 30)
        + ","
        + title("Каховское водохранилище", 222, 38, True)
        + ",setpts=PTS-STARTPTS[b];"
        "[tail]trim=start_frame=696,setpts=PTS-STARTPTS[c];"
        "[a][b][c]concat=n=3:v=1:a=0[edit]"
    )
    tmp = OUTPUT.with_suffix(".part.mp4")
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-i",
            str(ORIGINAL),
            "-i",
            str(shore),
            "-filter_complex",
            graph,
            "-map",
            "[edit]",
            "-an",
            "-r",
            "24",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "15",
            "-movflags",
            "+faststart",
            str(tmp),
        ],
        check=True,
    )
    check(tmp, 1008, (1080, 1920))
    tmp.replace(OUTPUT)
    print(OUTPUT)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "shore", type=Path, help="studio/render.py shore draft output MP4"
    )
    revise(parser.parse_args().shore)
