# fig-06-hardware-map

**Figure.** Fig 2 in the lecture “Аппаратное обеспечение информационной системы”.

**One idea.** Hardware is a small set of resources, not a list of devices. A click on
a resource shows what characterises it, what typically limits it and how to check
that limit under load.

**Object.** A light HTML widget 680 px wide: a title, five resource buttons in one
row and a card underneath. The buttons are `Процессор`, `Память`, `Диск`, `Сеть`,
`Питание`. Each button shows the resource name and its headline number. The card
holds the resource name, three characteristic rows, a highlighted typical
bottleneck and a check method.

**Truth.** The numbers match `fig-06-hardware/model.mjs` and the chapter.

- Processor: 2 sockets by 8 cores, 16 cores per server, 2.4 GHz base, turbo to
  3.4 GHz, 24 MB L3, TDP 120 W.
- Memory: 8 modules by 16 GB, 128 GB, 4 channels, ECC, about 100 GB/s.
- Disk: shelf of 12 disks by 2 TB in RAID 6 (20 TB usable), 2 local disks by 1 TB
  per server (4 TB), 24 TB in the rack, HDD about 150 IOPS at 5 to 10 ms.
- Network: 24 ports at 10 Gbit/s, 4 uplinks, oversubscription 6 to 1, 0.1 to
  0.5 ms in the local network.
- Power: UPS 6 kVA / 5.4 kW, load 1.59 kW (29 percent), about 30 minutes of
  autonomy.
- The disk headline says 24 TB because it counts the shelf and both servers.

**Interaction.** Click a button or use `Tab` and arrow keys. The selected button
gets a blue border and `aria-selected="true"`; the card updates through
`aria-live="polite"`. The layout switches to two columns below 540 px so labels
stay readable at 390 px.

**Composition.** Light palette only: paper `#fbfbfa`, white surfaces, ink `#1f1f22`,
muted `#63636a`, border `#d8d8d3`, accent `#3e63dd`, warning `#c2410c`. No external
fonts, scripts or images. The card has a fixed minimum height so the frame does not
jump when the text changes.

**Caption.** “Карта ресурсов: процессор, память, диск, сеть и питание. Карточка
показывает характеристики учебной стойки, типичное узкое место и способ проверки.”
