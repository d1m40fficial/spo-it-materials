---
title: Практика 8. Консольное приложение обслуживания
dek: "Приложение на .NET SDK 10 делает копию и обслуживание базы, пишет журнал и безопасно запускается повторно."
chapter: "Практика 8"
minutes: 90
level: СПО
glyph: П8
outcomes:
  - Писать консольное приложение с аргументами, журналом и кодами возврата
  - Создавать логическую копию базы запросами MySqlConnector
  - Запускать приложение повторно без побочных эффектов
  - Проверять результат копирования и обслуживания по журналу
---

## Цель работы

Ручное обслуживание базы держится на памяти администратора. Пока задач две, их помнят. Когда задач десять и часть выполняется ночью, забытая команда обнаруживается по отсутствию копии. Приложение переносит порядок действий в код, который можно проверить, повторить и поставить в расписание.

Цель работы: написать консольное приложение `DeanMaintenance` на .NET SDK 10, которое проверяет соединение, делает логическую копию базы, обновляет статистику и пишет журнал. Приложение принимает `--dry-run` и возвращает разные коды для успеха, ошибки и неверного аргумента. Запуск идёт из Visual Studio 2022, строка подключения хранится в профиле запуска. Вы запустите приложение дважды и докажете, что повторный запуск не портит данные.

## Оборудование и программное обеспечение

- Персональный компьютер с Windows 10, XAMPP 8.5.12 и запущенными Apache и MySQL.
- База `dean` с учебными данными и пользователь `dean_app` с паролем.
- Visual Studio 2022 Community с рабочей нагрузкой .NET desktop и .NET SDK 10.
- Пакет `MySqlConnector` из NuGet.
- phpMyAdmin для SQL-запросов и выдачи прав.
- VS Code и Проводник Windows для копий, журнала и файла профиля.
- Каталог `.../dean/maintenance` для проекта; копии и журнал появляются в папке сборки.

## Краткие теоретические сведения

**Идемпотентность** это свойство операции давать один и тот же результат при повторном выполнении. Для обслуживания это значит: второй запуск не создаёт дубли строк, не ломает копию и не меняет данные. Копия с меткой времени и `ANALYZE TABLE` идемпотентны по своей природе, а `INSERT` без ограничения уникальности и `DROP` без проверки уже нет.

**Код возврата** это число от 0 до 255, которое получает планировщик или человек. Ноль означает успех, любое другое значение означает сбой. Разные коды позволяют отличить причину: 64 это неверный аргумент, 1 это ошибка команды. Соглашение взято из `sysexits.h`, придумывать произвольные числа не нужно. В Visual Studio код завершения виден в окне Output строкой `exited with code`.

**`--dry-run`** это режим проверки: приложение печатает действия, которые выполнило бы, но ничего не меняет. Он нужен, чтобы увидеть порядок шагов и пути до первого боевого запуска.

**Журнал** это файл с отметкой времени, шагом и результатом. Он отвечает на вопрос, что именно произошло ночью, когда рядом никого нет. Журнал дописывается, поэтому строки видны и на экране, и в файле.

**Логическая копия** состоит из операторов SQL. Приложение получает список таблиц из `information_schema`, для каждой выполняет `SHOW CREATE TABLE` и `SELECT *`, затем пишет в файл `CREATE TABLE` и `INSERT`. Такой файл читается в VS Code и восстанавливается через phpMyAdmin на вкладке «Импорт». Он не требует внешних утилит и работает с теми же правами, что и обычные запросы приложения. Перед операторами файл снимает проверку внешних ключей: таблицы идут в алфавитном порядке, и дочерняя может опередить родительскую.

**Согласованность копии.** Чтение таблиц по одной не даёт снимка на один момент: между `students` и `enrollments` данные успевают измениться, и копия получается противоречивой. В учебной базе записи нет, поэтому расхождение не проявляется. В рабочей базе копию снимают в транзакции с уровнем `REPEATABLE READ` и согласованным снимком. Это ограничение нужно назвать в отчёте, а не скрывать.

