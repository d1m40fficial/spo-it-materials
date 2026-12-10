# Figure brief: fig-04-classify

Переключатель признаков: выбранный признак раскрывает свои значения и примеры систем, а выбранные значения складываются в набор координат.

- **Course / chapter / position:** УФИС · Ch 7 (Лекция 4) · Fig 2 of the chapter
- **Size:** Widget (one interaction, 6 traits, 20 value)
- **Reader:** already saw that one system gets several classes at once; now needs to see the values inside each trait and attach an example to every value.

## The idea it must make obvious

A trait is a question with a closed set of observable values, and each value has a recognizable system behind it. Picking one value per trait builds a class vector, but picking values is not the same as describing requirements.

## Truth (the model)

Six traits, each with a question and 3 or 4 values:

1. **Сфера:** финансы, образование, промышленность, торговля.
2. **Автоматизация:** ручная, автоматизированная, автоматическая.
3. **Обработка:** информационно-поисковая, обработка данных, управляющая, экспертная.
4. **Масштаб:** локальная, корпоративная, распределённая.
5. **Архитектура:** файл-серверная, клиент-серверная, трёхзвенная.
6. **Режим:** пакетная, оперативная, реального времени.

| Trait | Value | Example |
|---|---|---|
| Сфера | финансы | банковская АБС, бухгалтерия |
| Сфера | образование | электронный журнал, библиотека |
| Сфера | промышленность | диспетчеризация цеха |
| Сфера | торговля | интернет-магазин, касса |
| Автоматизация | ручная | бумажный журнал |
| Автоматизация | автоматизированная | журнал с ручной оценкой |
| Автоматизация | автоматическая | насос по сигналу датчика |
| Обработка | информационно-поисковая | каталог библиотеки |
| Обработка | обработка данных | расчёт зарплаты, склад |
| Обработка | управляющая | диспетчеризация процесса |
| Обработка | экспертная | подбор решения по правилам |
| Масштаб | локальная | учёт отдела на одном этаже |
| Масштаб | корпоративная | ERP организации |
| Масштаб | распределённая | филиалы в трёх городах |
| Архитектура | файл-серверная | общие файлы и клиент |
| Архитектура | клиент-серверная | сервер базы и клиент |
| Архитектура | трёхзвенная | клиент, приложение, база |
| Режим | пакетная | ночной пересчёт остатков |
| Режим | оперативная | справка по запросу |
| Режим | реального времени | управление насосом |

Rule: one value per trait can be selected. Clicking the same value again clears it. The counter shows how many coordinates are collected, from 0 to 6. A full class is 6 of 6; fewer coordinates mean the description is incomplete, not that the system is simpler.

## The object

A flat panel with six pill-shaped trait switches above a paper card. The card holds the question and a short list of values; each value row carries an example on the right. Selected values get a soft green field and a thin accent border. At the bottom a monospace readout collects the chosen coordinates and counts them.

- **What changes:** the card content switches with the trait; the readout accumulates choices across traits.
- **Mapping:** pill = trait; card = the question and its value domain; row = one value; example = a recognizable system; counter = completeness of the class vector.
- **The one lit part:** the active pill and the selected value rows.

## Interaction

- **Pointer:** click a trait pill to switch the card; click a value to select or clear it.
- **Keyboard:** every pill and value is a native button, so Tab and Enter work.
- **Readout:** `Собрано координат: 3 из 6` plus a line such as `сфера: образование · автоматизация: автоматизированная · режим: оперативная`.
- **Reset:** reloading the page clears the selection.

## Card text

- **Fig:** Fig 2
- **Title:** Признаки и значения
- **Hint:** `признак → значения → пример`
- **Caption:** Шесть независимых вопросов. Внутри каждого признака свой закрытый набор значений, и у каждого значения есть узнаваемый пример.

## How the chapter uses it

The paragraph before: «У каждого признака есть вопрос, закрытый набор значений и правило отнесения. Выберите признак и посмотрите, какие значения он допускает». The paragraph after: «Набор выбранных значений и есть класс системы. Счётчик показывает, сколько координат уже заполнено». The test asks about the six traits, so the widget must expose all six and name them exactly as the lecture does.

## Done when

- The file opens standalone, with no external requests.
- At 390 px the pills wrap and value rows stack without horizontal scrolling.
- Every trait shows its question, values and examples; the counter reaches 6 of 6.
- Text stays in the light theme on a dark page.
