# Figure brief: fig-04-classify-map

Карта классов: выбранный класс показывает пример системы и то, что он меняет в требованиях.

- **Course / chapter / position:** УФИС · Ch 7 (Лекция 4) · Fig 3 of the chapter
- **Size:** Widget (6 trait bands, 20 class, one detail card)
- **Reader:** knows the six traits and their values; now needs to connect a class choice to concrete requirements, not just to a label.

## The idea it must make obvious

A class is not a stamp in a catalogue. Each coordinate pulls specific requirements: response time, roles, replication, audit, fail-safe behaviour. The same system changes its requirement set when one coordinate changes.

## Truth (the model)

Six bands, each with its class values. Every value carries an example and a consequence:

| Band | Class | Example | What it changes |
|---|---|---|---|
| Сфера | финансы | банковская АБС | транзакции, аудит, банковская тайна, сверка |
| Сфера | образование | электронный журнал | роли, история оценок, персональные данные |
| Сфера | промышленность | диспетчеризация цеха | датчики, время реакции, резервирование |
| Сфера | торговля | интернет-магазин | каталог, заказы, оплата, фискальные чеки |
| Автоматизация | ручная | бумажный журнал | решение и действие за человеком |
| Автоматизация | автоматизированная | журнал с оценкой | интерфейс, права, подтверждение, журнал |
| Автоматизация | автоматическая | насос по датчику | безопасный отказ, ручной перехват, датчики |
| Обработка | поисковая | каталог библиотеки | индекс, релевантность, фильтры, ответ |
| Обработка | обработка данных | расчёт зарплаты | целостность, сверка, повторный запуск |
| Обработка | управляющая | диспетчеризация | цикл управления, задержка, отказ |
| Обработка | экспертная | подбор по правилам | объяснение, проверка правил, границы |
| Масштаб | локальная | учёт отдела | одно место, простая копия |
| Масштаб | корпоративная | ERP | справочники, роли, централизованный вход |
| Масштаб | распределённая | филиалы в трёх городах | репликация, конфликты, обрыв канала |
| Архитектура | файл-серверная | учёт на пять человек | блокировки файлов, локальная сеть |
| Архитектура | клиент-серверная | бухгалтерия | сервер базы, драйверы, права СУБД |
| Архитектура | трёхзвенная | журнал через браузер | сервер приложений, тонкий клиент |
| Режим | пакетная | ночной пересчёт | окно, идемпотентность, перезапуск |
| Режим | оперативная | справка | время ответа, сессии, пик |
| Режим | реального времени | управление насосом | дедлайн, сторожевой таймер, резерв |

Rule: exactly one class is selected at a time. The detail card always shows two lines: «Пример» and «Что меняет». No value is marked better or worse; the card describes consequences, not a rating.

## The object

A wall map of six horizontal bands, each labelled at the left and carrying a row of small class plates. The selected plate is green with an accent border; the rest stay paper-white. Below the map a note card repeats the selected class, gives one recognizable system and lists the requirement shifts.

- **What changes:** clicking a plate moves the selection and rewrites the note card.
- **Mapping:** band = trait; plate = class value; note card = example plus requirement consequences; green plate = current coordinate.
- **The one lit part:** the selected plate and the left rule of the detail card.

## Interaction

- **Pointer:** click any plate to select it.
- **Keyboard:** every plate is a native button; Tab and Enter work.
- **Default:** the first class of the first band is selected, so the card is never empty.
- **Mobile:** below 460 px each band stacks its label above the plates; the page must not scroll sideways.

## Card text

- **Fig:** Fig 3
- **Title:** Карта классов
- **Hint:** `нажмите класс → пример и требования`
- **Caption:** Одна координата меняет не название системы, а набор требований: время ответа, роли, репликацию, аудит или поведение при отказе.

## How the chapter uses it

The paragraph before: «Класс удобно записывать вектором из шести координат. Но вектор нужен не сам по себе: каждая координата тянет за собой требования». The paragraph after: «Щёлкните по классу и посмотрите, что он меняет. Одна и та же система с другой координатой получает другой набор проверок». The test asks what the class vector is, so the map must visibly connect coordinates to consequences.

## Done when

- The file opens standalone, with no external requests.
- All 20 classes are clickable and every click rewrites both lines of the detail card.
- At 390 px there is no horizontal scrolling and labels stay readable.
- The widget stays light on a dark page.
