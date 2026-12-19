# Figure brief: fig-26-tools

Переключатель инструментов диагностики: шесть кнопок (Ping, Traceroute, DNS, Порты, HTTP, Журналы). Карточка показывает назначение, пример команды в учебной VM или на клиенте, что показывает инструмент и его границу.

- **Course / chapter / position:** ОП.11 · Лекция 26 «Диагностика сети» · Fig 2 of the chapter
- **Size:** Widget (одно сравнение, шесть состояний)
- **Reader:** знает, что проверки идут по цепочке от канала к приложению, но ещё путает, какой командой проверяется имя, порт и приложение.

## The idea it must make obvious

Инструмент выбирают по вопросу, а не по привычке. Ping отвечает за ICMP-доступность, traceroute за путь, nslookup и dig за имена, ss и netstat за сокеты, curl за HTTP-ответ, журналы и захват за причины, которых не видно в состоянии интерфейса. У каждого инструмента есть граница: успешный ping не доказывает работу порта, а nslookup не гарантирует доступность службы. Ответ «недоступен» может означать запрет ICMP, а не физическую аварию.

## Interaction

- **Pointer:** нажатие на кнопку инструмента меняет карточку.
- **Keyboard:** кнопки доступны с клавиатуры, состояние передаётся через `aria-pressed`; карточка является `aria-live` регионом.
- **Readout:** заголовок, бейдж, назначение, пример, что показывает и граница меняются вместе.

## Card text

- **Title:** Инструмент выбирают по вопросу
- **Hint:** Выбирайте инструмент: карточка показывает назначение, пример команды в учебной VM или на клиенте и что он показывает.
- **States:** Ping · Traceroute · DNS · Порты · HTTP · Журналы
- **Rows:** Назначение · Пример · Что показывает · Граница

## How the chapter uses it

Before: разбор DNS, портов, служб и приложения на примерах учебной сети. After: «Инструмент выбирают по вопросу, а результат сверяют с другими шагами цепочки» и переход к журналам, статистике и захвату трафика.

## Done when

- both HTML files open without JS errors and need no external dependencies;
- the figure stays light when the page theme is dark;
- all six buttons change the card and keep the keyboard focus visible;
- at 390 px the buttons fold into two columns, rows stack and there is no horizontal scroll;
- the wording matches the lecture, commands are marked for the training VM or client, and there are no long dashes.
