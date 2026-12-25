# Blender Modeling

An agent skill for building Blender models from references and checking the result from multiple angles. The workflow and examples are written in Russian.

[Открыть в каталоге skills.sh](https://www.skills.sh/apollon977/blender-modeling/blender-modeling)

[Установка](#установка) · [Пример для Codex](#пример-для-codex)

## Галерея

### AH-6M Little Bird · борт 347

Вертолёт после вылета. На крупных планах видны следы эксплуатации на обшивке, остекление и приборы кабины.

[![AH-6M Little Bird после вылета, вид в три четверти](gallery/little-bird/hero.png)](gallery/little-bird/hero.png)

| Вид спереди                                                                                                 | Кабина                                                                                             | Шасси и подвеска                                                                                   |
| ----------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------- |
| [![Лобовое стекло и носовая часть](gallery/little-bird/windshield.png)](gallery/little-bird/windshield.png) | [![Приборная панель с места пилота](gallery/little-bird/panel.png)](gallery/little-bird/panel.png) | [![Полозья и подвеска крупным планом](gallery/little-bird/gear.png)](gallery/little-bird/gear.png) |

[Порог кабины](gallery/little-bird/cabin.png) · [Центральная консоль](gallery/little-bird/console.png) · [Хвостовая часть](gallery/little-bird/aft.png)

### Трейсер · версия 5

Фан-арт по мотивам Overwatch. Общий силуэт, портрет в очках и два ракурса лица без очков.

<p>
  <a href="gallery/tracer/full.png"><img src="gallery/tracer/full.png" width="27%" alt="Трейсер в полный рост"></a>
  <a href="gallery/tracer/portrait.png"><img src="gallery/tracer/portrait.png" width="33%" alt="Трейсер в очках"></a>
  <a href="gallery/tracer/face.png"><img src="gallery/tracer/face.png" width="34%" alt="Лицо Трейсер без очков, вид спереди"></a>
</p>

[Лицо в три четверти](gallery/tracer/turn.png) · [Все рендеры Трейсер](gallery/tracer)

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
