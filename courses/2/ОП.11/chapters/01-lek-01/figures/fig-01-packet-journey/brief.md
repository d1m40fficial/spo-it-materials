# Figure brief: fig-01-packet-journey

Кнопки «Следующий шаг» и «Назад» проводят запрос от клиента через два коммутатора и маршрутизатор к серверу, а карточка показывает шаг, устройство, действие и судьбу кадра.

- **Course / chapter / position:** ОП.11 · Ch 1 · Fig 2 of the chapter
- **Size:** Widget (one route, five steps)
- **Reader:** has read that a packet carries IP addresses and a frame carries MAC addresses. They still think the packet is rebuilt at every device or that the switch chooses the route between networks.

## The idea it must make obvious

На каждом участке меняется кадр, а IP-пакет с адресами отправителя и получателя остаётся тем же. Коммутатор выбирает порт по MAC-адресу внутри одного сегмента, маршрутизатор выбирает сеть по IP-адресу и собирает новый кадр для следующего участка.

## Truth (the model)

- states: клиент, коммутатор доступа, маршрутизатор, коммутатор серверного сегмента, сервер.
- rule: each step names the active device, what happens and what changes in the frame.
- concrete values: client 192.168.1.10, gateway 192.168.1.1, server 192.168.2.20, server network 192.168.2.0/24, TTL decreases by one at the router.
- the opening state is the client, because the request starts in the application.

## Interaction

- **Pointer and keyboard:** «Назад», «Следующий шаг» and «Сброс» buttons; disabled states at both ends; keyboard focus stays visible.
- **Readout:** counter, active node, step number, device, action and frame text change together; the card is an `aria-live` region.
- **Reduced motion:** no animation, so the widget works the same with `prefers-reduced-motion`.

## Card text

- **Title:** От клиента к серверу через два сегмента
- **Hint:** Нажмите «Следующий шаг»: на каждом участке меняется кадр, а IP-адреса отправителя и получателя остаются прежними.
- **States:** шаг 1 из 5, шаг 2 из 5, шаг 3 из 5, шаг 4 из 5, шаг 5 из 5
- **Rows:** Что происходит · Кадр на участке

## How the chapter uses it

Before: "Каждый узел на пути видит свою единицу данных: коммутатор работает с кадром, маршрутизатор с IP-пакетом." After: "Пройдите путь по шагам: коммутатор меняет только порт, маршрутизатор заменяет кадр, а IP-адреса остаются до самого сервера."

## Done when

- the HTML opens without external dependencies and stays light in both page themes;
- all five steps change the active node and the card;
- at 390 px the widget fits without horizontal scroll;
- the wording matches the lecture and has no long dashes.
