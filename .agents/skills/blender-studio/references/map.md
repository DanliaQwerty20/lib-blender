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
│   ├── series/
│   │   ├── 01-timeline.md
│   │   ├── 02-ballots.md
│   │   ├── 03-lounge.md
│   │   ├── 04-minsk.md
│   │   ├── 05-week.md
│   │   ├── 06-press.md
│   │   ├── 07-exchange.md
│   │   ├── 08-kitchen.md
│   │   ├── 09-shift.md
│   │   ├── 10-kakhovka.md
│   │   ├── 11-theatre.md
│   │   ├── 12-evacuation.md
│   │   ├── 13-ferry.md
│   │   ├── 14-station.md
│   │   ├── 15-shelf.md
│   │   ├── 16-sorting.md
│   │   └── README.md
│   ├── styles/
│   │   ├── format.md
│   │   ├── metro.png
│   │   ├── ruble.html
│   │   └── ruble.mp4
│   ├── 40-reels.md
│   ├── reserve.md
│   └── storyboards-01.md
├── metrics/
│   ├── tokens.csv
│   ├── tokens.md
│   └── usage.py
├── production/
│   ├── ballots/
│   │   └── episode.json
│   ├── evacuation/
│   │   └── episode.json
│   ├── exchange/
│   │   └── episode.json
│   ├── ferry/
│   │   └── episode.json
│   ├── kakhovka/
│   │   ├── cut/
│   │   │   ├── .gitignore
│   │   │   ├── README.md
│   │   │   ├── assemble.py
│   │   │   ├── finish_pour.py
│   │   │   ├── kakhovka-42s-v2.mp4
│   │   │   ├── kakhovka-42s-v3.mp4
│   │   │   ├── kakhovka-42s.mp4
│   │   │   ├── pour.py
│   │   │   ├── revise.py
│   │   │   ├── river.mp4
│   │   │   ├── river.py
│   │   │   ├── shore.py
│   │   │   └── shots.py
│   │   ├── v2/
│   │   │   ├── .gitignore
│   │   │   ├── README.md
│   │   │   ├── ambience.wav
│   │   │   ├── clean.mp4
│   │   │   ├── finish.py
│   │   │   ├── opening.blend
│   │   │   ├── opening.mp4
│   │   │   ├── opening.py
│   │   │   ├── ru_roman0.wav
│   │   │   ├── ru_roman1.wav
│   │   │   ├── scratch.wav
│   │   │   ├── sound.py
│   │   │   ├── titles.ass
│   │   │   └── voice.py
│   │   ├── A1.png
│   │   ├── A2.blend
│   │   ├── A2.png
│   │   ├── episode.json
│   │   └── stage.py
│   ├── kitchen/
│   │   └── episode.json
│   ├── lounge/
│   │   └── episode.json
│   ├── minsk/
│   │   └── episode.json
│   ├── press/
│   │   └── episode.json
│   ├── shelf/
│   │   └── episode.json
│   ├── shift/
│   │   └── episode.json
│   ├── sorting/
│   │   └── episode.json
│   ├── station/
│   │   └── episode.json
│   ├── theatre/
│   │   └── episode.json
│   ├── timeline/
│   │   └── episode.json
│   ├── week/
│   │   └── episode.json
│   └── offsets.csv
├── studio/
│   ├── assets/
│   │   ├── series/
│   │   │   ├── ballots.blend
│   │   │   ├── evacuation.blend
│   │   │   ├── exchange.blend
│   │   │   ├── ferry.blend
│   │   │   ├── kitchen.blend
│   │   │   ├── lounge.blend
│   │   │   ├── minsk.blend
│   │   │   ├── press.blend
│   │   │   ├── shelf.blend
│   │   │   ├── shift.blend
│   │   │   ├── sorting.blend
│   │   │   ├── station.blend
│   │   │   ├── theatre.blend
│   │   │   ├── timeline.blend
│   │   │   ├── ukraine.json
│   │   │   └── week.blend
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
│   │   ├── cut_badge.json
│   │   ├── cut_bench.json
│   │   ├── cut_clause.json
│   │   ├── cut_coach.json
│   │   ├── cut_crimea.json
│   │   ├── cut_deck.json
│   │   ├── cut_east.json
│   │   ├── cut_heat.json
│   │   ├── cut_label.json
│   │   ├── cut_mic.json
│   │   ├── cut_midnight.json
│   │   ├── cut_notice.json
│   │   ├── cut_return.json
│   │   ├── cut_rewind.json
│   │   ├── cut_room.json
│   │   ├── cut_sign.json
│   │   ├── cut_slot.json
│   │   ├── cut_square.json
│   │   ├── cut_stock.json
│   │   ├── cut_switch.json
│   │   ├── cut_tap.json
│   │   ├── cut_ticket.json
│   │   ├── cut_years.json
│   │   ├── flood.json
│   │   ├── pour.jpg
│   │   ├── pour.json
│   │   ├── props.json
│   │   ├── shore.jpg
│   │   ├── shore.json
│   │   ├── topic_ballots.json
│   │   ├── topic_evacuation.json
│   │   ├── topic_exchange.json
│   │   ├── topic_ferry.json
│   │   ├── topic_kitchen.json
│   │   ├── topic_lounge.json
│   │   ├── topic_minsk.json
│   │   ├── topic_press.json
│   │   ├── topic_shelf.json
│   │   ├── topic_shift.json
│   │   ├── topic_sorting.json
│   │   ├── topic_station.json
│   │   ├── topic_theatre.json
│   │   ├── topic_timeline.json
│   │   └── topic_week.json
│   ├── series/
│   │   ├── previews/
│   │   │   ├── cut_badge.jpg
│   │   │   ├── cut_bench.jpg
│   │   │   ├── cut_clause.jpg
│   │   │   ├── cut_coach.jpg
│   │   │   ├── cut_crimea.jpg
│   │   │   ├── cut_deck.jpg
│   │   │   ├── cut_east.jpg
│   │   │   ├── cut_heat.jpg
│   │   │   ├── cut_label.jpg
│   │   │   ├── cut_mic.jpg
│   │   │   ├── cut_midnight.jpg
│   │   │   ├── cut_notice.jpg
│   │   │   ├── cut_return.jpg
│   │   │   ├── cut_rewind.jpg
│   │   │   ├── cut_room.jpg
│   │   │   ├── cut_sign.jpg
│   │   │   ├── cut_slot.jpg
│   │   │   ├── cut_square.jpg
│   │   │   ├── cut_stock.jpg
│   │   │   ├── cut_switch.jpg
│   │   │   ├── cut_tap.jpg
│   │   │   ├── cut_ticket.jpg
│   │   │   ├── cut_years.jpg
│   │   │   ├── flood.jpg
│   │   │   ├── pour.jpg
│   │   │   ├── shore.jpg
│   │   │   ├── topic_ballots.jpg
│   │   │   ├── topic_evacuation.jpg
│   │   │   ├── topic_exchange.jpg
│   │   │   ├── topic_ferry.jpg
│   │   │   ├── topic_kitchen.jpg
│   │   │   ├── topic_lounge.jpg
│   │   │   ├── topic_minsk.jpg
│   │   │   ├── topic_press.jpg
│   │   │   ├── topic_shelf.jpg
│   │   │   ├── topic_shift.jpg
│   │   │   ├── topic_sorting.jpg
│   │   │   ├── topic_station.jpg
│   │   │   ├── topic_theatre.jpg
│   │   │   ├── topic_timeline.jpg
│   │   │   └── topic_week.jpg
│   │   ├── README.md
│   │   ├── __init__.py
│   │   ├── archive.py
│   │   ├── city.py
│   │   ├── gallery.jpg
│   │   ├── gallery.py
│   │   ├── outline.py
│   │   ├── set.py
│   │   ├── topics.json
│   │   └── travel.py
│   ├── .gitignore
│   ├── README.md
│   ├── batch.py
│   ├── catalog.json
│   ├── episode.py
│   ├── extract.py
│   ├── geometry.py
│   ├── glassware.py
│   ├── lighting.py
│   ├── materials.py
│   ├── offsets.py
│   ├── pour.py
│   ├── render.py
│   ├── roughcut.py
│   ├── test_episode.py
│   ├── test_pour.py
│   └── test_series.py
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
| prop_badge | Пропуск на клипсе | `studio/assets/series/shift.blend` |
| prop_calendar | Лист настольного календаря | `studio/assets/series/shift.blend` |
| prop_clock | Настольные часы со стрелками | `studio/assets/series/minsk.blend` |
| prop_coach | Междугородний автобус | `studio/assets/series/evacuation.blend` |
| prop_key | Ключ с брелоком | `studio/assets/series/kitchen.blend` |
| prop_lamp | Лампа с выключателем | `studio/assets/series/kitchen.blend` |
| prop_microphone | Микрофон с ветрозащитой | `studio/assets/series/press.blend` |
| prop_parcel | Посылка с этикеткой | `studio/assets/series/shelf.blend` |
| prop_pen | Ручка | `studio/assets/series/minsk.blend` |
| prop_seat | Секция сидений в зале ожидания | `studio/assets/series/lounge.blend` |
| prop_suitcase | Чемодан с биркой и выдвижной ручкой | `studio/assets/series/week.blend` |
| prop_ticket | Билет с корешком | `studio/assets/series/evacuation.blend` |
| prop_ukraine | Контур Украины с Крымом · обзорная схема | `studio/assets/series/timeline.blend` |
| shore | Обмелевший берег и причал, 144 кадра | `studio/assets/shore.blend` |
| topic_ballots | 02 · Два условных бюллетеня в разных урнах | `studio/assets/series/ballots.blend` |
| topic_evacuation | 12 · Два билета на скамье, чемодан и автобус | `studio/assets/series/evacuation.blend` |
| topic_exchange | 07 · Два встречных автобуса на условной дороге | `studio/assets/series/exchange.blend` |
| topic_ferry | 13 · Автобус на гражданском пароме | `studio/assets/series/ferry.blend` |
| topic_kitchen | 08 · Ключ на столе, лампа, кран и радиатор в одной кухне | `studio/assets/series/kitchen.blend` |
| topic_lounge | 03 · Пустой зал прилёта, металлические кресла и подвесное табло | `studio/assets/series/lounge.blend` |
| topic_minsk | 04 · Папка на столе, линия под первым пунктом и настольные часы | `studio/assets/series/minsk.blend` |
| topic_press | 06 · Пустая трибуна, два микрофона и занавес | `studio/assets/series/press.blend` |
| topic_shelf | 15 · Промежуток в ряду товаров на полке, коробки на заднем плане | `studio/assets/series/shelf.blend` |
| topic_shift | 09 · Пропуск, календарь и часы сменяют дневное и ночное освещение | `studio/assets/series/shift.blend` |
| topic_sorting | 16 · Посылка с этикеткой на роликовой ленте | `studio/assets/series/sorting.blend` |
| topic_station | 14 · Колонка условной АЗС и подвесная табличка | `studio/assets/series/station.blend` |
| topic_theatre | 11 · Условная архитектурная модель театра с площадью | `studio/assets/series/theatre.blend` |
| topic_timeline | 01 · Катушка и лента с перфорацией на монтажном столе | `studio/assets/series/timeline.blend` |
| topic_week | 05 · Семь карточек складываются в билет у чемодана | `studio/assets/series/week.blend` |

