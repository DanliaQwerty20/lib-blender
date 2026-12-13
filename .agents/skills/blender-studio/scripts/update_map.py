"""Generate this skill's reference from the Git index. Run after staging changes."""

import argparse
import json
import subprocess
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
ROOT = SKILL.parents[2]
TARGET = SKILL / "references" / "map.md"
RELATIVE = TARGET.relative_to(ROOT).as_posix()


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT).decode("utf-8")


def tree(node, prefix=""):
    entries = sorted(node, key=lambda x: (not bool(node[x]), x))
    for index, name in enumerate(entries):
        last = index == len(entries) - 1
        child = node[name]
        yield prefix + ("└── " if last else "├── ") + name + ("/" if child else "")
        yield from tree(child, prefix + ("    " if last else "│   "))


def render():
    paths = set(git("ls-files", "--cached", "-z").split("\0")) - {""}
    paths.add(RELATIVE)
    root = {}
    for path in paths:
        node = root
        for part in path.split("/"):
            node = node.setdefault(part, {})
    text = [
        "# Карта проекта",
        "",
        "Сгенерировано из индекса Git. Описание процессов хранится в [SKILL.md](../SKILL.md).",
        "",
        "~~~text",
        *tree(root),
        "~~~",
    ]
    text.extend(details(paths))
    return "\n".join(text) + "\n"


def details(paths):
    yield from ["", "## Каталог Blender", "", "| ID | Модель | Файл |", "|---|---|---|"]
    catalog = json.loads(git("show", ":studio/catalog.json"))
    for name, item in sorted(catalog.items()):
        asset = (ROOT / "studio" / item["file"]).resolve().relative_to(ROOT).as_posix()
        if asset not in paths:
            raise ValueError(f"{name}: missing {asset}")
        yield f"| {name} | {item['label']} | `{asset}` |"
    yield from [
        "",
        "## Серия в порядке рендера",
        "",
        "| № | Банк | Выпуск | Сцены |",
        "|---|---|---|---|",
    ]
    topics = json.loads(git("show", ":studio/series/topics.json"))
    for topic in topics:
        number = topic["id"]
        page = f"content/series/{number:02}-{topic['slug']}.md"
        if page not in paths or f"production/{topic['slug']}/episode.json" not in paths:
            raise ValueError(f"Missing episode plan or {page}")
        scenes = ", ".join(topic["scenes"])
        yield f"| {number:02} | {topic['bank']:02} | [{topic['title']}](../../../../{page}) | {scenes} |"
    for path in sorted(paths):
        if not path.startswith("production/") or not path.endswith("/episode.json"):
            continue
        episode = json.loads(git("show", ":" + path))
        yield from [
            "",
            f"## {path}",
            "",
            "| План | Секунды | Сюжет | Сцена | Исходник | Статус |",
            "|---|---|---|---|---|---|",
        ]
        for shot in episode["shots"]:
            start, end = shot["range"]
            yield f"| {shot['id']} | {start}–{end} | {shot['name']} | {shot.get('scene', '—')} | `{shot['source']}` | {shot['state']} |"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    flags = parser.add_mutually_exclusive_group()
    flags.add_argument("--check", action="store_true", help="Compare with staged map")
    flags.add_argument(
        "--stage", action="store_true", help="Stage only the generated map"
    )
    options = parser.parse_args()
    result = render()
    if options.check:
        if not git("ls-files", "--", RELATIVE) or git("show", ":" + RELATIVE) != result:
            raise SystemExit(
                f"Update {RELATIVE} with python {Path(__file__).relative_to(ROOT)} --stage"
            )
        return
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    TARGET.write_text(result, encoding="utf-8", newline="\n")
    if options.stage:
        git("add", "--", RELATIVE)


if __name__ == "__main__":
    main()
