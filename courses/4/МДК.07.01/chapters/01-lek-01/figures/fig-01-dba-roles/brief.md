# Figure brief: fig-01-dba-roles

Три кнопки переключают роль, а карточка показывает ответственность, артефакты, критерий успеха и цену ошибки.

- **Course / chapter / position:** МДК.07.01 · Лекция 1 · Fig 1 of the chapter
- **Size:** Widget (one comparison, three states)
- **Reader:** прочитал, что администратор отвечает за доступ, сохранность и скорость, а разработчик за поведение приложения. Путает, где заканчивается ответственность разработчика и начинается ответственность администратора.

## The idea it must make obvious

Роли различаются не набором команд, а последствиями, которые принимает человек. Разработчик оптимизирует доставку функции, администратор оптимизирует выживание данных, DevOps оптимизирует повторяемость пути изменений. Один человек может совмещать все три роли, но артефакты и цена ошибки остаются разными.

## Truth (the model)

- states: разработчик, администратор, DevOps.
- rule: each state names responsibility, artifacts, success criterion and the cost of a mistake.
- concrete values: администратор отвечает за копию и права; разработчик за схему и код; DevOps за воспроизводимость сборки, миграций и отката.
- the opening state is разработчик, because the lecture starts from the code and then shows what the code does not cover.

## Interaction

- **Pointer and keyboard:** three buttons in a group; each button has `aria-pressed`, the card is an `aria-live` region.
- **Readout:** the card number, role name, badge, responsibility, artifacts, success criterion and failure cost change together.
- **Reduced motion:** no animation, so the widget behaves the same with `prefers-reduced-motion`.
- **Sizes:** the card stays readable at 390 px, rows stack into one column.

## Card text

- **Title:** Кто за что отвечает и что оставляет после себя
- **Hint:** Нажмите кнопку: граница между ролями проходит не по командам, а по тому, какие последствия принимает человек.
- **States:** Разработчик · Администратор · DevOps
- **Rows:** Ответственность · Артефакты · Критерий успеха · Цена ошибки

## How the chapter uses it

Before: "Разработчик меняет поведение системы, администратор отвечает за состояние сервера." After: "Карточка показывает, что у каждой роли свой артефакт: миграция, проверенная копия, пайплайн. Спор о том, кто виноват, заменяется вопросом, чей артефакт отсутствовал."

## Done when

- the HTML opens without external dependencies and stays light in both page themes;
- all three buttons change the card and the keyboard focus remains visible;
- at 390 px the rows stack and there is no horizontal scroll;
- the wording matches the lecture and has no long dashes.
