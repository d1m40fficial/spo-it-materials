# Figure brief: fig-10-ipv6-types

Семь кнопок переключают типы адресов IPv6, а карточка показывает диапазон, назначение и пример каждого типа.

- **Course / chapter / position:** ОП.11 · Ch 11 · Fig 2 of the chapter
- **Size:** Widget (one comparison, seven states)
- **Reader:** has met unicast, link-local and multicast in IPv4, but still expects MAC-like records, private ranges and broadcast in IPv6. They confuse link-local, ULA, anycast and multicast.

## The idea it must make obvious

Тип адреса IPv6 задаётся диапазоном и ролью. Глобальный unicast маршрутизируется в интернете, ULA остаётся внутри организации, link-local действует только в одном сегменте и создаётся автоматически, петля и неопределённый адрес служебные, multicast доставляет сообщение подписанной группе, а anycast использует обычный unicast адрес на нескольких узлах без отдельного префикса. Широковещательного адреса нет.

## Truth (the model)

- states: Глобальный `2000::/3`, ULA `fc00::/7` с практикой `fd00::/8`, Link-local `fe80::/10`, Петля `::1/128`, Multicast `ff00::/8`, Anycast из unicast, Неопределённый `::/128`.
- global example uses documentation prefix `2001:db8::/32` and the lecture plan `2001:db8:cafe:10::/64`.
- link-local example shows zone id `%12`.
- multicast example: `ff02::1` all nodes, `ff02::2` all routers.
- anycast has no separate prefix; example is root DNS and content delivery networks.
- unspecified `::` is not assigned as a working interface address.

## Interaction

- **Pointer and keyboard:** seven buttons in a group; each has `aria-pressed`, the card is an `aria-live` region, focus ring stays visible.
- **Readout:** number, name, badge, range, purpose and example change together.
- **Reduced motion:** no animation, so the widget works the same with `prefers-reduced-motion`.

## Card text

- **Title:** Выбирайте тип: карточка показывает диапазон, назначение и пример
- **Rows:** Диапазон · Назначение · Пример
- **States:** Глобальный · ULA · Link-local · Петля · Multicast · Anycast · Неопределённый

## How the chapter uses it

Before: "IPv6 делит адреса по диапазону и назначению." After: "Карточка показывает, что anycast не имеет своего префикса, а link-local адрес привязан к интерфейсу через зону."

## Done when

- the HTML opens without external dependencies and stays light in both page themes;
- all seven buttons change the card and the keyboard focus remains visible;
- at 390 px the tabs wrap and there is no horizontal scroll;
- the wording matches the lecture and has no long dashes.
