# Figure brief: fig-09-subnet

Ползунок префикса пересчитывает адрес сети, широковещательный адрес и число хостов для адреса 192.168.1.10.

- **Course / chapter / position:** УФИС, МДК.06.03 · Ch 16 (лекция 9) · Fig 2 of the chapter
- **Size:** Widget, about 35 parts
- **Reader:** видел запись `192.168.1.10/24`, но не понимает, откуда берутся адрес сети, широковещательный адрес и почему хостов 254, а не 256.

## The idea it must make obvious

Префикс это число старших бит, которые принадлежат сети. Остальные биты задают номер узла. Адрес сети и широковещательный адрес нельзя назначить хосту, поэтому при 8 битах узлов остаётся 254 хоста, а не 256.

## Truth (the model)

- **Base address:** `192.168.1.10`, 32-bit integer `3232235786`.
- **Range:** prefix 8 to 32, default 24.
- **Mask:** `p = 0 ? 0 : (0xFFFFFFFF << (32 - p)) >>> 0`; network is `base & mask`; broadcast is `network + 2^(32-p) - 1`.
- **Hosts:** `2^(32-p) - 2` for p <= 30, `0` for 31 and 32; total addresses `2^(32-p)`.
- **Checks:** `/24` gives network `192.168.1.0`, broadcast `192.168.1.255`, hosts `254`, range `.1` to `.254`. `/26` gives `192.168.1.0`, `192.168.1.63`, `62`. `/30` gives `192.168.1.8`, `192.168.1.11`, `2`. `/31` gives `192.168.1.10`, `192.168.1.11`, `0` with the RFC 3021 note. `/32` gives one address.
- **Constraint:** the address is fixed; only the prefix changes.

## Interaction

- Drag the slider or use arrow keys on it. The output, bit bar, mask, network, broadcast, host count, range and total update together.
- The bit bar shows the network share against the host share and their bit counts.
- The explanation changes by prefix: large block, /24, smaller subnets, /30, /31, /32.
- No timers, no animation beyond a short width transition.

## Card text

- **Fig:** Fig 2
- **Title:** Где кончается сеть
- **Hint:** `двигайте префикс`
- **Caption:** Меняйте префикс: карточка показывает адрес сети, широковещательный адрес и число хостов. Для 192.168.1.10/24 это 192.168.1.0, 192.168.1.255 и 254 хоста.

## How the chapter uses it

The subnet section writes the /24 arithmetic once in text, then the figure lets the reader move the boundary and see that network and broadcast addresses change while the host address stays the same. The text names the /26 example (62 hosts) and the /30 example (2 hosts) so the reader can check them on the slider.

## Done when

- `/24`, `/26`, `/30`, `/31` and `/32` produce the values listed above.
- There is no horizontal scroll at 390 px; the three counters stack.
- The page opens from `file://` with no console errors in light and dark site themes.