**Экранирование значений.** Функция `Escape` превращает `NULL` в слово `NULL`, строку в текст в одинарных кавычках, дату в формат `yyyy-MM-dd HH:mm:ss`, двоичные данные в `0x` с шестнадцатеричным кодом. Кавычка внутри строки удваивается, иначе `INSERT` в файле оборвётся на середине значения. Для запросов с пользовательским вводом применяют параметры, а не склейку; в копии склейка нужна, потому что файл должен содержать готовые литералы.

**`ANALYZE TABLE`** пересобирает статистику распределения значений. Без свежей статистики планировщик оценивает число строк неверно и выбирает плохой план.

**Секрет в профиле запуска.** Строку подключения хранят в `Properties/launchSettings.json`. Visual Studio передаёт переменную окружения только запускаемому процессу, поэтому в `Program.cs` и в репозитории пароля нет. Профиль запуска это локальный файл разработчика, а не часть кода приложения.

## Ход работы

### Шаг 1. Создайте проект

В Visual Studio 2022 выберите «Create a new project», шаблон Console App, имя `DeanMaintenance`, папку `.../dean/maintenance` и платформу .NET 10.0. Проект создаётся с файлом `Program.cs`, остальные файлы трогать не нужно.

Откройте «Project» → «Manage NuGet Packages», вкладка Browse, найдите `MySqlConnector` и установите последнюю стабильную версию. Версия .NET видна в свойствах проекта и в списке платформ решения.

### Шаг 2. Напишите приложение

Замените содержимое `Program.cs`.

