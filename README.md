# lib-blender

[16 выпусков и раскадровки](content/series/README.md) · [Галерея](studio/series/gallery.jpg) · [Пакетный рендер](studio/series/README.md) · [Монтажная таблица](production/offsets.csv) · [Резерв тем](content/reserve.md)

[План производства A1–A8](production/kakhovka/episode.json) · [Монтаж v3](production/kakhovka/cut/kakhovka-42s-v3.mp4) · [Кадры A6](studio/scenes/shore.jpg) · [Кадры A8](studio/scenes/pour.jpg)

Библиотека компонентов Blender и производство вертикальных документальных роликов. Команды запускаются из корня репозитория.

| Раздел | Содержание |
|---|---|
| [studio](studio/README.md) | Каталог моделей, материалы, освещение, JSON-сцены и рендер |
| [content](content/storyboards-01.md) | Сюжеты, раскадровки, фактура и ссылки на источники |
| [production/kakhovka](production/kakhovka/cut/README.md) | Постановка конкретных планов и сборка ролика |
| [metrics](metrics/tokens.md) | Учёт затрат на производство |

## Граница между проектами

Повторяемые компоненты размещаем в `studio/`. Сценарий, композицию и монтаж отдельного выпуска держим в `production/`. Библиотека не использует API социальных сетей. В отдельную панель [Reels Admin](https://github.com/DanliaQwerty20/reels-admin) передаём экспортированный MP4 до 100 МиБ. Для рендера не требуются сервер панели, токены или база публикаций.

До разделения панель находилась в корне этого репозитория. При переходе сохраните локальные `data/`, `secrets/` и `.env` отдельно и перенесите в каталог панели после остановки старой очереди.

## Навигация для разработки

[Навык Blender Studio](.agents/skills/blender-studio/SKILL.md) · [Дерево, каталог и планы](.agents/skills/blender-studio/references/map.md) · [Режиссура](.agents/skills/reels-documentary/SKILL.md)

В новом клоне автоматическое обновление карты включается командой `git config --local core.hooksPath .githooks`. Если уже используются другие хуки, см. раздел «Обновление карты» в навыке.
