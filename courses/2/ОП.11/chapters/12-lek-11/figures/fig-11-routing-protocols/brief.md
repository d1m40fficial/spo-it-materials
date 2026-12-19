# Figure brief: fig-11-routing-protocols

Три кнопки переключают протокол маршрутизации, а карточка показывает масштаб сети, метрику, применение и ограничение.

- **Course / chapter / position:** ОП.11 · Ch 11 · Fig 2 of the chapter
- **Size:** Widget (comparison, three states)
- **Reader:** has met RIP, OSPF and BGP as names and knows that dynamic protocols build routes automatically. They still mix up hop count, link cost and path policy.

## The idea it must make obvious

Протокол выбирают по масштабу сети и тому, что он считает лучшим путём. RIP считает переходы и подходит маленькой сети, OSPF считает стоимость каналов и работает в организации, BGP выбирает путь по атрибутам и политике между автономными системами.

## Truth (the model)

- states: RIP, OSPF, BGP.
- RIP: distance-vector, hop count, 15 hops maximum, 16 means unreachable, UDP port 520.
- OSPF: link-state, interface cost, areas with backbone area 0, IP protocol 89, multicast 224.0.0.5 and 224.0.0.6.
- BGP: path-vector, attributes and policy, eBGP between autonomous systems and iBGP inside one autonomous system, TCP port 179.
- the opening state is RIP, then the lecture moves to OSPF and BGP.

## Interaction

- **Pointer and keyboard:** three buttons in a group with `aria-pressed`; the card is an `aria-live` region; focus ring stays visible.
- **Readout:** number, name, badge, scale, metric, application and limitation change together.
- **Reduced motion:** no animation, so the widget works the same with `prefers-reduced-motion`.

## Card text

- **Title:** Масштаб, метрика и применение
- **Hint:** Выберите протокол и сравните масштаб, метрику и применение.
- **States:** RIP · OSPF · BGP
- **Rows:** Масштаб · Метрика · Применение · Ограничение

## How the chapter uses it

Before: "Внутри небольшой учебной сети колледжа чаще всего достаточно OSPF и статического маршрута по умолчанию к провайдеру." After: "Карточка помогает не заучивать список, а сопоставить протокол с задачей."

## Done when

- the HTML opens without external dependencies and stays light in both page themes;
- all three buttons change the card and the keyboard focus remains visible;
- at 390 px the rows stack and there is no horizontal scroll;
- the wording matches the lecture and has no long dashes.
