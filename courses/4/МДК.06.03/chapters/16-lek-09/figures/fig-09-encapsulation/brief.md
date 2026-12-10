# Figure brief: fig-09-encapsulation

Семь уровней модели: нажатие на уровень показывает его заголовок, устройство и единицу данных.

- **Course / chapter / position:** УФИС, МДК.06.03 · Ch 16 (лекция 9) · Fig 1 of the chapter
- **Size:** Widget, about 45 parts
- **Reader:** знает, что данные идут по сети, но смешивает уровень, протокол, заголовок и устройство; не помнит, где появляются порты, адреса и MAC.

## The idea it must make obvious

Заголовок появляется не сразу: каждый уровень добавляет свои поля, и по этим полям работают разные устройства. Длина растёт сверху вниз: 1200 байт данных, 1220 с TCP, 1240 с IP, 1258 с Ethernet и FCS.

## Truth (the model)

- **Payload:** 1200 B.
- **TCP:** header 20 B, ports `51514 → 443`; segment 1220 B.
- **IPv4:** header 20 B, `192.168.1.10 → 10.0.0.9`, TTL 64; packet 1240 B.
- **Ethernet II:** header 14 B (MAC 6 + 6, type 2) and FCS 4 B; frame 1258 B.
- **Bits:** 1258 × 8 = 10064.
- **Field sums:** TCP 2+2+4+4+2+2+2+2 = 20; IPv4 1+1+2+2+2+1+1+2+4+4 = 20; Ethernet 6+6+2 = 14.
- **Devices:** L4 firewall and balancer, L3 router, L2 switch and access point, L1 cable and repeater.
- **Caveat:** TLS fields are named on L6 but are not added to the frame arithmetic, so the numbers match `fig-09-network`.

## Interaction

- Click one of the seven level buttons. The card shows the level, protocol and PDU, the header fields, the device, the data unit, what the level adds and the running size.
- The size bar keeps the payload lit and highlights the header the level adds; other headers dim.
- Keyboard: each level is a native button, so Tab and Enter work. No drag, no timers.

## Card text

- **Fig:** Fig 1
- **Title:** Семь конвертов
- **Hint:** `нажмите уровень`
- **Caption:** Нажмите уровень: карточка показывает его заголовок, устройство и единицу данных. Сумма служебных полей 20 + 20 + 14 + 4 = 58 байт превращает 1200 байт данных в кадр 1258 байт.

## How the chapter uses it

The OSI section says that the level is a contract, and the figure turns the table into a card per level. The encapsulation section repeats the four sizes and the idea that headers are added, not converted. The path section then uses `fig-09-network` for TTL and MAC changes, so the two figures split the work: this one explains the envelope, the other explains the route.

## Done when

- The page opens from `file://` with no console errors, in light and dark site themes.
- At 390 px the layout is one column and there is no horizontal scroll.
- All seven levels open, the running size matches the table above, and the bar sums to 100 percent.
