# Figure brief: fig-08-address-classes

Пять кнопок переключают классы IPv4-адресов, а карточка показывает диапазон первого октета, маску по умолчанию, назначение и пример.

- **Course / chapter / position:** ОП.11 · Ch 8 · Fig 2 of the chapter
- **Size:** Widget (one comparison, five states)
- **Reader:** has met the subnet mask and the network and host parts. They still expect the class of an address to determine its current mask and do not know which ranges are reserved or multicast.

## The idea it must make obvious

Класс адреса определяется первыми битами и исторически задавал маску по умолчанию. Классы A, B и C выдавали индивидуальные адреса сетям разного размера, класс D служил для групповой рассылки, а класс E остался резервом. Современная адресация использует явный префикс CIDR.

## Truth (the model)

- class A: first octet 1-126, range 1.0.0.0 to 126.255.255.255, mask 255.0.0.0 (/8), 16 777 214 host addresses per block, first bit 0
- class B: first octet 128-191, range 128.0.0.0 to 191.255.255.255, mask 255.255.0.0 (/16), 65 534 host addresses per block, first bits 10
- class C: first octet 192-223, range 192.0.0.0 to 223.255.255.255, mask 255.255.255.0 (/24), 254 host addresses per block, first bits 110
- class D: first octet 224-239, range 224.0.0.0 to 239.255.255.255, multicast, no mask, example 224.0.0.1, first bits 1110
- class E: first octet 240-255, range 240.0.0.0 to 255.255.255.255, reserved, no mask, example 255.255.255.255, first bits 1111
- 127.0.0.1 is loopback and is not a class A host address
- opening state is class A

## Interaction

- **Pointer and keyboard:** five buttons in a group; each button has `aria-pressed`, the card is an `aria-live` region, focus ring stays visible.
- **Readout:** number, name, badge, first octet range, full address range, default mask, purpose, example and bit sign change together.
- **Reduced motion:** no animation, so the widget works the same with `prefers-reduced-motion`.

## Card text

- **Title:** Классы адресов: диапазон, маска и назначение
- **Hint:** Выбирайте класс: карточка показывает диапазон, маску и пример.
- **States:** Класс A · Класс B · Класс C · Класс D · Класс E
- **Rows:** Первый октет · Диапазон · Маска по умолчанию · Назначение · Пример · Признак

## How the chapter uses it

Before: the chapter describes the five historical classes and their default masks. After: the chapter explains why the class model wasted addresses and how CIDR replaced it with an explicit prefix.

## Done when

- the HTML opens without external dependencies and stays light in both page themes;
- all five buttons change the card and the keyboard focus remains visible;
- at 390 px the rows stack and there is no horizontal scroll;
- the wording matches the lecture and has no long dashes.
