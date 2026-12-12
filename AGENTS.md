# Reels Studio

For every new Reels or Shorts concept, storyboard, image prompt, animation, edit and visual review in this project, read and apply [.agents/skills/reels-documentary/SKILL.md](.agents/skills/reels-documentary/SKILL.md). Follow the user's latest explicit direction. This supersedes the earlier exploratory looks in content/styles/format.md. Keep the existing publisher independent of creative production.

For 3D work, check studio/catalog.json first. Prefer reusing an existing scene or collection via studio/render.py and a small studio/scenes/<id>.json. Start with preview, inspect the sheet, then render only changed shots. See studio/README.md for options. Keep voice and subtitles separate.

## Project navigation and maintenance

В начале каждой задачи прочитай [blender-studio](.agents/skills/blender-studio/SKILL.md) и [карту проекта](.agents/skills/blender-studio/references/map.md). Художественные требования дополняет reels-documentary. При изменениях архитектуры, сборки, команд и ролей модулей обновляй текст навыка и README в той же задаче. При работе с выпуском синхронизируй episode.json, каталог, сцену и превью. До коммита добавь в индекс только файлы задачи, выполни раздел «Обновление карты» навыка и проверь staged diff.
