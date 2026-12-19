# Figure brief: fig-08-ipv4-structure

Четыре кнопки выбирают октет адреса 192.168.1.10, а карточка показывает двоичную запись, сумму весов, номер битов и роль октета при маске /24.

- **Course / chapter / position:** ОП.11 · Ch 8 · Fig 1 of the chapter
- **Size:** Widget (one address, four octet states)
- **Reader:** has just met the dotted decimal form of IPv4 and knows that an octet has eight bits. They still read the dotted number as four independent decimals and do not see the weights behind it.

## The idea it must make obvious

Каждый октет это самостоятельное восьмибитное число с весами 128, 64, 32, 16, 8, 4, 2 и 1. Десятичная запись 192, 168, 1, 10 однозначно переводится в двоичную, а при маске /24 первые три октета относятся к сети, последний к узлу.

## Truth (the model)

- address: 192.168.1.10, mask /24 (255.255.255.0)
- octet 1: bits 31-24, 11000000, weights 128 + 64 = 192, network part
- octet 2: bits 23-16, 10101000, weights 128 + 32 + 8 = 168, network part
- octet 3: bits 15-8, 00000001, weight 1, network part
- octet 4: bits 7-0, 00001010, weights 8 + 2 = 10, host part
- one octet holds 0 to 255, 256 values in total
- opening state is octet 1 (192)

## Interaction

- **Pointer and keyboard:** four buttons in a group; each button has `aria-pressed`, the card is an `aria-live` region, focus ring stays visible.
- **Readout:** number, decimal value, bit range, binary string, weight sum, role in the network and the eight bit cells change together.
- **Highlight:** the active octet is highlighted in the full binary line and in the bit strip.
- **Reduced motion:** no animation, so the widget works the same with `prefers-reduced-motion`.

## Card text

- **Title:** Адрес 192.168.1.10: октеты и биты
- **Hint:** Нажимайте октет: карточка показывает двоичную запись и значение.
- **States:** октет 1 · октет 2 · октет 3 · октет 4
- **Rows:** Двоичная запись · Сумма весов · Роль при маске /24 · Диапазон октета

## How the chapter uses it

Before: the chapter explains that an IPv4 address is 32 bits written as four decimal octets and gives the binary weights. After: the chapter says that the address alone does not mark the network boundary and introduces the subnet mask.

## Done when

- the HTML opens without external dependencies and stays light in both page themes;
- all four buttons change the card and the keyboard focus remains visible;
- at 390 px the octet buttons and bit strip fit without horizontal scroll;
- the wording matches the lecture and has no long dashes.
