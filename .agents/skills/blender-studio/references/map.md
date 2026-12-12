# Карта проекта

Сгенерировано из индекса Git. Описание процессов хранится в [SKILL.md](../SKILL.md).

~~~text
├── .agents/
│   └── skills/
│       ├── blender-studio/
│       │   ├── agents/
│       │   │   └── openai.yaml
│       │   ├── references/
│       │   │   └── map.md
│       │   ├── scripts/
│       │   │   └── update_map.py
│       │   └── SKILL.md
│       └── reels-documentary/
│           ├── agents/
│           │   └── openai.yaml
│           ├── references/
│           │   └── shots.md
│           └── SKILL.md
├── .githooks/
│   └── pre-commit
├── content/
│   ├── styles/
│   │   ├── format.md
│   │   ├── metro.png
│   │   ├── ruble.html
│   │   └── ruble.mp4
│   ├── 40-reels.md
│   └── storyboards-01.md
├── metrics/
│   ├── tokens.csv
│   ├── tokens.md
│   └── usage.py
├── production/
│   └── kakhovka/
│       ├── cut/
│       │   ├── .gitignore
│       │   ├── README.md
│       │   ├── assemble.py
│       │   ├── finish_pour.py
│       │   ├── kakhovka-42s-v2.mp4
│       │   ├── kakhovka-42s.mp4
│       │   ├── pour.py
│       │   ├── revise.py
│       │   ├── river.mp4
│       │   ├── river.py
│       │   ├── shore.py
│       │   └── shots.py
│       ├── v2/
│       │   ├── .gitignore
│       │   ├── README.md
│       │   ├── ambience.wav
│       │   ├── clean.mp4
│       │   ├── finish.py
│       │   ├── opening.blend
│       │   ├── opening.mp4
│       │   ├── opening.py
│       │   ├── ru_roman0.wav
│       │   ├── ru_roman1.wav
│       │   ├── scratch.wav
│       │   ├── sound.py
│       │   ├── titles.ass
│       │   └── voice.py
│       ├── A1.png
│       ├── A2.blend
│       ├── A2.png
│       ├── episode.json
│       └── stage.py
├── studio/
│   ├── assets/
│   │   ├── Lantern.glb
│   │   ├── SheenChair.glb
│   │   ├── WaterBottle.glb
│   │   ├── blue_cap.blend
│   │   ├── boat.blend
│   │   ├── pour.blend
│   │   └── shore.blend
│   ├── environment/
│   │   ├── pier.py
│   │   └── shore.py
│   ├── scenes/
│   │   ├── boat.json
│   │   ├── bottles.json
│   │   ├── flood.json
│   │   ├── pour.jpg
│   │   ├── pour.json
│   │   ├── props.json
│   │   ├── shore.jpg
│   │   └── shore.json
│   ├── .gitignore
│   ├── README.md
│   ├── catalog.json
│   ├── episode.py
│   ├── extract.py
│   ├── geometry.py
│   ├── glassware.py
│   ├── lighting.py
│   ├── materials.py
│   ├── pour.py
│   ├── render.py
│   ├── test_episode.py
│   └── test_pour.py
├── .gitignore
├── AGENTS.md
└── README.md
~~~

## Каталог Blender

| ID | Модель | Файл |
|---|---|---|
| blue_cap | Прозрачная бутылка с синей крышкой | `studio/assets/blue_cap.blend` |
| boat | Лодка с грузом и верёвкой | `studio/assets/boat.blend` |
| bottle | Бутылка | `studio/assets/WaterBottle.glb` |
| chair | Кресло | `studio/assets/SheenChair.glb` |
| flood | Затопленная улица с лодкой, 144 кадра | `production/kakhovka/v2/opening.blend` |
| lantern | Уличный фонарь | `studio/assets/Lantern.glb` |
| pour | Б1 · открытая бутылка и стакан, 144 кадра | `studio/assets/pour.blend` |
| shore | Обмелевший берег и причал, 144 кадра | `studio/assets/shore.blend` |

## production/kakhovka/episode.json

| План | Секунды | Сюжет | Сцена | Исходник | Статус |
|---|---|---|---|---|---|
| A1 | 0–3 | Бутылка в лодке | flood | `v2/opening.py` | reference |
| A2 | 3–6 | Затопленная улица | flood | `v2/opening.py` | reference |
| A3 | 6–12 | Плотина и Днепр | — | `cut/river.py` | draft |
| A4 | 12–17 | Затопление ниже плотины | — | `cut/river.py` | draft |
| A5 | 17–23 | Обмеление выше плотины | — | `cut/river.py` | draft |
| A6 | 23–29 | Обнажившийся берег | shore | `cut/shore.py` | revised |
| A7 | 29–36 | Передача бутылки | — | `cut/shots.py` | draft |
| A8 | 36–42 | Вода в стакане | pour | `cut/pour.py` | revised |
