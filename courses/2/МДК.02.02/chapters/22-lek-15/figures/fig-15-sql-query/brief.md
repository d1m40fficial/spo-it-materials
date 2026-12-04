# Figure brief: fig-15-sql-query

SQL-запрос по шагам: FROM, JOIN, WHERE, GROUP BY, SELECT.

- **Course / chapter / position:** МДК.02.02 · Лекция 15 · Fig 2
- **Reader:** читает раздел о чтении запроса.

## The idea it must make obvious
Запрос выполняется не сверху вниз по тексту. Сначала таблицы и соединение, затем фильтр, группировка и вывод.

## Truth
- FROM users, orders;
- JOIN по user_id;
- WHERE total > 500;
- GROUP BY name;
- SELECT name, SUM(total).

## Interaction
- Кнопки шагов.
- Readout: шаг и подсказка.

## Card text
- **Fig:** Fig 2
- **Title:** SQL по шагам
- **Hint:** Пройдите шаги запроса
- **Caption:** Порядок выполнения помогает читать запрос: таблицы, соединение, фильтр, группировка, вывод.
