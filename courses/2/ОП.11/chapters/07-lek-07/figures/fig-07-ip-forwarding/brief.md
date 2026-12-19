# Figure brief: fig-07-ip-forwarding

Кнопки «Следующий шаг» и «Назад» проводят пакет от клиента через два маршрутизатора к серверу, а карточка показывает решение, IP-адреса, TTL и кадр на каждом участке.

- **Course / chapter / position:** ОП.11 · Ch 7 · Fig 2 of the chapter
- **Size:** Widget (one route through three networks, four steps)
- **Reader:** has read that IP addresses stay the same while frames change, and has met the routing table and longest prefix match. They still confuse the destination IP with the destination MAC and forget that TTL drops at each router.

## The idea it must make obvious

IP-адреса отправителя и получателя сохраняются на всём пути, а кадр пересобирается в каждом сегменте со своими MAC-адресами. TTL уменьшается на каждом маршрутизаторе: 64 на клиенте, 63 после R1, 62 после R2. Маршрутизатор выбирает следующий узел по адресу назначения и таблице маршрутов.

## Truth (the model)

- states: client 192.168.10.10/24, router R1 with 192.168.10.1 and 10.0.12.1, router R2 with 10.0.12.2 and 192.168.20.1, server 192.168.20.20/24.
- rule: each step names the active node, its routing decision, the unchanged IP pair, the TTL value and the frame on that segment.
- concrete values: source 192.168.10.10, destination 192.168.20.20, TTL 64 then 63 then 62, transit network 10.0.12.0/30, server network 192.168.20.0/24.
- the opening state is the client, because the packet starts at the source host.

## Interaction

- **Pointer and keyboard:** «Назад», «Следующий шаг» and «Сброс» buttons; disabled states at both ends; keyboard focus stays visible.
- **Readout:** counter, active node, step number, decision, IP addresses, TTL and frame text change together; the card is an `aria-live` region.
- **Reduced motion:** only a short border and background change; the widget works the same with `prefers-reduced-motion`.

## Card text

- **Title:** Путь пакета через три сети
- **Hint:** Пройдите пакет: карточка показывает адреса, TTL и решение на каждом узле.
- **States:** шаг 1 из 4, шаг 2 из 4, шаг 3 из 4, шаг 4 из 4
- **Rows:** Решение · IP-адреса · TTL · Кадр на участке

## How the chapter uses it

Before: "В примере на рисунке клиент 192.168.10.10/24 отправляет пакет серверу 192.168.20.20 с TTL 64." After: "Сервер получает пакет с TTL 62, IP-адреса отправителя и получателя на всём пути не изменились."

## Done when

- the HTML opens without external dependencies and stays light in both page themes;
- all four steps change the active node and the card;
- at 390 px the route fits without horizontal scroll;
- the wording matches the lecture and has no long dashes.