```csharp
using System.Globalization;
using System.Text;
using MySqlConnector;

string root = AppContext.BaseDirectory;
string backupDir = Path.Combine(root, "backups");
string logFile = Path.Combine(root, "logs", "dean-maintenance.log");
Directory.CreateDirectory(backupDir);
Directory.CreateDirectory(Path.GetDirectoryName(logFile)!);

void Log(string message)
{
    string line = $"{DateTime.UtcNow:yyyy-MM-ddTHH:mm:ssZ} {message}";
    Console.WriteLine(line);
    File.AppendAllText(logFile, line + Environment.NewLine, new UTF8Encoding(false));
}

int Finish(int code, string message)
{
    Log($"END {message} code={code}");
    return code;
}

foreach (string arg in args)
{
    if (arg != "--dry-run")
    {
        Console.Error.WriteLine($"Неизвестный аргумент: {arg}");
        Console.Error.WriteLine("Использование: DeanMaintenance [--dry-run]");
        return Finish(64, "неверный аргумент");
    }
}

bool dryRun = args.Contains("--dry-run");

string? connectionString = Environment.GetEnvironmentVariable("DEAN_DB_CONNECTION");
if (string.IsNullOrWhiteSpace(connectionString))
    return Finish(1, "нет строки подключения");

var csb = new MySqlConnectionStringBuilder(connectionString);
if (string.IsNullOrEmpty(csb.Password))
    return Finish(1, "нет пароля в строке подключения");

Log($"START db={csb.Database} user={csb.UserID} dry_run={dryRun}");

string Escape(object? value) => value switch
{
    null => "NULL",
    DBNull => "NULL",
    string s => "'" + s.Replace("\\", "\\\\").Replace("'", "''") + "'",
    DateTime dt => "'" + dt.ToString("yyyy-MM-dd HH:mm:ss", CultureInfo.InvariantCulture) + "'",
    bool flag => flag ? "1" : "0",
    byte[] bytes => "0x" + Convert.ToHexString(bytes),
    IFormattable formattable => formattable.ToString(null, CultureInfo.InvariantCulture)!,
    _ => "'" + value.ToString()!.Replace("'", "''") + "'"
};

try
{
    await using var connection = new MySqlConnection(csb.ConnectionString);
    await connection.OpenAsync();
    await using (var command = new MySqlCommand("SELECT 1", connection))
    {
        await command.ExecuteScalarAsync();
    }
    Log("CHECK подключение выполнено");

    var tables = new List<string>();
    await using (var command = new MySqlCommand(
        "SELECT table_name FROM information_schema.tables " +
        "WHERE table_schema = DATABASE() AND table_type = 'BASE TABLE' " +
        "ORDER BY table_name", connection))
    await using (var reader = await command.ExecuteReaderAsync())
    {
        while (await reader.ReadAsync())
            tables.Add(reader.GetString(0));
    }

    string stamp = DateTime.UtcNow.ToString("yyyyMMddTHHmmssZ", CultureInfo.InvariantCulture);
    string dumpFile = Path.Combine(backupDir, $"dean_{stamp}.sql");

    if (dryRun)
    {
        Log($"DRY-RUN файл {dumpFile}");
        Log($"DRY-RUN таблицы {string.Join(", ", tables)}");
        Log($"DRY-RUN ANALYZE TABLE {string.Join(", ", tables)}");
        return Finish(0, "dry-run");
    }

    var script = new StringBuilder();
    script.AppendLine("-- DeanMaintenance backup");
    script.AppendLine($"-- {DateTime.UtcNow:yyyy-MM-ddTHH:mm:ssZ}");
    script.AppendLine("SET NAMES utf8mb4;");
    script.AppendLine("SET FOREIGN_KEY_CHECKS = 0;");
    script.AppendLine();

    foreach (string table in tables)
    {
        string quoted = "`" + table.Replace("`", "``") + "`";

        await using (var command = new MySqlCommand($"SHOW CREATE TABLE {quoted}", connection))
        await using (var reader = await command.ExecuteReaderAsync())
        {
            await reader.ReadAsync();
            script.AppendLine(reader.GetString(1) + ";");
            script.AppendLine();
        }

        await using (var command = new MySqlCommand($"SELECT * FROM {quoted}", connection))
        await using (var reader = await command.ExecuteReaderAsync())
        {
            var columns = Enumerable.Range(0, reader.FieldCount).Select(reader.GetName).ToList();
            string columnList = string.Join(", ", columns.Select(name => "`" + name + "`"));

            while (await reader.ReadAsync())
            {
                var values = Enumerable.Range(0, reader.FieldCount)
                                       .Select(i => Escape(reader.GetValue(i)));
                script.AppendLine(
                    $"INSERT INTO {quoted} ({columnList}) VALUES ({string.Join(", ", values)});");
            }
        }

        script.AppendLine();
    }

    script.AppendLine("SET FOREIGN_KEY_CHECKS = 1;");
    File.WriteAllText(dumpFile, script.ToString(), new UTF8Encoding(false));

    var info = new FileInfo(dumpFile);
    if (!info.Exists || info.Length < 1024)
        return Finish(1, "файл копии пуст или слишком мал");
    Log($"CHECK копия {info.Length} байт, таблиц {tables.Count}");

    foreach (string table in tables)
    {
        string quoted = "`" + table.Replace("`", "``") + "`";
        await using (var command = new MySqlCommand($"ANALYZE TABLE {quoted}", connection))
        await using (var reader = await command.ExecuteReaderAsync())
        {
            while (await reader.ReadAsync())
                Log($"CHECK {reader.GetString(0)} {reader.GetString(2)}");
        }
    }

    await using (var command = new MySqlCommand(
        "SELECT (SELECT COUNT(*) FROM students), (SELECT COUNT(*) FROM enrollments)", connection))
    await using (var reader = await command.ExecuteReaderAsync())
    {
        await reader.ReadAsync();
        Log($"CHECK students={reader.GetInt64(0)} enrollments={reader.GetInt64(1)}");
    }

    return Finish(0, "готово");
}
catch (MySqlException ex)
{
    return Finish(1, $"ошибка MySQL {ex.Number}: {ex.Message}");
}
catch (Exception ex)
{
    return Finish(1, $"{ex.GetType().Name}: {ex.Message}");
}
```

Соберите решение через «Build» → «Build Solution». В окне Error List ошибок быть не должно, в окне Output последняя строка `Build succeeded`.

Приложите скриншот текста `Program.cs` и успешной сборки. Скриншот шапки отчёта не нужен: доказательство это код и результат.

### Шаг 3. Разберите ключевые строки

| Строка | Зачем нужна |
|---|---|
| `Finish(64, ...)` в разборе аргументов | Код неверного аргумента, отличный от общей ошибки |
| `DEAN_DB_CONNECTION` | Строка подключения приходит из профиля запуска, а не из кода |
| `Environment.GetEnvironmentVariable` | Профиль передаёт значение только запускаемому процессу |
| `information_schema.tables` | Список таблиц берётся из базы, а не задаётся вручную |
| `SHOW CREATE TABLE` | Структура каждой таблицы попадает в файл копии |
| `Escape` | `NULL`, кавычки и даты записываются в SQL без искажений |
| `FileInfo.Length` | Пустой файл не считается копией |
| `ANALYZE TABLE` | Статистика обновляется после изменений |
| `File.AppendAllText` | Журнал дописывается, история не теряется |

### Шаг 4. Настройте профиль запуска

Откройте «Project» → «Properties» → «Debug» → «General» → «Open debug launch profiles UI». В профиле `DeanMaintenance` задайте переменную `DEAN_DB_CONNECTION` и аргумент запуска `--dry-run`. Значения берите из задания к лабораторной работе.

```json
{
  "profiles": {
    "DeanMaintenance": {
      "commandName": "Project",
      "commandLineArgs": "--dry-run",
      "environmentVariables": {
        "DEAN_DB_CONNECTION": "Server=localhost;Port=3306;Database=dean;User ID=dean_app;Password=DeanLab2026;CharacterSet=utf8mb4"
      }
    }
  }
}
```

Профиль сохраняется в `Properties/launchSettings.json`. Пароль остаётся в этом файле на учебном компьютере и не попадает в `Program.cs`. Если строка подключения не задана или в ней нет пароля, приложение вернёт код 1 и не начнёт работу. Настоящий пароль в репозиторий не добавляйте.

### Шаг 5. Проверьте dry-run

Нажмите `F5`. В консольном окне появятся строки `START`, `CHECK подключение выполнено`, три строки `DRY-RUN` и `END dry-run code=0`. В окне Output на вкладке Debug последняя строка содержит `exited with code 0`.

Каталог `backups` остаётся пустым: если файл появился, режим проверки не сработал. Приложите скриншот консоли и строки кода завершения в Output.

Если соединение не открылось, проверьте, что MySQL запущен в XAMPP Control Panel, а значения `DEAN_DB_CONNECTION` совпадают с учебной базой.

### Шаг 6. Выполните первый запуск

Очистите значение `commandLineArgs` в профиле запуска, сохраните файл и нажмите `F5`.

Код возврата 0, в каталоге `backups` появится файл `dean_<метка>.sql`, в журнале строки `START`, `CHECK подключение выполнено`, `CHECK копия`, строки `CHECK <таблица> status` для каждой таблицы, `CHECK students=` и `END готово code=0`. Каталоги `backups` и `logs` лежат рядом с исполняемым файлом в `bin/Debug/net10.0`, их видно в Проводнике после сборки. Приложите скриншот консоли, списка копий в Проводнике и хвоста журнала в VS Code.

Если приложение вернуло ошибку доступа, выдайте пользователю `dean_app` права на чтение, статистику и выгрузку. Запрос выполните на вкладке «SQL» phpMyAdmin.

```sql
GRANT SELECT, INSERT, SHOW VIEW, TRIGGER, EVENT ON dean.* TO 'dean_app'@'localhost';
FLUSH PRIVILEGES;
```

`ANALYZE TABLE` требует не только чтения, но и `INSERT`, поэтому право на запись входит в набор. Для рабочей базы такой набор прав обсуждают отдельно: обслуживание и изменение данных лучше разделять разными учётными записями.

### Шаг 7. Запустите приложение второй раз

Сначала зафиксируйте число строк в phpMyAdmin на вкладке «SQL».

```sql
SELECT COUNT(*) AS students FROM students;
SELECT COUNT(*) AS enrollments FROM enrollments;
```

Затем нажмите `F5` ещё раз, подождите не меньше секунды и повторите запросы. Числа не меняются, а копий становится две. Это и есть идемпотентность обслуживания: повторный запуск создаёт новый снимок, но не трогает данные. Имя копии содержит метку времени до секунды, поэтому два запуска подряд в одну секунду дадут одно имя и перезапишут файл. Между запусками подождите секунду.

Приложите скриншот второго запуска и списка копий: два файла с разными метками.

### Шаг 8. Проверьте коды возврата

Задайте в профиле запуска аргумент `--unknown` и нажмите `F5`. Консоль покажет `Неизвестный аргумент: --unknown`, строку `END неверный аргумент code=64`, а окно Output покажет `exited with code 64`. Новый файл копии не появляется.

Затем уберите значение пароля в строке подключения, оставив `Password=;`, очистите аргумент и снова нажмите `F5`. Приложение пишет `END нет пароля в строке подключения code=1` и не начинает работу. Убедитесь, что после ошибки не появился новый файл копии и нет строки `END готово`.

Верните пароль и пустой аргумент запуска, иначе следующие проверки не пройдут.

### Шаг 9. Проверьте копию и статистику

Откройте свежий файл из `backups` в VS Code. Поиск `Ctrl+F` по `CREATE TABLE` покажет число таблиц, а поиск по `INSERT INTO` покажет, что данные попали в файл. Сверьте число найденных `CREATE TABLE` со списком таблиц базы в phpMyAdmin.

Откройте журнал и найдите строку `CHECK students=`. В ней записано число студентов после обслуживания. Пустой файл или файл без `CREATE TABLE` означает, что копия непригодна, даже если код возврата был нулевым.

### Шаг 10. Заполните таблицу проверки

| Проверка | Действие | Ожидаемый код | Фактический код | Результат |
|---|---|---|---|---|
| Сборка | Build → Build Solution | 0 | | |
| Проверочный режим | F5 с аргументом `--dry-run` | 0 | | |
| Первый запуск | F5 без аргументов | 0 | | |
| Второй запуск | F5 без аргументов | 0 | | |
| Неверный аргумент | F5 с аргументом `--unknown` | 64 | | |
| Нет пароля | пустое значение `Password` в профиле | 1 | | |

Скриншоты делайте только как доказательства: код приложения, сборку, первый и второй запуск, журнал и строку `exited with code` в окне Output. Текст теории и шапка отчёта в кадр не нужны.

## Что сдать

- Проект `DeanMaintenance` с файлом `Program.cs`, профилем запуска и понятными именами.
- Журнал с двумя успешными запусками, проверочным режимом и полным текстом ошибок.
- Две копии базы с разными метками времени.
- Таблицу проверки с ожидаемым и фактическим кодом возврата.
- Скриншоты кода, сборки, двух запусков, журнала и строки `exited with code`.

## Критерии оценки

Оценка выставляется по шкале от 1 до 5.

| Оценка | Условие |
|---|---|
| 5 | Работа выполнена полностью и самостоятельно, все пункты ниже выполнены |
| 4 | Работа выполнена, есть 1 или 2 незначительных замечания |
| 3 | Работа выполнена частично, есть существенные замечания |
| 2 | Работа не выполнена |
| 1 | Работа выполнена с использованием ИИ или скопирована полностью или частично, 1 балл без возможности исправления |

Что проверяется:
- **Приложение.** Аргументы, журнал и коды возврата на месте
- **Копия и обслуживание.** Файл копии содержит структуру и данные, `ANALYZE TABLE` выполняется
- **Повторный запуск.** Данные не меняются, копии не перезаписываются
- **Коды возврата.** 0, 1 и 64 возвращаются в своих случаях
- **Безопасность и отчёт.** Строка подключения в профиле запуска, пароль не в коде, журнал читается, таблица заполнена

## Контрольные вопросы

<div class="selfcheck no-copy" markdown="1">

1. Почему пароль нельзя хранить в коде и передавать аргументом запуска?
2. Зачем нужен отдельный код возврата 64 и чем он полезен планировщику?
3. Чем `--dry-run` отличается от обычного запуска и что он проверяет?
4. Почему нулевой код возврата ещё не доказывает, что копия пригодна?
5. Что доказывает идемпотентность приложения при втором запуске?
6. Зачем проверять `FileInfo.Length` после выгрузки?
7. Почему `ANALYZE TABLE` ставят в обслуживание, а не выполняют вручную раз в месяц?

</div>
