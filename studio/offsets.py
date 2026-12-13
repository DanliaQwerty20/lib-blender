"""Generate editorial sheets and a frame-accurate edit list from the episode plans."""

import argparse
import csv
import io
import json
import re
from pathlib import Path

import batch
import episode
import render

ROOT = Path(__file__).resolve().parents[1]
PAGES = ROOT / "content/series"
CSV = ROOT / "production/offsets.csv"


def water_script():
    rows = {}
    for line in (
        (ROOT / "content/storyboards-01.md").read_text(encoding="utf-8").splitlines()
    ):
        if re.match(r"^\| A\d+ ·", line):
            lead, voice, visual, action, caption = map(
                str.strip, line.strip("|").split("|")
            )
            rows[lead.split()[0]] = (voice, visual + " " + action, caption)
    return rows


def board(t, plan, writer):
    slug = t["slug"]
    title = f"{t['id']:02} · {t['title']}"
    lines = [
        f"# {title}",
        "",
        f"[Все темы](README.md) · [Монтажный план](../../production/{slug}/episode.json) · {plan['seconds']} с · 24 кадра/с · банк №{t['bank']:02}",
        "",
        t["visible"] + ". " + t["next"],
        "",
        "## Раскадровка для пробной записи",
        "",
        "| План и секунды | Диктор | Действие и звук | Титр |",
        "|---|---|---|---|",
    ]
    build = [
        "",
        "## Сборка",
        "",
        "| План | Кадры монтажа | Превью и кадры Blender | Следующий шаг |",
        "|---|---|---|---|",
    ]
    water = water_script() if slug == "kakhovka" else {}
    used = []
    for shot in plan["shots"]:
        key = shot["id"]
        a, b = shot["range"]
        start, stop = a * plan["fps"], b * plan["fps"]
        if water:
            voice, visual, caption = water[key]
        else:
            voice, visual, caption = shot["voice"], shot["picture"], shot["caption"]
        lines.append(f"| {key} · {a}–{b} | {voice} | {visual} | {caption} |")
        scene = shot.get("scene", "")
        low, high = shot.get("frames", ["", ""])
        if scene:
            if scene not in used:
                used.append(scene)
            preview = (
                f"[{scene}](../../studio/series/previews/{scene}.jpg) · {low}–{high}"
            )
        else:
            preview = (
                "В плане"
                if shot["state"] == "planned"
                else f"[Скрипт](../../production/{slug}/{shot['source']})"
            )
        build.append(f"| {key} | {start}–{stop - 1} | {preview} | {shot['next']} |")
        writer.writerow(
            [
                t["id"],
                slug,
                key,
                a,
                b,
                start,
                stop,
                scene,
                low,
                high,
                shot["state"],
                voice,
                caption,
                shot["next"],
            ]
        )
    if set(used) != set(t["scenes"]):
        raise ValueError(f"{slug} scene list differs from the plan")
    lines += build + [
        "",
        "Кадры монтажа считаются с нуля. Таблица включает последний кадр. Правая граница секунд и поле out_frame в CSV указывают на начало следующего плана.",
        "",
        f"Запуск доступных сцен для этого выпуска — `python studio/batch.py {t['id']} --mode draft`. Плановые кадры, титры и звук требуют отдельной сборки.",
        "",
        "### Библиотека",
        "",
    ]
    assets = list(
        dict.fromkeys([render.read(scene)["base"] for scene in used] + t["assets"])
    )
    for key in assets:
        item = render.CAT[key]
        link = render.asset_path(key).relative_to(ROOT).as_posix()
        lines.append(f"- [`{key}`](../../{link}) · {item['label']}")
    lines += ["", "### Источники", ""]
    for ref in t["references"]:
        lines.append(f"- [{ref['title']}]({ref['url']})")
    lines += ["", "## Опорные кадры", ""]
    for scene in used:
        lines += [
            f"**{scene}**",
            "",
            f"![{scene}](../../studio/series/previews/{scene}.jpg)",
            "",
        ]
    if len(used) == len(plan["shots"]):
        lines.append(
            f"Собрать все макеты в один немой MP4 — `python studio/roughcut.py {t['id']}`."
        )
    return "\n".join(lines).rstrip() + "\n"


def export():
    stream = io.StringIO()
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(
        [
            "topic",
            "slug",
            "shot",
            "in_s",
            "out_s",
            "in_frame",
            "out_frame",
            "scene",
            "blender_first",
            "blender_last",
            "state",
            "voice",
            "caption",
            "next",
        ]
    )
    pages = {}
    index = [
        "# План серии",
        "",
        "[Галерея](../../studio/series/gallery.jpg) · [Монтажная таблица CSV](../../production/offsets.csv) · [Как рендерить](../../studio/series/README.md) · [Резерв сюжетов](../reserve.md)",
        "",
        "Номер в первой колонке задаёт порядок серии. Номер из [банка](../40-reels.md) указан отдельно. Названия взяты из редакционного плана. Вопросы, реплики и хронометраж рассчитаны на пробную начитку. Визуализации следует помечать как иллюстрации. Перед выпуском перепроверьте цифры и переводы.",
        "",
        "| № | Сюжет и текст | Банк | Длина | Планы со сценой / всего |",
        "|---|---|---|---|---|",
    ]
    for n, t in batch.TOPICS.items():
        path = ROOT / "production" / t["slug"] / "episode.json"
        plan = json.loads(path.read_text(encoding="utf-8"))
        name = f"{n:02}-{t['slug']}.md"
        pages[PAGES / name] = board(t, plan, writer)
        count = sum("scene" in shot for shot in plan["shots"])
        index.append(
            f"| {n:02} | [{t['title']}]({name}) | {t['bank']:02} | {plan['seconds']} с | {count} / {len(plan['shots'])} |"
        )
    pages[PAGES / "README.md"] = "\n".join(index) + "\n"
    pages[CSV] = stream.getvalue()
    return pages


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    pages = export()
    for path, text in pages.items():
        if args.check:
            if not path.exists() or path.read_text(encoding="utf-8") != text:
                raise SystemExit(f"Run python studio/offsets.py to update {path}")
        else:
            path.parent.mkdir(exist_ok=True, parents=True)
            path.write_text(text, encoding="utf-8", newline="\n")
    for t in batch.TOPICS.values():
        episode.load(ROOT / "production" / t["slug"] / "episode.json")
    print(f"{len(batch.TOPICS)} plans, {pages[CSV].count(chr(10)) - 1} shots")


if __name__ == "__main__":
    main()
