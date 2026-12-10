# fig-06-bottleneck

**Figure.** Fig 3 in the lecture “Аппаратное обеспечение информационной системы”.

**One idea.** Load makes different resources hit their limit. A slider raises the
load, four bars show utilisation and the card names the resource closest to the
limit, how to verify it and what would relieve it.

**Object.** A light HTML widget 680 px wide: a title, three profile buttons, a load
slider from 10 to 120, four utilisation bars (processor, memory, disk, network) and
a result card. The card carries a tag, the resource name, the profile and load,
the check method and the remedy.

**Model.** Utilisation is a share of the design capacity in percent. The functions
are illustrative and live in the script:

- Database: CPU `0.50 L`, memory `0.55 L + max(0, L - 70) * 1.30`, disk `1.05 L`,
  network `0.35 L`. At load 40 the disk leads (42 percent); near load 120 memory
  overtakes it (131 percent).
- File server: CPU `0.20 L`, memory `0.40 L`, disk `0.85 L`, network `0.95 L`.
  The network leads at every load; at 120 it reaches 114 percent.
- Web application: CPU `0.95 L`, memory `0.55 L`, disk `0.40 L`, network
  `0.55 L`. The processor leads; at 120 it reaches 114 percent.
- Above 100 percent the bar turns dark orange and the card says `Узкое место`;
  between 80 and 100 it turns amber and the card says `Ближе всего к пределу`.
- The profile buttons change only the coefficients, not the load.

**Interaction.** Move the slider with the pointer or arrow keys; the label reads
`40 из 120`, the bars and the card update on every input. Profile buttons set
`aria-pressed` and redraw. The card is an `aria-live="polite"` region. Values are
rounded to whole percent.

**Composition.** Light palette only: paper `#fbfbfa`, white surfaces, ink `#1f1f22`,
muted `#63636a`, border `#d8d8d3`, neutral bar `#8a8a92`, warning `#c98a12`,
overload `#c2410c`, accent `#3e63dd`. Bars have a fixed track so rows do not shift.
At 390 px the label column narrows and the slider wraps under its caption.

**Caption.** “Ползунок нагрузки: при росте числа пользователей первым упирается
ресурс с наименьшим запасом. Карточка называет узкое место и способ проверки.”
