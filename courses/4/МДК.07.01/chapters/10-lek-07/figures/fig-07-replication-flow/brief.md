# Figure brief: fig-07-replication-flow

Шесть шагов листают путь события, а карточка показывает роль потока или журнала, место проверки и типичный сбой.

- **Course / chapter / position:** МДК.07.01 · Лекция 7 · Fig 1 of the chapter
- **Size:** Widget (six states, two navigation buttons and a progress track)
- **Reader:** знает, что source пишет журнал, а реплика его повторяет. Путает поток отдачи, поток ввода и поток применения и не понимает, где именно смотреть сбой.

## The idea it must make obvious

Путь события это цепочка из трёх потоков и двух журналов, и каждый участок ломается по своей причине. Сбой на источнике не виден на реплике как ошибка применения, а сбой применения не мешает потоку ввода забирать журнал. Поэтому диагностика начинается с вопроса, на каком участке цепочки остановилось событие, а не с общей фразы «реплика не работает».

## Truth (the model)

- states: запись на source; поток отдачи; приём событий; relay log; применение; чтение с реплики.
- order: строго по направлению события, от фиксации транзакции до запроса пользователя.
- each state names: роль (поток или журнал), что происходит, где видно, что ломается.
- concrete checks: SHOW BINARY LOG STATUS и Binlog Dump в списке процессов; Replica_IO_Running, Replica_SQL_Running, Last_IO_Error, Last_SQL_Error; replication_applier_status_by_worker; размер relay log; Seconds_Behind_Source и разница GTID.
- the opening state is запись на source, because the lecture starts from фиксацию транзакции.

## Interaction

- **Pointer and keyboard:** two buttons «Шаг назад» и «Шаг вперёд», обе обычные кнопки, поэтому Enter и пробел работают. Крайние шаги отключают соответствующую кнопку.
- **Readout:** номер, название, бейдж, роль, действие, место проверки и типичный сбой меняются вместе; карточка объявлена как `aria-live`.
- **Progress:** полоса из шести делений показывает пройденный путь, а подпись «шаг N из 6» дублирует её текстом.
- **Reduced motion:** анимации нет, состояния меняются сразу.
- **Sizes:** при 390 px строки карточки складываются в одну колонку, подпись шага переносится, горизонтальной прокрутки нет.

## Card text

- **Title:** Путь события от записи до чтения
- **Hint:** Кнопки листают путь события. На каждом шаге карточка называет поток или журнал, место проверки и типичный сбой.
- **States:** Запись на source · Поток отдачи · Приём событий · Relay log · Применение · Чтение с реплики
- **Rows:** Роль · Что происходит · Где видно · Что ломается

## How the chapter uses it

Before: "Репликация MySQL устроена как пересылка журнала: source пишет binary log, реплика забирает его в relay log и применяет у себя." After: "Карточка показывает, что у каждого участка свой поток и своё поле статуса, поэтому диагноз начинается с поиска места остановки."

## Done when

- the HTML opens without external dependencies and stays light in both page themes;
- both buttons work, disabled states are correct and the card changes at every step;
- at 390 px there is no horizontal scroll;
- the wording matches the lecture and has no long dashes.
