"""Publish the preview sheets from this build and a four-column visual index."""

import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent


def build(topics, results):
    previews = ROOT / "previews"
    previews.mkdir(exist_ok=True)
    with TemporaryDirectory() as temp:
        folder = Path(temp)
        for t in topics:
            sheet = results[t["scenes"][0]]
            index = 0 if t["slug"] in {"kitchen", "kakhovka", "ballots", "week"} else 1
            if len(t["label"]) > 15:
                raise ValueError(f"Shorten label for {t['slug']}")
            (folder / "name.txt").write_text(t["label"], encoding="utf-8")
            # Each renderer sheet has 180 px frames and 4 px gutters.
            vf = ",".join(
                [
                    f"crop=180:320:{184 * index}:0",
                    "pad=196:370:8:8:color=0x101c25",
                    f"drawtext=font='DejaVu Sans':text='{t['id']:02}':x=8:y=339:fontcolor=0xffbc69:fontsize=16",
                    "drawtext=font='DejaVu Sans':textfile=name.txt:expansion=none:x=38:y=339:fontcolor=0xf5f2e8:fontsize=16",
                ]
            )
            subprocess.run(
                [
                    "ffmpeg",
                    "-v",
                    "error",
                    "-i",
                    str(sheet),
                    "-vf",
                    vf,
                    "-frames:v",
                    "1",
                    f"{t['id']:03}.png",
                ],
                cwd=folder,
                check=True,
            )
        rows = (len(topics) + 3) // 4
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-start_number",
                "1",
                "-i",
                "%03d.png",
                "-vf",
                f"tile=4x{rows}:color=0x101c25",
                "-frames:v",
                "1",
                "-q:v",
                "2",
                "gallery.jpg",
            ],
            cwd=folder,
            check=True,
        )
        for name, sheet in results.items():
            shutil.copyfile(sheet, previews / (name + ".jpg"))
        shutil.copyfile(folder / "gallery.jpg", ROOT / "gallery.jpg")
    print(ROOT / "gallery.jpg")
