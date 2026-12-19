# Figure brief: fig-07-ip-header

Клик по любому полю заголовка IPv4 подсвечивает его в схеме, а карточка показывает название, размер, назначение и пример.

- **Course / chapter / position:** ОП.11 · Ch 7 · Fig 1 of the chapter
- **Size:** Widget (one header diagram, twelve clickable fields)
- **Reader:** has met frames and MAC addresses and knows that the network layer works with IP addresses. They still think the IPv4 header has a fixed set of equal fields and do not connect a field with its size in bits.

## The idea it must make obvious

Заголовок IPv4 состоит из 20 обязательных байт, разбитых на поля разной ширины. Ширина поля определяет, какие значения оно может хранить: TTL и протокол занимают по байту, адрес отправителя и получателя по 32 бита. Поля фрагментации работают только вместе: идентификатор, флаги и смещение.

## Truth (the model)

- states: version, ihl, dscp, length, id, flags, offset, ttl, protocol, checksum, src, dst, options.
- rule: each field has a size and a purpose; the card shows both.
- concrete values: version 4 bits, IHL 4 bits, DSCP/ECN 8 bits, total length 16 bits, identification 16 bits, flags 3 bits, fragment offset 13 bits, TTL 8 bits, protocol 8 bits, header checksum 16 bits, source 32 bits, destination 32 bits, options 0-40 bytes.
- protocol numbers in the example: ICMP 1, TCP 6, UDP 17.
- the opening state is version.

## Interaction

- **Pointer and keyboard:** every field is a native button with `aria-pressed`; the card is an `aria-live` region; focus ring stays visible.
- **Readout:** field title, size badge, purpose and example change together; the active field is highlighted.
- **Reduced motion:** no animation, so the widget works the same with `prefers-reduced-motion`.

## Card text

- **Title:** Поля заголовка IPv4
- **Hint:** Нажимайте поле заголовка: карточка показывает назначение и размер.
- **States:** version, ihl, dscp, length, id, flags, offset, ttl, protocol, checksum, src, dst, options
- **Rows:** Назначение · Пример

## How the chapter uses it

Before: "Поля заголовка выровнены по 32-битным строкам." After: "Версия нужна, чтобы устройства понимали формат, длина заголовка позволяет найти данные, а TTL уменьшается на каждом маршрутизаторе."

## Done when

- the HTML opens without external dependencies and stays light in both page themes;
- every field button changes the card and keeps keyboard focus visible;
- at 390 px the header rows fit without horizontal scroll;
- the wording matches the lecture and has no long dashes.