## Серия в порядке рендера

| № | Банк | Выпуск | Сцены |
|---|---|---|---|
| 01 | 09 | [2014 или 2022? Почему у войны две даты?](../../../../content/series/01-timeline.md) | topic_timeline, cut_rewind, cut_crimea, cut_east, cut_clause, cut_return, cut_years |
| 02 | 10 | [Крым. Что произошло между двумя голосованиями?](../../../../content/series/02-ballots.md) | topic_ballots, cut_slot |
| 03 | 11 | [MH17. Рейс, который так и не долетел](../../../../content/series/03-lounge.md) | topic_lounge, cut_sign |
| 04 | 12 | [Минские соглашения. Что было написано в первом пункте?](../../../../content/series/04-minsk.md) | topic_minsk, cut_midnight |
| 05 | 13 | [Семь дней, за которые из Украины уехал миллион человек](../../../../content/series/05-week.md) | topic_week, cut_ticket |
| 06 | 15 | [Мобилизация в России. Откуда взялись 300 тысяч?](../../../../content/series/06-press.md) | topic_press, cut_mic |
| 07 | 16 | [Тысяча на тысячу. Как прошли три дня обмена?](../../../../content/series/07-exchange.md) | topic_exchange, cut_coach |
| 08 | 05 | [556 тысяч человек без света. Что произошло в Белгородской области?](../../../../content/series/08-kitchen.md) | topic_kitchen, cut_switch, cut_heat, cut_tap, cut_room |
| 09 | 04 | [Чернобыль. Рабочая смена длиной почти в месяц](../../../../content/series/09-shift.md) | topic_shift, cut_badge |
| 10 | 02 | [Каховская ГЭС. Как наводнение оставило людей без питьевой воды?](../../../../content/series/10-kakhovka.md) | flood, shore, pour |
| 11 | 17 | [Мариуполь. Зачем перед театром написали «ДЕТИ»?](../../../../content/series/11-theatre.md) | topic_theatre, cut_square |
| 12 | 03 | [Курская область. Сколько человек покинули свои дома?](../../../../content/series/12-evacuation.md) | topic_evacuation, cut_bench |
| 13 | 21 | [Крымский мост. Что произошло после взрыва?](../../../../content/series/13-ferry.md) | topic_ferry, cut_deck |
| 14 | 24 | [Когда за ударами по российским НПЗ последовал дефицит бензина](../../../../content/series/14-station.md) | topic_station, cut_notice |
| 15 | 26 | [Как удар по складу добрался до полки супермаркета](../../../../content/series/15-shelf.md) | topic_shelf, cut_stock |
| 16 | 25 | [Когда под удар попали склады российских маркетплейсов](../../../../content/series/16-sorting.md) | topic_sorting, cut_label |

