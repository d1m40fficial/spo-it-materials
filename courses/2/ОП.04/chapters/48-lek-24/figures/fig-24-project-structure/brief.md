# Figure brief: fig-24-project-structure

Кликабельная карта учебного проекта: дерево файлов и карточка модуля с назначением, зависимостями и правилом слоя.

- **Course / chapter / position:** ОП.04, лекция 24, Fig 2
- **Size:** Visualise, интерактивный HTML
- **Reader:** Читает лекцию о структуре проекта, модулях и импортах.

## The idea it must make obvious
Проект делится на слои: точка входа main.py связывает настройки config.py, чтение app/readers.py, расчёт app/metrics.py и вывод app/report.py. Расчёт зависит только от переданных данных, тест проверяет metrics.py без чтения файла, а данные catalog.json читает только readers.py.

## Truth (files and dependencies)
| Файл | Слой | Назначение | Зависимости | Кто использует |
|---|---|---|---|---|
| main.py | точка входа | собирает настройки, чтение, расчёт и вывод | config.py, app.readers, app.metrics, app.report | запуск программы |
| config.py | настройки | путь к каталогу, валюта, лимит | os, dataclasses | main.py |
| app/__init__.py | граница пакета | отмечает app как пакет | нет | импорт app.* |
| app/readers.py | чтение данных | открывает JSON и проверяет список | json, data/catalog.json | main.py |
| app/metrics.py | чистая логика | item_value и total_value | нет | main.py, tests/test_metrics.py |
| app/report.py | вывод | format_report(value, settings) | нет | main.py |
| data/catalog.json | данные | товары, цена, количество | нет | app/readers.py |
| tests/test_metrics.py | проверка | проверяет total_value без файла | unittest, app.metrics | запуск тестов |

Числа примера: каталог из кабеля (640 * 3 = 1920) и разъёма (120 * 10 = 1200) даёт итог 3120.

## Interaction
- Кнопки файлов в дереве кликабельны, выбранный файл подсвечен.
- Карточка справа показывает путь, слой, назначение, зависимости, кто использует и правило слоя.
- Начальный выбор: main.py, чтобы сразу показать связи точки входа.

## Card text
- **Fig:** Fig 2
- **Title:** Структура проекта
- **Hint:** Нажимайте модуль: карточка показывает назначение и зависимости.
- **Caption:** Нажимайте модуль: карточка показывает назначение и зависимости.
