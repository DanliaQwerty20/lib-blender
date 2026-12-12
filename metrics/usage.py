"""Aggregate only Codex usage counters. Does not export messages or media."""
from collections import Counter
from pathlib import Path
import argparse
import csv
import hashlib
import json
import os

TASKS = [
    "Поиск проекта и перенос админки",
    "Исследование и 40 сюжетов",
    "Поиск стилей и тест с рублём",
    "Обсуждение визуальных форматов",
    "Разбор fern и создание скилла",
    "Раскадровка трёх выпусков",
    "Выбор инструментов и первая 3D-сцена",
    "Анимация первых 6 секунд и звук",
    "План экономии",
    "Каталог, JSON-рендер и тесты",
    "Монтаж 42 секунд и анализ расхода",
]
COLS = ["Этап","Вызовы со статистикой","Ввод","Кеш ввода","Ввод без кеша","Вывод","Без кеша + вывод","Всего","Доля без кеша + вывод, %"]


def aggregate(log):
    total = Counter()
    active = False
    for line in log:
        if '"event_msg"' not in line[:120]:
            continue
        p = json.loads(line)["payload"]
        kind = p["type"]
        if kind == "task_started":
            active, start, calls = True, total.copy(), 0
        if kind == "token_count" and p.get("info"):
            updated = Counter(p["info"]["total_token_usage"])
            if active and updated != total:
                calls += 1
            total = updated
        if kind == "task_complete" and active:
            active = False
            d = total.copy()
            d.subtract(start)
            a,c,b,t = [d[k] for k in ("input_tokens","cached_input_tokens","output_tokens","total_tokens")]
            if not 0 <= c <= a or a+b != t or not calls:
                raise ValueError("Incomplete or reset token counters")
            yield [calls,a,c,a-c,b,t-c,t]


    if active and calls:
        d = total - start
        a,c,b,t = [d[k] for k in ("input_tokens","cached_input_tokens","output_tokens","total_tokens")]
        yield [calls,a,c,a-c,b,t-c,t]


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("--thread",default=os.getenv("CODEX_THREAD_ID"))
    opts = cli.parse_args()
    if hashlib.sha256((opts.thread or "").encode()).hexdigest() != "c8736e0889ac80040b59b67dd42bb8c0152898593baaef21a16b72bfd943157d":
        raise SystemExit("The stage labels belong to the original Reels Studio thread")
    paths = list((Path.home()/".codex/sessions").rglob("*"+opts.thread+".jsonl"))
    if len(paths)!=1:
        raise SystemExit("Expected a single session log")
    with paths[0].open(encoding="utf-8") as log:
        rows=list(aggregate(log))
    totals=list(map(sum,zip(*rows)))
    if not totals: raise SystemExit("No complete tasks")
    with paths[0].open(encoding="utf-8") as log:
        active=False
        for line in log:
            if '"event_msg"' in line[:120]:
                kind=json.loads(line)["payload"]["type"]
                if kind in ("task_started","task_complete"):active=kind=="task_started"
    table=[]
    for i,row in enumerate(rows):
        title=TASKS[i] if i<len(TASKS) else f"Задача {i+1}"
        if active and i==len(rows)-1: title+=" (промежуточно)"
        table.append([title,*row,round(row[5]*100/totals[5],2)])
    table.sort(key=lambda row:row[6],reverse=True)
    table.append(["Итого",*totals,100])
    root=Path(__file__).parent
    with (root/"tokens.csv").open("w",encoding="utf-8-sig",newline="") as f:
        csv.writer(f,delimiter=";").writerows([COLS,*table])
    report=["# Расход токенов Reels Studio","",f"Этапов в срезе — {len(rows)}. Текущий этап учитывает только записанные к моменту среза вызовы. Для обновления запустить python metrics/usage.py в этом чате.","",
        "| "+" | ".join(COLS)+" |","|---|"+"---:|"*(len(COLS)-1)]
    for row in table:
        report.append("| "+" | ".join(str(s) if isinstance(s,str) else f"{s:,}".replace(","," ") for s in row)+" |")
    report.extend(["","Источник — локальные события token_count между task_started и task_complete. Названия присвоены по порядку запросов. Вывод уже включает учитываемые токены рассуждения. Кешированные токены входят в общий ввод.",
        "","Доля рассчитана по сумме нового ввода и вывода. Это ориентир для оптимизации, а не стоимость, счёт или расход лимита подписки. Общий объём включает повторную подачу контекста. Счётчики не измеряют расходы сторонних генераторов, электричество или время рендера.",
        "","Для оценки экономии нужен одинаковый контрольный монтаж с одинаковыми требованиями к качеству и проверке. Сравнивать создание сцены и загрузку из кеша как одну операцию нельзя."])
    if len(rows)>=10:
        for idx,label in [(5,"новый ввод плюс вывод"),(6,"общий объём"),(4,"вывод")]:
            report.append(f"\nИзменение от этапа 8 к этапу 10, {label} — {(rows[9][idx]/rows[7][idx]-1)*100:+.2f}%. Задачи различались.")
    (root/"tokens.md").write_text("\n".join(report)+"\n",encoding="utf-8")
    print(len(rows),totals)


if __name__=="__main__":
    main()
