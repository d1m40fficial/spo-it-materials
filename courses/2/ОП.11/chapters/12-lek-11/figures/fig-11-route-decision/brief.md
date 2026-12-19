# Figure brief: fig-11-route-decision

Кнопки с адресами выбирают получателя, таблица подсвечивает совпавшие маршруты и победителя, а карточка правил показывает длину префикса, административное расстояние и метрику.

- **Course / chapter / position:** ОП.11 · Ch 11 · Fig 1 of the chapter
- **Size:** Widget (comparison, four addresses)
- **Reader:** has read that a router stores networks, next hops and interfaces and has met the rule of the longest matching prefix. They still compare rows by list order or confuse a default route with an exact match.

## The idea it must make obvious

Маршрутизатор выбирает не первую и не самую доверенную строку, а самый длинный совпавший префикс. Административное расстояние и метрика вступают в силу только при равной длине префикса, поэтому конкретный динамический маршрут /24 побеждает статический маршрут по умолчанию /0.

## Truth (the model)

- table rows: 10.0.0.0/8 via R1 (eth0, AD 110, metric 30), 10.1.0.0/16 via R2 (eth1, AD 110, metric 20), 10.1.2.0/24 via R3 (eth2, AD 110, metric 10), 0.0.0.0/0 via R4 (eth3, AD 1, metric 0).
- addresses: 10.1.2.55 matches four rows and wins 10.1.2.0/24; 10.1.5.7 matches /8, /16 and /0 and wins /16; 10.2.3.4 matches /8 and /0 and wins /8; 8.8.8.8 matches only /0 and uses the default route.
- rule order: longest prefix first, then administrative distance, then metric.
- the default route has the shortest prefix and is used only when no specific route matches.

## Interaction

- **Pointer and keyboard:** four buttons in a group with `aria-pressed`; the status line is an `aria-live` region; keyboard focus stays visible.
- **Readout:** the table marks all matching rows, highlights the winner and dims non-matching rows; the three rule cards and status text update together.
- **Reduced motion:** no animation, so the widget works the same with `prefers-reduced-motion`.

## Card text

- **Title:** Самый длинный совпавший префикс
- **Hint:** Выберите адрес назначения. Совпавшие строки подсвечиваются, а победитель отмечается слева и в карточке правил.
- **States:** 10.1.2.55 · 10.1.5.7 · 10.2.3.4 · 8.8.8.8
- **Columns:** Сеть · Следующий узел · Интерфейс · AD · Метрика
- **Rules:** Самый длинный префикс · Административное расстояние · Метрика

## How the chapter uses it

Before: "Конкретный динамический маршрут побеждает менее точный статический маршрут, потому что длина префикса проверяется раньше." After: "На рисунке видно, как одна и та же таблица отвечает на разные адреса, и карточка правил напоминает порядок выбора."

## Done when

- the HTML opens without external dependencies and stays light in both page themes;
- all four buttons change the table, the rule cards and the status line, and keyboard focus remains visible;
- at 390 px the table and cards fit without horizontal scroll;
- the wording matches the lecture and has no long dashes.