## production/ballots/episode.json

| План | Секунды | Сюжет | Сцена | Исходник | Статус |
|---|---|---|---|---|---|
| R02-1 | 0–4 | 16 и 27 марта 2014 | topic_ballots | `../../studio/series/archive.py` | layout |
| R02-2 | 4–8 | Крым | cut_slot | `../../studio/series/archive.py` | layout |
| R02-3 | 8–14 | Генассамблея ООН | — | `episode.json` | planned |
| R02-4 | 14–21 | 18 марта | — | `episode.json` | planned |
| R02-5 | 21–27 | Нью-Йорк | — | `episode.json` | planned |
| R02-6 | 27–34 | Пункт 5 | — | `episode.json` | planned |

## production/evacuation/episode.json

| План | Секунды | Сюжет | Сцена | Исходник | Статус |
|---|---|---|---|---|---|
| R12-1 | 0–4 | Курская область | topic_evacuation | `../../studio/series/travel.py` | layout |
| R12-2 | 4–10 | Около 180 000 | — | `episode.json` | planned |
| R12-3 | 10–14 | 12 августа | cut_bench | `../../studio/series/travel.py` | layout |
| R12-4 | 14–20 | 22 августа | — | `episode.json` | planned |
| R12-5 | 20–27 | Данные на 22.08.2024 | — | `episode.json` | planned |

