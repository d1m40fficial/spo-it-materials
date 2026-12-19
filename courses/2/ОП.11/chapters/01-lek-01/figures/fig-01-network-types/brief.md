# Figure brief: fig-01-network-types

Четыре кнопки переключают тип сети по масштабу, а карточка показывает охват, примеры, риски и того, кто управляет сетью.

- **Course / chapter / position:** ОП.11 · Ch 1 · Fig 1 of the chapter
- **Size:** Widget (one comparison, four states)
- **Reader:** has read that a network connects devices for sharing resources and has met LAN, MAN and WAN. They still judge network type by whether it has internet access, not by territory and ownership.

## The idea it must make obvious

Тип сети задаётся масштабом и зоной ответственности, а не наличием выхода в интернет. У каждого масштаба свои типичные риски: в PAN перехватывают радиоканал, в LAN ломается один коммутатор или страдает плоская сеть, в MAN зависит от общей магистрали, в WAN усиливаются задержка, чужие маршруты и незащищённые каналы.

## Truth (the model)

- states: PAN, LAN, MAN, WAN.
- rule: each state has an охват, examples, risks and owner.
- concrete values: LAN covers a room, building or campus; MAN covers a district or city; WAN covers countries and the world; PAN covers a few metres around one person.
- the opening state is PAN, then the lecture scales up to LAN, MAN and WAN.

## Interaction

- **Pointer and keyboard:** four buttons in a group; each button has `aria-pressed`, the card is an `aria-live` region, focus ring stays visible.
- **Readout:** number, name, badge, охват, примеры, риски and owner change together.
- **Reduced motion:** no animation, so the widget works the same with `prefers-reduced-motion`.

## Card text

- **Title:** Тип сети определяет охват, примеры и риски
- **Hint:** Нажмите кнопку и сравните охват, примеры и риски каждого масштаба.
- **States:** PAN · LAN · MAN · WAN
- **Rows:** Охват · Примеры · Риски · Кто управляет

## How the chapter uses it

Before: "Сети различают по масштабу: от персональной вокруг человека до глобальной между странами." After: "Карточка показывает, что меняются не только метры: вместе с охватом растёт число посредников и меняется состав рисков."

## Done when

- the HTML opens without external dependencies and stays light in both page themes;
- all four buttons change the card and the keyboard focus remains visible;
- at 390 px the rows stack and there is no horizontal scroll;
- the wording matches the lecture and has no long dashes.
