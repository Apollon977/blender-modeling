# Blender Modeling

An agent skill for building Blender models from references and checking the result from multiple angles. The workflow and examples are written in Russian.

[Открыть в каталоге skills.sh](https://www.skills.sh/apollon977/blender-modeling/blender-modeling)

## Установка

Для Codex во всех проектах текущего пользователя выполните команду

```bash
npx skills add Apollon977/blender-modeling --skill blender-modeling -a codex -g
```

Чтобы выбрать другой агент и место установки, запустите

```bash
npx skills add Apollon977/blender-modeling
```

Для установки через npx нужен Node.js. Для моделирования агенту нужен доступ к установленному Blender и возможность запускать его из командной строки. Для скрипта слепого сравнения нужен Node.js 22 или новее.

## Пример для Codex

> $blender-modeling Создай по приложенным фото настольную лампу в Blender. Сверь форму плафона и зазоры между частями с фотографиями. Сохрани .blend, открой его заново и покажи вид спереди, сбоку и в три четверти.

## Что входит

- [Планирование по референсам](skills/blender-modeling/references/reference-planning.md), [построение формы](skills/blender-modeling/references/modeling.md) и [материалы](skills/blender-modeling/references/materials.md).
- [Персонажи](skills/blender-modeling/references/characters.md), [рельеф](skills/blender-modeling/references/terrain.md), [жидкости и эффекты](skills/blender-modeling/references/fluids-fx.md).
- [Визуальная проверка](skills/blender-modeling/references/visual-review.md) с сопоставлением силуэтов и [слепое сравнение](skills/blender-modeling/references/independent-review.md) двух вариантов.
- [Подготовка игровых моделей](skills/blender-modeling/references/game-pipeline.md), уровни детализации и проверка импорта.

Откройте [SKILL.md](skills/blender-modeling/SKILL.md), чтобы ознакомиться с полным процессом. Если агент не поддерживает независимые сессии, используйте обычную визуальную проверку.