## production/exchange/episode.json

| План | Секунды | Сюжет | Сцена | Исходник | Статус |
|---|---|---|---|---|---|
| R07-1 | 0–4 | 23–25 мая 2025 | topic_exchange | `../../studio/series/travel.py` | layout |
| R07-2 | 4–10 | Стамбул | — | `episode.json` | planned |
| R07-3 | 10–14 | Пятница | cut_coach | `../../studio/series/travel.py` | layout |
| R07-4 | 14–20 | 23 → 24 → 25 мая | — | `episode.json` | planned |
| R07-5 | 20–26 | 1 000 + 1 000 = 2 000 | — | `episode.json` | planned |

## production/ferry/episode.json

| План | Секунды | Сюжет | Сцена | Исходник | Статус |
|---|---|---|---|---|---|
| R13-1 | 0–4 | 9 октября 2022 | topic_ferry | `../../studio/series/travel.py` | layout |
| R13-2 | 4–10 | 8 октября 2022 | — | `episode.json` | planned |
| R13-3 | 10–15 | 9 октября | — | `episode.json` | planned |
| R13-4 | 15–19 | Автобусы | cut_deck | `../../studio/series/travel.py` | layout |
| R13-5 | 19–25 | Архив событий | — | `episode.json` | planned |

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

## production/kitchen/episode.json

