# Figure brief: fig-04-privilege-levels

Четыре кнопки переключают уровень привилегии, а карточка показывает область действия, запись объекта, пример GRANT, что право открывает и цену ошибки.

- **Course / chapter / position:** МДК.07.01 · Лекция 4 · Fig 1 of the chapter
- **Size:** Widget (one comparison, four states)
- **Reader:** знает, что привилегия разрешает команду, но путает, на что она распространяется. Считает, что `GRANT SELECT ON *.*` и `GRANT SELECT (full_name) ON dean.students` отличаются только командой.

## The idea it must make obvious

Одна и та же привилегия на разных уровнях разрешает разный объём данных. Глобальный уровень действует на все схемы, включая будущие, уровень базы на одну схему, уровень таблицы на один объект, уровень столбца на часть строки. Чем уже область, тем меньше последствий у ошибки и тем больше работы по сопровождению.

## Truth (the model)

- states: глобальный `*.*`, база `dean.*`, таблица `dean.payments`, столбец `dean.students (full_name, email)`.
- rule: each state names scope, object record, one GRANT example, what becomes reachable and the cost of a mistake.
- concrete values: `GRANT PROCESS ON *.*` для служебной задачи, `GRANT SELECT, INSERT, UPDATE, DELETE ON dean.*` для приложения, `GRANT INSERT ON dean.payments` для одной таблицы, `GRANT SELECT (full_name, email) ON dean.students` для отчёта.
- the opening state is глобальный, because the lecture starts from the widest right and narrows it down.

## Interaction

- **Pointer and keyboard:** four buttons in a group; each button has `aria-pressed`, the card is an `aria-live` region.
- **Readout:** the number, level name, badge, scope, object record, example, reachable objects and failure cost change together.
- **Reduced motion:** no animation, so the widget behaves the same with `prefers-reduced-motion`.
- **Sizes:** the card stays readable at 390 px, rows stack into one column.

## Card text

- **Title:** Уровень привилегии сужает область действия
- **Hint:** Нажмите уровень: одна и та же привилегия SELECT на разных уровнях разрешает разный объём данных.
- **States:** Глобальный · База · Таблица · Столбец
- **Rows:** Область · Запись · Пример · Что открывает · Цена ошибки

## How the chapter uses it

Before: "Привилегии выдают на четырёх уровнях. Чем ниже уровень, тем точнее ограничение и тем больше записей приходится сопровождать." After: "Глобальный уровень действует на все схемы сервера и наследуется базами, которые появятся позже, а уровень столбца прячет часть полей той же строки."

## Done when

- the HTML opens without external dependencies and stays light in both page themes;
- all four buttons change the card and the keyboard focus remains visible;
- at 390 px the rows stack and there is no horizontal scroll;
- the wording matches the lecture and has no long dashes.
