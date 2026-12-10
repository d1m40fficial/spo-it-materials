# Figure brief: fig-04-minimal-rights

Чек-лист прав приложения: отметки меняют карточку, которая показывает, достаточно ли набора, что в нём лишнее и чем это грозит.

- **Course / chapter / position:** МДК.07.01 · Лекция 4 · Fig 2 of the chapter
- **Size:** Widget (checklist and live verdict)
- **Reader:** прочитал, что приложению нужны только четыре команды, но при выборе прав начинает отмечать всё, что «может пригодиться».

## The idea it must make obvious

Минимальный набор задаётся задачей приложения, а не удобством на будущее. Для деканата это SELECT, INSERT, UPDATE и DELETE на схему dean. Каждое право сверх этого расширяет последствия ошибки: CREATE и ALTER ломают миграции, DROP уничтожает данные, GRANT OPTION размножает доступ, FILE и PROCESS выходят за пределы базы.

## Truth (the model)

- states: набор из десяти прав, сгруппированных как обработка данных, управление схемой, управление доступом и сервером.
- required set: SELECT, INSERT, UPDATE, DELETE.
- rule: the card compares the chosen set with the required one and reports missing rights, extra rights and the consequence.
- verdicts: «минимум» when the sets match, «не хватает» when a required right is unset, «шире нужного» when an extra right is set.
- the opening state is the minimal set, so the reader sees the target before experimenting.

## Interaction

- **Pointer and keyboard:** native checkboxes with visible focus; the card is an `aria-live` region; the reset button returns the minimal set.
- **Readout:** badge, verdict, extra list with the reason for each extra right and the consequence text update on every change.
- **Reduced motion:** no animation.
- **Sizes:** two columns become one at 600 px, the checklist stays readable at 390 px.

## Card text

- **Title:** Соберите набор прав для приложения деканата
- **Hint:** Отмечайте права: карточка показывает, достаточно ли их и что лишнее.
- **Rows:** Достаточно · Лишнее · Последствие
- **Badges:** минимум · не хватает · шире нужного

## How the chapter uses it

Before: "Приложению деканата нужны четыре команды над базой dean, остальные права ему не нужны." After: "Границу набора задаёт не удобство, а список операций из задачи: формулировка «может пригодиться» почти всегда приводит к лишним правам, которые никто не проверяет и никто не отзывает."

## Done when

- the HTML opens without external dependencies and stays light in both page themes;
- each checkbox changes the verdict and the keyboard focus remains visible;
- the reset button restores the minimal set;
- at 390 px the layout stacks and there is no horizontal scroll;
- the wording matches the lecture and has no long dashes.