| План | Секунды | Сюжет | Сцена | Исходник | Статус |
|---|---|---|---|---|---|
| C1 | 0–4 | Белгородская область | topic_kitchen | `../../studio/series/city.py` | layout |
| C2 | 4–10 | По словам губернатора | — | `episode.json` | planned |
| C3 | 10–15 | Свет | cut_switch | `../../studio/series/city.py` | layout |
| C4 | 15–19 | Тепло | cut_heat | `../../studio/series/city.py` | layout |
| C5 | 19–23 | Вода | cut_tap | `../../studio/series/city.py` | layout |
| C6 | 23–28 | Можно ли сложить? | — | `episode.json` | planned |
| C7 | 28–35 | Условный пример | cut_room | `../../studio/series/city.py` | layout |
| C8 | 35–42 | Данные на утро 9 января | — | `episode.json` | planned |

## production/lounge/episode.json

| План | Секунды | Сюжет | Сцена | Исходник | Статус |
|---|---|---|---|---|---|
| R03-1 | 0–4 | 17 июля 2014 | topic_lounge | `../../studio/series/travel.py` | layout |
| R03-2 | 4–8 | MH17 | cut_sign | `../../studio/series/travel.py` | layout |
| R03-3 | 8–14 | 283 пассажира | — | `episode.json` | planned |
| R03-4 | 14–20 | Восток Украины | — | `episode.json` | planned |
| R03-5 | 20–27 | 298 погибших | — | `episode.json` | planned |

## production/minsk/episode.json

| План | Секунды | Сюжет | Сцена | Исходник | Статус |
|---|---|---|---|---|---|
| R04-1 | 0–4 | Минск | topic_minsk | `../../studio/series/archive.py` | layout |
| R04-2 | 4–9 | 12 февраля | — | `episode.json` | planned |
| R04-3 | 9–16 | Приложение I | — | `episode.json` | planned |
| R04-4 | 16–20 | 00 часов 00 минут | cut_midnight | `../../studio/series/archive.py` | layout |
| R04-5 | 20–27 | 12 → 15 февраля 2015 | — | `episode.json` | planned |

## production/press/episode.json

| План | Секунды | Сюжет | Сцена | Исходник | Статус |
|---|---|---|---|---|---|
| R06-1 | 0–4 | Россия | topic_press | `../../studio/series/archive.py` | layout |
| R06-2 | 4–10 | Президент России | — | `episode.json` | planned |
| R06-3 | 10–14 | В тот же день | cut_mic | `../../studio/series/archive.py` | layout |
| R06-4 | 14–21 | Сергей Шойгу | — | `episode.json` | planned |
| R06-5 | 21–27 | Заявленный план на 21.09.2022 | — | `episode.json` | planned |

## production/shelf/episode.json

| План | Секунды | Сюжет | Сцена | Исходник | Статус |
|---|---|---|---|---|---|
| R15-1 | 0–4 | Украина | topic_shelf | `../../studio/series/city.py` | layout |
| R15-2 | 4–8 | Магазин ← распределительный центр | cut_stock | `../../studio/series/city.py` | layout |
| R15-3 | 8–14 | Июнь — ноябрь 2026 | — | `episode.json` | planned |
| R15-4 | 14–20 | Схема поставки | — | `episode.json` | planned |
| R15-5 | 20–27 | Временная нехватка отдельных продуктов | — | `episode.json` | planned |

## production/shift/episode.json

