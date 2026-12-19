# Figure brief: fig-10-ipv6-format

Восемь кнопок соответствуют восьми группам адреса IPv6. Нажатие на группу показывает её полную запись, результат сокращения, двоичное значение и правило, по которому получена сокращённая форма.

- **Course / chapter / position:** ОП.11 · Ch 11 · Fig 1 of the chapter
- **Size:** Widget (one address, eight states)
- **Reader:** has read the address structure and the two compression rules. They still omit internal zeros, compress more than one zero run, or lose the count of eight groups.

## The idea it must make obvious

Сокращение IPv6 работает по строгим правилам: опускают только ведущие нули внутри каждой группы, а одну непрерывную последовательность нулевых групп заменяют одним `::`. Группы, которые не попали в пропуск и не имеют ведущих нулей, остаются без изменений; восстановленный адрес всегда содержит восемь групп по 16 бит.

## Truth (the model)

- states: g1 `2001`, g2 `0db8`, g3 `0000`, g4 `0000`, g5 `0000`, g6 `ff00`, g7 `0042`, g8 `8329`.
- full address: `2001:0db8:0000:0000:0000:ff00:0042:8329`.
- compressed address: `2001:db8::ff00:42:8329`.
- group 2 shortens to `db8` by dropping a leading zero.
- groups 3, 4 and 5 form one zero run replaced by `::`.
- group 6 stays `ff00`; trailing zeros are not dropped.
- group 7 shortens to `42`.
- each group is 16 bits, eight groups are 128 bits.

## Interaction

- **Pointer and keyboard:** eight buttons in a group; each has `aria-pressed`, the card is an `aria-live` region, focus ring stays visible.
- **Readout:** group number, full value, shortened value, binary value and rule change together.
- **Reduced motion:** no animation, so the widget works the same with `prefers-reduced-motion`.

## Card text

- **Title:** Нажимайте группу: карточка показывает значение и правило сокращения
- **Rows:** Полная запись · После сокращения · Двоичное значение · Правило
- **States:** 2001 · 0db8 · 0000 · 0000 · 0000 · ff00 · 0042 · 8329

## How the chapter uses it

Before: "После сокращения адрес принимает вид `2001:db8::ff00:42:8329`." After: "Карточка показывает, почему `ff00` не превращается в `ff`, а три нулевые группы исчезают одним пропуском."

## Done when

- the HTML opens without external dependencies and stays light in both page themes;
- all eight buttons change the card and the keyboard focus remains visible;
- at 390 px the group buttons wrap in four columns and there is no horizontal scroll;
- the wording matches the lecture and has no long dashes.
