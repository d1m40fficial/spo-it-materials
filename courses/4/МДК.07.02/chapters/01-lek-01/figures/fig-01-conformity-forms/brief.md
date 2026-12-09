# Figure brief: fig-01-conformity-forms

Четыре кнопки переключают формы оценки соответствия, а карточка показывает суть, участников, доказательства и того, кто отвечает за вывод.

- **Course / chapter / position:** ИС · Ch 1 · Fig 2 of the chapter
- **Size:** Widget (one comparison, four states)
- **Reader:** has read that certification is independent proof of conformity and has met the words заявитель, орган, лаборатория, аккредитация. They still mix up who checks and who signs the decision.

## The idea it must make obvious

Формы отличаются не названием, а распределением ролей: при декларировании вывод подписывает заявитель, при сертификации независимый орган, а аккредитация оценивает не систему, а компетентность проверяющих. Доказательства при этом собираются в разном объёме.

## Truth (the model)

- states: обязательная сертификация, декларирование, добровольная сертификация, аккредитация.
- rule: each state names the essence, the participants, the evidence and the owner of the conclusion.
- concrete values: декларирование всегда оставляет ответственность у заявителя; аккредитация никогда не выдаёт сертификат на информационную систему.
- the opening state is обязательная сертификация, because the lecture starts from the legal frame and then explains why ordinary software usually goes the voluntary route.

## Interaction

- **Pointer and keyboard:** four buttons in a group; each button has `aria-pressed` and the card is an `aria-live` region.
- **Readout:** the card heading, badge, three definition rows and the responsibility row change together.
- **Reduced motion:** no animation, so the widget works the same with `prefers-reduced-motion`.

## Card text

- **Title:** Кто проверяет, кто отвечает и чем подтверждён вывод
- **Hint:** Нажмите кнопку и сравните, кто собирает доказательства и кто подписывает вывод.
- **States:** Обязательная сертификация · Декларирование · Добровольная сертификация · Аккредитация
- **Rows:** Суть · Участники · Доказательства · Кто отвечает за вывод

## How the chapter uses it

Before: "Декларирование это заявление под собственную ответственность, сертификация это решение третьей стороны." After: "Карточка показывает, что различие проходит по подписи под выводом, а аккредитация стоит отдельно: она подтверждает компетентность проверяющих, а не качество системы."

## Done when

- the HTML opens without external dependencies and stays light in both page themes;
- all four buttons change the card and the keyboard focus remains visible;
- at 390 px the rows stack and there is no horizontal scroll;
- the wording matches the lecture and has no long dashes.