| План | Секунды | Сюжет | Сцена | Исходник | Статус |
|---|---|---|---|---|---|
| R09-1 | 0–4 | Чернобыльская АЭС | topic_shift | `../../studio/series/archive.py` | layout |
| R09-2 | 4–10 | 24 февраля 2022 | — | `episode.json` | planned |
| R09-3 | 10–14 | Персонал станции | cut_badge | `../../studio/series/archive.py` | layout |
| R09-4 | 14–20 | Станция выведена из эксплуатации | — | `episode.json` | planned |
| R09-5 | 20–27 | Почти четыре недели | — | `episode.json` | planned |

## production/sorting/episode.json

| План | Секунды | Сюжет | Сцена | Исходник | Статус |
|---|---|---|---|---|---|
| R16-1 | 0–4 | Условный заказ | topic_sorting | `../../studio/series/city.py` | layout |
| R16-2 | 4–8 | Посылка | cut_label | `../../studio/series/city.py` | layout |
| R16-3 | 8–13 | Пример интерфейса | — | `episode.json` | planned |
| R16-4 | 13–20 | Россия | — | `episode.json` | planned |
| R16-5 | 20–27 | Пункт 34 | — | `episode.json` | planned |

## production/station/episode.json

| План | Секунды | Сюжет | Сцена | Исходник | Статус |
|---|---|---|---|---|---|
| R14-1 | 0–4 | Условная АЗС | topic_station | `../../studio/series/city.py` | layout |
| R14-2 | 4–10 | Доклад УВКПЧ | — | `episode.json` | planned |
| R14-3 | 10–17 | Россия | — | `episode.json` | planned |
| R14-4 | 17–21 | Нехватка топлива | cut_notice | `../../studio/series/city.py` | layout |
| R14-5 | 21–28 | Виды топлива и города не перечислены | — | `episode.json` | planned |

## production/theatre/episode.json

| План | Секунды | Сюжет | Сцена | Исходник | Статус |
|---|---|---|---|---|---|
| R11-1 | 0–4 | Мариуполь | topic_theatre | `../../studio/series/city.py` | layout |
| R11-2 | 4–10 | Сотни мирных жителей | — | `episode.json` | planned |
| R11-3 | 10–14 | Две надписи | cut_square | `../../studio/series/city.py` | layout |
| R11-4 | 14–20 | По материалам Amnesty International | — | `episode.json` | planned |
| R11-5 | 20–27 | 16 марта 2022 | — | `episode.json` | planned |

## production/timeline/episode.json

| План | Секунды | Сюжет | Сцена | Исходник | Статус |
|---|---|---|---|---|---|
| B1 | 0–4 | 24 февраля 2022 | topic_timeline | `../../studio/series/archive.py` | layout |
| B2 | 4–8 | 2022 → 2014 | cut_rewind | `../../studio/series/archive.py` | layout |
| B3 | 8–13 | Крым | cut_crimea | `../../studio/series/archive.py` | layout |
| B4 | 13–18 | Донбасс | cut_east | `../../studio/series/archive.py` | layout |
| B5 | 18–25 | 12.02.2015 | cut_clause | `../../studio/series/archive.py` | layout |
| B6 | 25–32 | 24.02.2022 | cut_return | `../../studio/series/archive.py` | layout |
| B7 | 32–39 | 2014 | cut_years | `../../studio/series/archive.py` | layout |

## production/week/episode.json

| План | Секунды | Сюжет | Сцена | Исходник | Статус |
|---|---|---|---|---|---|
| R05-1 | 0–4 | Февраль — март 2022 | topic_week | `../../studio/series/travel.py` | layout |
| R05-2 | 4–9 | 24 февраля 2022 | — | `episode.json` | planned |
| R05-3 | 9–15 | 3 марта | — | `episode.json` | planned |
| R05-4 | 15–19 | 7 × 24 × 60 = 10 080 минут | cut_ticket | `../../studio/series/travel.py` | layout |
| R05-5 | 19–26 | 1 000 000 ÷ 10 080 ≈ 99 | — | `episode.json` | planned |
