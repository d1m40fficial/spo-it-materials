---
title: Практика 7. Рабочий модуль и проверка запросов
dek: "Совмещённая практическая работа: Модули ИС: авторизация, CRUD и безопасность; API GET и коллекция Postman."
chapter: "Практика 7"
kind: chapter
minutes: 180
level: СПО
glyph: П7
outcomes:
  - Реализовать авторизацию и блокировку
  - Добавить смарт-капчу
  - Сделать CRUD пользователей с контролем уникальности
  - Разработать GET API
  - Опубликовать сервис по URL
  - Собрать коллекцию Postman с тремя проверками
---

## Цель работы

Собрать работающий серверный модуль сервиса записи на консультации на Flask и SQLite, закрыть вход паролем, блокировкой и капчей, разграничить роли, дать администратору управление пользователями и отдать данные через GET API. Проверить каждый сценарий запросами из Postman и сохранить коллекцию как воспроизводимое доказательство.

Работа идёт на учебной базе `consultations.db` из <a href="11-prakt-05.html" class="lesson-ref" target="_blank" rel="noopener" title="Откроется в новой вкладке. Прогресс текущего занятия не сбросится.">практики 4</a>. Схема расширяется таблицей пользователей, ролями, счётчиком неудачных попыток и журналом действий. Контракт GET API опирается на <a href="17-lek-09.html" class="lesson-ref" target="_blank" rel="noopener" title="Откроется в новой вкладке. Прогресс текущего занятия не сбросится.">лекцию 9</a>: имена полей, коды ответов и форматы дат фиксируются до реализации, а не после.

Результат работы это пять связанных артефактов:

- база `consultations.db`, создаваемая скриптом `schema.sql`;
- приложение `app.py`, которое запускается по F5 и отвечает по адресу `http://127.0.0.1:5000`;
- набор сценариев входа, блокировки и капчи, подтверждённый ответами сервера;
- GET API для слотов и записей с фильтрами, JOIN и агрегацией;
- коллекция Postman с папками, окружением и проверками статусов, JSON и ошибок.

Главная мысль работы: **безопасность держится не на интерфейсе, а на серверной проверке**. Кнопка, скрытая в браузере, не запрещает запрос. Параметр `studentId`, переданный клиентом, не доказывает личность. Уникальность логина обеспечивает индекс базы, а не проверка в форме.

## Оборудование и программное обеспечение

- Персональный компьютер с браузером.
- VS Code с расширением Python и Python 3.10 или новее.
- Flask 3.1 и его зависимости, устанавливаемые из `requirements.txt` в виртуальное окружение.
- Postman для отправки запросов и автотестов.
- sqliteonline.com для просмотра таблиц и проверки состояний.
- Word или LibreOffice Writer для отчёта.
- Папка `Практика_7` для схемы, приложения, базы, коллекции и отчёта.

Окружение создаётся без терминала. Откройте папку `Практика_7` в VS Code, нажмите `Ctrl+Shift+P`, выберите команду **Python: Create Environment**, затем **Venv** и файл `requirements.txt`. VS Code создаст папку окружения и установит Flask. После создания выберите интерпретатор из этого окружения в правом нижнем углу окна.

Файлы работы:

```text
Практика_7/
  schema.sql
  requirements.txt
  init_db.py
  app.py
  consultations.db
  consultations.postman_collection.json
  local.postman_environment.json
  снимки/
```

<div class="files"><b class="label">Материалы к работе</b>
<a href="reports/prakt-10/schema.sql" download>Схема базы · SQL</a>
<p>Файлы лежат в материалах к занятию. Список зависимостей приведён в шаге 1: в `requirements.txt` достаточно одной строки <code>Flask&gt;=3.1,&lt;4.0</code>.</p>
</div>

Файл `consultations.db` появляется после запуска `init_db.py`. Папку `снимки` создайте заранее. Отдельный сервер баз данных, MySQL, Docker и права администратора не нужны: SQLite работает с обычным файлом.

## Краткие теоретические сведения

### Аутентификация и авторизация отвечают на разные вопросы

**Аутентификация** отвечает на вопрос «кто это». Пользователь доказывает личность логином и паролем, сервер сверяет хеш и выдаёт токен. **Авторизация** отвечает на вопрос «что этому пользователю разрешено». Даже с верным токеном студент не должен читать чужие записи, а преподаватель не должен управлять пользователями.

Смешивание этих проверок даёт типичную ошибку: сервер проверяет, что токен существует, и дальше доверяет параметрам запроса. Пользователь с ролью student подставляет `studentId` другого человека и получает его брони. Это нарушение контроля доступа к объекту, известное как IDOR (Insecure Direct Object Reference). Защита одна: идентификатор пользователя берётся из проверенного токена, а не из тела или строки запроса. Параметр `studentId` может остаться только для администратора, и то после проверки роли.

Роли в работе три: `student`, `teacher`, `admin`. Матрица доступа должна быть записана до кода, иначе проверки расползутся по обработчикам.

| Действие | student | teacher | admin |
|---|---|---|---|
| Вход и получение токена | да | да | да |
| Свои записи | да | нет | да, все |
| Записи на свои слоты | нет | да | да, все |
| Список пользователей | нет | нет | да |
| Создание и изменение пользователей | нет | нет | да |
| Удаление пользователя | нет | нет | да, кроме себя |

Проверка прав выполняется на сервере в каждом обработчике. Декоратор `require_roles` закрывает маршрут по роли, но этого мало: после проверки роли нужно проверить владение объектом. Администратор имеет право на всех, преподаватель только на свои слоты, студент только на свои записи. Две проверки, роль и владение, дополняют друг друга.

### Пароли, хеши и токены

Пароль не хранится и не шифруется обратимо. Хранится **хеш с солью**: результат односторонней функции, из которого нельзя восстановить пароль, но можно проверить введённый. В Flask это делают функции `generate_password_hash` и `check_password_hash` из `werkzeug.security`. По умолчанию современная версия Werkzeug использует scrypt, старые хеши pbkdf2 продолжают проверяться.

```python
from werkzeug.security import generate_password_hash, check_password_hash

password_hash = generate_password_hash("Student12345")
print(check_password_hash(password_hash, "Student12345"))  # True
print(check_password_hash(password_hash, "student12345"))  # False
```

Хеш из учебной базы записан в формате `pbkdf2:sha256:600000$соль$дайджест`. Число итераций и соль хранятся вместе с хешем, поэтому проверка не требует отдельных колонок. Сравнение строк «пароль равен паролю» недопустимо: утечка базы сразу раскрывает все пароли, а одинаковые пароли выглядят одинаково.

Токен в работе подписанный, но не зашифрованный. `URLSafeTimedSerializer` из библиотеки `itsdangerous` кладёт в строку идентификатор пользователя и время выпуска, добавляет подпись и проверяет срок жизни. Клиент не может подделать идентификатор без секретного ключа. Содержимое токена при этом читается, поэтому пароль, почту и другие секреты в него не кладут.

```python
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired

serializer = URLSafeTimedSerializer(app.config["SECRET_KEY"], salt="auth")
token = serializer.dumps({"userId": 4})
data = serializer.loads(token, max_age=3600)  # {'userId': 4}
```

Токен передаётся заголовком `Authorization: Bearer <token>`. Срок жизни ограничен: через час клиент повторяет вход. Роль и признак блокировки в токен не записываются, иначе администратор не сможет заблокировать пользователя до истечения токена. На каждом запросе пользователь загружается из базы, и проверяются `role` и `is_blocked`.

Секретный ключ не хранится в репозитории и не публикуется. В учебной работе допустима строка в `app.py`, но в отчёте отметьте, что для рабочего сервера ключ берут из переменной окружения и меняют при компрометации.

### Счётчик неудач, капча и временная блокировка

Пароль можно подбирать автоматически. Защита строится слоями, и каждый слой отвечает за своё.

**Счётчик неудачных попыток** хранится в `users.failed_attempts`. Он увеличивается только при неверном пароле для существующего логина. Успешный вход сбрасывает счётчик в ноль. Если логина нет, увеличивать нечего, но ответ должен совпадать с ответом для неверного пароля: иначе по тексту ошибки можно узнать, какие логины существуют.

**Капча** включается после второй неудачи. Сервер генерирует пример, например `7 + 5`, сохраняет ответ у себя и возвращает только идентификатор и текст примера. Клиент присылает `captchaId` и `captchaAnswer`, сервер сравнивает ответ с сохранённым значением и удаляет запись. Ответ нельзя возвращать в JSON и нельзя хранить в подписанной cookie: подпись не скрывает содержимое, и клиент прочитает ответ.

**Временная блокировка** наступает после третьей неудачи. В `locked_until` записывается момент окончания блокировки в ISO 8601. Пока текущее время меньше этого момента, сервер отвечает `403` с кодом `ACCOUNT_LOCKED` и не проверяет пароль. Через пять минут вход снова разрешён, счётчик сбрасывается. Отдельный признак `is_blocked` ставит администратор, и он не снимается автоматически.

> [!TRADEOFF] Блокировка защищает и мешает
> Слишком короткая блокировка не мешает перебору, слишком длинная позволяет злоумышленнику намеренно блокировать чужой аккаунт. Поэтому вместе с блокировкой применяют ограничение частоты по IP и уведомление пользователя. В учебной работе достаточно блокировки на пять минут, но ограничение по IP нужно назвать в отчёте как известное ограничение.

Капча не заменяет блокировку и не заменяет ограничение частоты. Она повышает цену автоматического запроса, но человек или ферма капчи её обходит. Счётчик и блокировка работают на уровне учётной записи, ограничение частоты на уровне адреса и маршрута. Это разные уровни, и путать их не стоит.

Время сравнивается в одном часовом поясе. Удобно хранить и сравнивать UTC: `datetime.now(timezone.utc)` и `datetime.fromisoformat(...)`. Если часть записей сделана в локальном времени, блокировка может не сработать или сработать раньше.

### Уникальность и гонка запросов

Проверка «такой логин уже есть?» перед вставкой полезна для понятного сообщения, но она не гарантирует уникальность. Между `SELECT` и `INSERT` проходит время, и второй запрос с тем же логином может успеть вставить строку. Два процесса видят пустой результат проверки и оба продолжают вставку.

Окончательно уникальность держит **ограничение базы**: `UNIQUE` на `users.login`, `UNIQUE` на `users.email`, частичный уникальный индекс на активную запись слота. Приложение перехватывает `sqlite3.IntegrityError` и переводит его в ответ `409 Conflict` с понятным кодом. Проверка перед вставкой остаётся, но служит только для раннего сообщения.

```sql
CREATE UNIQUE INDEX one_active_booking ON bookings(slot_id) WHERE status = 'booked';
```

Частичный индекс разрешает сколько угодно отменённых записей на один слот, но только одну активную. Это лучше, чем `UNIQUE(slot_id)`: история отмен не мешает новой записи, а двойная активная бронь невозможна даже при одновременных запросах.

SQLite сериализует записи, но это не отменяет правило. Проверка и вставка в разных соединениях всё равно могут пересечься, а при переходе на другой сервер баз данных иллюзия исчезнет сразу. Уникальный индекс работает везде.

### GET, JOIN и агрегация

GET не меняет данные и не должен иметь тела запроса. Параметры передаются в строке запроса: `?date=2026-12-08&teacherId=1`. Даты принимаются в формате `YYYY-MM-DD`, время в JSON отдаётся в ISO 8601. Фильтр по дате сравнивает первые десять символов времени или диапазон начала и конца суток.

Список слотов требует соединения и агрегации. Слот живёт в `slots`, преподаватель в `teachers` и `users`, активная запись в `bookings`. `LEFT JOIN` сохраняет свободные слоты, у которых записи нет. `CASE` превращает наличие записи в статус `free` или `booked`. Отдельный агрегирующий запрос считает по каждому преподавателю общее число слотов, занятые и свободные.

```sql
SELECT t.id AS teacher_id,
       u.full_name AS teacher_name,
       COUNT(s.id) AS total_slots,
       COALESCE(SUM(CASE WHEN b.id IS NOT NULL THEN 1 ELSE 0 END), 0) AS booked_slots,
       COALESCE(SUM(CASE WHEN b.id IS NULL THEN 1 ELSE 0 END), 0) AS free_slots
FROM teachers AS t
JOIN users AS u ON u.id = t.user_id
LEFT JOIN slots AS s
       ON s.teacher_id = t.id AND s.is_open = 1
      AND substr(s.starts_at, 1, 10) = ?
LEFT JOIN bookings AS b ON b.slot_id = s.id AND b.status = 'booked'
GROUP BY t.id, u.full_name
ORDER BY u.full_name;
```

`COUNT(s.id)` считает только существующие слоты: у преподавателя без слотов получится ноль, а не единица. `SUM` по пустому набору возвращает `NULL`, поэтому нужен `COALESCE`. Эти две детали чаще всего ломают итоговую строку, при этом запрос выполняется без ошибки.

Имена полей в базе записаны в `snake_case`, в JSON принято `camelCase`. Преобразование делается явным списком полей в одном месте, а не заменой символов по всему словарю. Явный список одновременно запрещает отдавать `password_hash` и другие внутренние поля.

| База | JSON | Правило |
|---|---|---|
| `full_name` | `fullName` | составное имя |
| `starts_at` | `startsAt` | дата и время в ISO 8601 |
| `teacher_id` | `teacherId` | внешний ключ |
| `is_blocked` | `isBlocked` | логическое значение, 0 или 1 превращается в `false` или `true` |
| `created_at` | `createdAt` | дата создания |

`SELECT *` в API опасен: новая колонка с секретом автоматически попадёт в ответ. Запрос перечисляет поля, а функция сборки словаря перечисляет их ещё раз. Два списка приходится поддерживать вместе, зато утечка не происходит случайно.

### Единый формат ошибок и статусы

Клиенту нужен предсказуемый ответ при любой ошибке. Формат один:

```json
{"error": {"code": "INVALID_CREDENTIALS", "message": "Неверный логин или пароль"}}
```

`code` машинный и стабильный, `message` человеческий и может меняться. Клиент проверяет код, а не текст. Подробности валидации можно добавить в `fields`, но пароль, хеш, SQL и трассировка в ответ не попадают.

| Статус | Когда | Пример кода |
|---|---|---|
| 200 | успешное чтение или изменение | `OK` |
| 201 | создан пользователь | `CREATED` |
| 400 | неверные поля, капча, формат JSON | `VALIDATION_ERROR`, `CAPTCHA_INVALID` |
| 401 | нет токена или неверный пароль | `UNAUTHORIZED`, `INVALID_CREDENTIALS` |
| 403 | роль не разрешает, аккаунт заблокирован | `FORBIDDEN`, `ACCOUNT_LOCKED` |
| 404 | объект или маршрут не найден | `NOT_FOUND` |
| 409 | конфликт уникальности или занятый слот | `LOGIN_TAKEN`, `SLOT_BUSY` |
| 500 | непредвиденный сбой сервера | `INTERNAL_ERROR` |

Ответ `500` не должен содержать трассировку. Трассировка пишется в журнал сервера, клиент получает код и короткое сообщение. Маршрут `/api/error-demo` намеренно вызывает исключение и проверяет, что обработчик вернул JSON, а не HTML страницу ошибки.

### Postman как доказательство

Коллекция Postman это не набор ручных кликов, а воспроизводимый сценарий. Окружение хранит `baseUrl` и `token`, папки группируют запросы, тесты проверяют статус, заголовок, поля и схему JSON. Один и тот же набор можно запустить через Collection Runner и показать, сколько проверок прошло.

Минимальный набор проверок: успешный вход `200`, отказ без токена `401`, конфликт уникальности `409`, намеренный сбой `500`. К этому добавляются проверки JSON-схемы, обязательных полей, отсутствия `passwordHash` и кодов ошибок. Проверка только статуса недостаточна: сервер может вернуть `200` с пустым телом или HTML вместо JSON.

Переменные окружения не хранят пароли в коллекции. Логин и пароль можно держать в переменных окружения учебного стенда, но коллекция с паролем не публикуется. Токен записывается тестом после успешного входа и живёт до истечения срока.

## Ход работы

### Шаг 1. Создайте папку, файлы и виртуальное окружение

Создайте в Проводнике папку `Практика_7`. Включите показ расширений: вкладка «Вид» → «Расширения имён файлов». Внутри создайте файлы по списку из раздела оборудования и папку `снимки`.

Скопируйте в `requirements.txt` одну строку:

```text
Flask>=3.1,<4.0
```

Откройте папку в VS Code. Нажмите `Ctrl+Shift+P`, выберите **Python: Create Environment**, затем **Venv** и файл `requirements.txt`. Дождитесь окончания установки. В правом нижнем углу выберите интерпретатор из созданного окружения. Проверка простая: откройте любой `.py` файл, в строке состояния должен быть путь с `venv` или `.venv`.

Создайте `app.py` с минимальным сервером и запустите по F5. Если редактор спросит конфигурацию, выберите **Python File**. В консоли отладки появится адрес `http://127.0.0.1:5000`. Откройте его в браузере: ответ `404` означает, что сервер работает, а маршрут ещё не добавлен. Формат JSON для ошибок появится позже, после подключения обработчика.

```python
from flask import Flask, jsonify

app = Flask(__name__)


@app.get("/api/health")
def health():
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
```

После проверки удалите или оставьте маршрут `/api/health`. Он полезен, чтобы отличить «сервер не запущен» от «маршрут не найден». В отчёте укажите адрес, по которому отвечает сервис.

### Шаг 2. Создайте базу из schema.sql

Файл `schema.sql` приложен к занятию. Скопируйте его в папку `Практика_7` и прочитайте схему целиком. В ней шесть таблиц, три роли, счётчик попыток, время блокировки, частичный уникальный индекс активной записи и журнал действий.

Создайте `init_db.py`:

```python
import sqlite3
from pathlib import Path

BASE = Path(__file__).resolve().parent
SCRIPT = (BASE / "schema.sql").read_text(encoding="utf-8")

with sqlite3.connect(BASE / "consultations.db") as connection:
    connection.executescript(SCRIPT)

print("База создана:", BASE / "consultations.db")
```

Нажмите F5. В консоли отладки появится путь к файлу. Откройте `consultations.db` на sqliteonline.com через File → Open DB и выполните проверку количества строк:

```sql
SELECT 'users' AS table_name, COUNT(*) AS rows_count FROM users
UNION ALL SELECT 'teachers', COUNT(*) FROM teachers
UNION ALL SELECT 'students', COUNT(*) FROM students
UNION ALL SELECT 'slots', COUNT(*) FROM slots
UNION ALL SELECT 'bookings', COUNT(*) FROM bookings
UNION ALL SELECT 'audit_log', COUNT(*) FROM audit_log;
```

Ожидаемые числа: 7 пользователей, 2 преподавателя, 4 студента, 8 слотов, 4 записи, 0 строк журнала. Если число другое, скрипт выполнен не целиком или база осталась от прошлой попытки. Повторный запуск `init_db.py` пересоздаёт таблицы и возвращает исходные данные, поэтому все изменения приложения будут потеряны.

Изучите сырые данные. Логины `admin`, `ivanova`, `petrov`, `belov`, `guseva`, `drozdov`, `ershova`; пароли `Admin12345`, `Teacher12345`, `Student12345`. Пользователь `ershova` уже заблокирован администратором, а слот 1 имеет активную запись и одну отменённую. Эти строки понадобятся для проверок.

Пароли в базе это хеши, а не открытый текст. Убедитесь в этом запросом:

```sql
SELECT login, substr(password_hash, 1, 24) AS hash_prefix, role, is_blocked
FROM users
ORDER BY id;
```

### Шаг 3. Соберите каркас приложения

Создайте `app.py` на основе каркаса. В нём уже есть подключение к базе, единый ответ об ошибке, выпуск токена и заготовки проверки прав. Места с `TODO` нужно дописать самостоятельно: именно они проверяются на защите.

```python
import random
import secrets
import sqlite3
import time
from contextlib import closing
from datetime import datetime, timedelta, timezone
from functools import wraps
from pathlib import Path

from flask import Flask, g, jsonify, request
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer
from werkzeug.exceptions import HTTPException
from werkzeug.security import check_password_hash, generate_password_hash

BASE = Path(__file__).resolve().parent
DB_PATH = BASE / "consultations.db"
TOKEN_TTL = 3600
LOCK_MINUTES = 5
CAPTCHA_TTL = 300
CAPTCHAS = {}

app = Flask(__name__)
app.config["SECRET_KEY"] = "training-secret-change-me"
serializer = URLSafeTimedSerializer(app.config["SECRET_KEY"], salt="auth")


def get_db():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def json_error(code, message, status):
    return jsonify({"error": {"code": code, "message": message}}), status


def now_iso():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def issue_token(user_id):
    return serializer.dumps({"userId": user_id})


def read_token():
    header = request.headers.get("Authorization", "")
    if not header.startswith("Bearer "):
        return None
    token = header.removeprefix("Bearer ").strip()
    try:
        return serializer.loads(token, max_age=TOKEN_TTL)["userId"]
    except (BadSignature, SignatureExpired, KeyError):
        return None


def current_user():
    user_id = read_token()
    if user_id is None:
        return None
    with closing(get_db()) as connection:
        user = connection.execute(
            "SELECT id, login, email, full_name, role, is_blocked FROM users WHERE id = ?",
            (user_id,),
        ).fetchone()
    if user is None or user["is_blocked"]:
        return None
    return user


def require_roles(*roles):
    def decorator(view):
        @wraps(view)
        def wrapper(*args, **kwargs):
            user = current_user()
            if user is None:
                return json_error("UNAUTHORIZED", "Нужен действующий токен", 401)
            if user["role"] not in roles:
                return json_error("FORBIDDEN", "Недостаточно прав", 403)
            g.user = user
            return view(*args, **kwargs)
        return wrapper
    return decorator


@app.errorhandler(Exception)
def handle_error(error):
    if isinstance(error, HTTPException):
        if error.code == 404:
            return json_error("NOT_FOUND", "Маршрут не найден", 404)
        return json_error("HTTP_ERROR", error.description, error.code)
    app.logger.exception("Необработанная ошибка")
    return json_error("INTERNAL_ERROR", "Внутренняя ошибка сервера", 500)


@app.get("/api/error-demo")
def error_demo():
    raise RuntimeError("учебный сбой для проверки обработчика")


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
```

Разберите решения каркаса. `json_error` держит формат ошибки в одном месте. `read_token` отличает отсутствие заголовка от просроченного токена, но наружу обе причины выходят как `401`. `current_user` загружает роль и блокировку из базы, поэтому блокировка действует сразу, а не после истечения токена. `require_roles` проверяет роль до вызова обработчика и кладёт пользователя в `g.user`.

Отладка выключена намеренно. В режиме `debug=True` Flask перехватывает исключение и показывает страницу с трассировкой, поэтому обработчик не успевает вернуть JSON. Для проверки `500` приложение запускают с `debug=False`. Во время разработки отладку можно включать, но перед проверкой ошибок её выключают.

Обработчик исключений возвращает `500` только для непредвиденных ошибок. `HTTPException` с кодом `404` превращается в JSON, иначе клиент получил бы HTML страницу Flask. Трассировка уходит в журнал VS Code, а не в ответ.

Проверьте каркас: запустите F5, откройте `http://127.0.0.1:5000/api/error-demo`. В браузере должен появиться JSON с кодом `INTERNAL_ERROR` и статусом `500`, а в консоли отладки строка с трассировкой. Если браузер показал HTML, обработчик не подключён.

### Шаг 4. Реализуйте вход, счётчик и блокировку

Добавьте маршрут `POST /api/login`. Он принимает JSON с полями `login` и `password`. Порядок проверок важен: сначала формат тела, затем временная блокировка, затем постоянная блокировка, затем капча, затем пароль. Если проверить пароль раньше блокировки, счётчик продолжит расти во время блокировки.

```python
@app.post("/api/login")
def login():
    data = request.get_json(silent=True) or {}
    login_value = str(data.get("login") or "").strip()
    password = str(data.get("password") or "")
    if not login_value or not password:
        return json_error("VALIDATION_ERROR", "Нужны поля login и password", 400)

    with closing(get_db()) as connection:
        user = connection.execute(
            "SELECT * FROM users WHERE login = ?", (login_value,)
        ).fetchone()
        if user is None:
            return json_error("INVALID_CREDENTIALS", "Неверный логин или пароль", 401)

        now = datetime.now(timezone.utc)
        locked_until = user["locked_until"]
        if locked_until and datetime.fromisoformat(locked_until) > now:
            seconds = int((datetime.fromisoformat(locked_until) - now).total_seconds())
            # TODO: вернуть 403 ACCOUNT_LOCKED и retryAfterSeconds
            return json_error("ACCOUNT_LOCKED", "Учётная запись временно заблокирована", 403)

        if user["is_blocked"]:
            return json_error("ACCOUNT_BLOCKED", "Учётная запись заблокирована", 403)

        if user["failed_attempts"] >= 2:
            # TODO: проверить captchaId и captchaAnswer через check_captcha,
            # при неверном ответе вернуть 400 CAPTCHA_INVALID
            return json_error("CAPTCHA_REQUIRED", "Введите ответ на пример", 400)

        if not check_password_hash(user["password_hash"], password):
            # TODO: увеличить failed_attempts,
            # после второй ошибки выдать капчу,
            # после третьей записать locked_until и вернуть 403
            return json_error("INVALID_CREDENTIALS", "Неверный логин или пароль", 401)

        # TODO: сбросить failed_attempts и locked_until,
        # записать audit_log, вернуть token и данные пользователя
        return jsonify({
            "token": issue_token(user["id"]),
            "user": {
                "id": user["id"],
                "login": user["login"],
                "fullName": user["full_name"],
                "role": user["role"],
            },
        })
```

Допишите три ветки. В ветке блокировки ответ содержит `retryAfterSeconds`, чтобы клиент знал, когда повторить вход. В ветке неверного пароля счётчик увеличивается на единицу, а после второй ошибки создаётся капча. После третьей ошибки в `locked_until` записывается `now + timedelta(minutes=LOCK_MINUTES)` в ISO 8601, счётчик сохраняется, клиент получает `403`.

Заглушки в ветках возвращают отказ, а не пропускают дальше. Это важно: если оставить `...` без `return`, неверный пароль дойдёт до выдачи токена. Каркас должен отказывать по умолчанию, пока проверка не написана.

Формат времени должен быть единым. Используйте `datetime.now(timezone.utc).isoformat(timespec="seconds")`. Тогда значение сравнивается с `datetime.fromisoformat` без сюрпризов. Локальное время без зоны даст сдвиг и блокировку не по расписанию.

Проверки входа удобно вести таблицей. Заполняйте её по мере выполнения, а не после.

| Попытка | Пароль | Ожидаемый статус | Ожидаемый код | `failed_attempts` | `locked_until` |
|---|---|---|---|---|---|
| 1 | неверный | 401 | `INVALID_CREDENTIALS` | 1 | пусто |
| 2 | неверный | 401 | `INVALID_CREDENTIALS` и капча | 2 | пусто |
| 3 | неверный, капча верна | 403 | `ACCOUNT_LOCKED` | 3 | заполнено |
| 4 | верный, сразу | 403 | `ACCOUNT_LOCKED` | 3 | заполнено |
| 5 | верный после блокировки | 200 | токен | 0 | пусто |

Проверку после блокировки не нужно ждать пять минут. На sqliteonline.com выполните `UPDATE users SET locked_until = '2026-01-01T00:00:00+00:00' WHERE login = 'belov';` и повторите вход. Смещение `+00:00` обязательно: без него `datetime.fromisoformat` вернёт время без зоны, и сравнение с текущим UTC даст ошибку. Это учебная правка состояния, в отчёте укажите её отдельно.

### Шаг 5. Добавьте серверную капчу

Капча должна проверяться на сервере, а ответ не должен быть доступен клиенту. Подписанная cookie или токен для этого не подходят: подпись защищает от изменения, но не скрывает содержимое, поэтому ответ можно прочитать и обойти проверку. Для учебного однопроцессного стенда ответ хранят в словаре на сервере, а клиенту отдают только случайный идентификатор и текст примера.

Добавьте в `app.py` две функции. Словарь `CAPTCHAS` уже объявлен рядом с константами.

```python
def new_captcha():
    left = random.randint(2, 9)
    right = random.randint(2, 9)
    captcha_id = secrets.token_urlsafe(16)
    CAPTCHAS[captcha_id] = (left + right, time.time() + CAPTCHA_TTL)
    return captcha_id, f"{left} + {right}"


def check_captcha(captcha_id, answer):
    if not isinstance(captcha_id, str):
        return False
    item = CAPTCHAS.pop(captcha_id, None)
    if item is None:
        return False
    expected, expires_at = item
    if time.time() > expires_at:
        return False
    return str(answer) == str(expected)
```

`new_captcha` возвращает идентификатор и вопрос, но не ответ. `check_captcha` удаляет запись при первой проверке, поэтому один пример нельзя использовать дважды, и сравнивает ответ на сервере. Срок жизни ограничен, чтобы старые примеры не копились.

При второй неудаче вызовите `new_captcha()` и добавьте вопрос и идентификатор в ответ. Например:

```json
{
  "error": {"code": "CAPTCHA_REQUIRED", "message": "Введите ответ на пример"},
  "captcha": {"captchaId": "T3q...", "question": "7 + 5"}
}
```

Статус остаётся `401`: пароль всё ещё неверный, но следующий запрос обязан содержать `captchaId` и `captchaAnswer`. В ветке проверки перед паролем вызовите `check_captcha`:

```python
captcha_id = data.get("captchaId")
answer = data.get("captchaAnswer")
if not check_captcha(captcha_id, answer):
    return json_error("CAPTCHA_INVALID", "Неверный ответ на капчу", 400)
```

Ответ удаляется при проверке, поэтому повторная отправка того же идентификатора даёт `400`. Сравнение строк не даёт преимуществ, но не пропускает `None`. Запрос без `captchaId` тоже получит `400`.

Капча не должна раскрывать, существует ли логин. Вопрос выдаётся после второй ошибки для любого существующего логина. Для несуществующего логина счётчика нет, поэтому вопрос не появляется, и это ещё одна причина не различать два случая по тексту.

После успешного входа удалите запись капчи, если она осталась, и сбросьте счётчик. Иначе следующий неудачный вход сразу потребует капчу от прошлой серии.

У этого решения есть ограничение: словарь живёт в памяти процесса. Перезапуск приложения очищает капчи, а несколько процессов не видят общий словарь. Для рабочего сервера капчи хранят в общей базе или в Redis с временем жизни. В отчёте назовите это ограничение, но для учебного стенда словаря достаточно.

### Шаг 6. Разграничьте роли и проверьте владение

Закройте маршруты декоратором. Список пользователей доступен только администратору:

```python
@app.get("/api/users")
@require_roles("admin")
def list_users():
    query = (request.args.get("query") or "").strip()
    pattern = f"%{query}%"
    with closing(get_db()) as connection:
        rows = connection.execute(
            "SELECT id, login, email, full_name, role, is_blocked, created_at "
            "FROM users WHERE login LIKE ? OR email LIKE ? OR full_name LIKE ? "
            "ORDER BY id",
            (pattern, pattern, pattern),
        ).fetchall()
    return jsonify([user_to_json(row) for row in rows])
```

Функция `user_to_json` перечисляет поля явно и не включает `password_hash`. Пустой `query` возвращает всех пользователей, поэтому `LIKE '%%'` допустим. Поиск по трём полям удобен администратору, но не должен расширять права: маршрут уже закрыт ролью.

Для записей и слотов проверка сложнее. Пользователь с ролью student не должен видеть чужие брони, преподаватель только свои слоты, администратор всё. Клиентский параметр `studentId` игнорируется для студента и преподавателя: идентификатор берётся из токена. Для администратора фильтр допустим.

| Сценарий | Токен | Запрос | Ожидание |
|---|---|---|---|
| Свои записи | студент `belov` | `GET /api/bookings?date=2026-12-08` | только записи `belov` |
| Чужая бронь | студент `belov` | `GET /api/bookings?studentId=2` | параметр игнорируется, чужих записей нет |
| Свои слоты | преподаватель `ivanova` | `GET /api/slots?teacherId=1` | слоты Ивановой |
| Чужой преподаватель | преподаватель `ivanova` | `GET /api/slots?teacherId=2` | `403 FORBIDDEN` |
| Все пользователи | студент | `GET /api/users` | `403 FORBIDDEN` |
| Без токена | нет | `GET /api/users` | `401 UNAUTHORIZED` |
| Блокировка | `ershova` | `POST /api/login` | `403 ACCOUNT_BLOCKED` |

Проверка владения должна быть в обработчике, а не в декораторе роли. Декоратор знает роль, но не знает, какой объект запрошен. Для `GET /api/bookings` достаточно условия в SQL: `AND st.user_id = ?` для студента и `AND t.user_id = ?` для преподавателя. Для слотов преподавателя сравните `teacherId` с `teachers.id`, найденным по `user_id` из токена.

IDOR проверяется не рассуждением, а запросом. Возьмите токен одного студента и попросите записи с чужим `studentId`. Сервер обязан вернуть пустой список или только свои строки, но не данные другого человека. Повторите с чужим токеном и убедитесь, что наборы не пересекаются.

### Шаг 7. Сделайте CRUD пользователей

Администратор получает четыре маршрута. Таблица фиксирует контракт до кода.

| Метод | Маршрут | Тело | Успех | Ошибки |
|---|---|---|---|---|
| GET | `/api/users?query=` | нет | 200, массив | 401, 403 |
| POST | `/api/users` | `login`, `email`, `password`, `fullName`, `role`, профиль | 201, пользователь | 400, 401, 403, 409 |
| PUT | `/api/users/<id>` | изменяемые поля | 200, пользователь | 400, 401, 403, 404, 409 |
| DELETE | `/api/users/<id>` | нет | 200, `deleted` | 400, 401, 403, 404, 409 |

Валидация выполняется до записи. Логин от 3 до 32 символов, строчные латинские буквы, цифры, точка, дефис и подчёркивание. Почта соответствует простому шаблону с `@` и точкой. Пароль не короче восьми символов и содержит хотя бы одну букву и одну цифру. Роль входит в `student`, `teacher`, `admin`. Для роли `teacher` обязателен предмет, для `student` обязательна группа. Ошибка возвращается как `400 VALIDATION_ERROR`.

Создание пользователя с профилем идёт одной транзакцией:

```python
with closing(get_db()) as connection:
    try:
        cursor = connection.execute(
            "INSERT INTO users (login, email, password_hash, full_name, role, created_at) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (login, email, generate_password_hash(password), full_name, role, now_iso()),
        )
        user_id = cursor.lastrowid
        if role == "teacher":
            connection.execute(
                "INSERT INTO teachers (user_id, subject, room) VALUES (?, ?, ?)",
                (user_id, subject, room),
            )
        elif role == "student":
            connection.execute(
                "INSERT INTO students (user_id, group_name) VALUES (?, ?)",
                (user_id, group_name),
            )
        connection.commit()
    except sqlite3.IntegrityError as error:
        connection.rollback()
        return integrity_error(error)
```

Функция `integrity_error` разбирает текст ошибки и возвращает `409 LOGIN_TAKEN` или `409 EMAIL_TAKEN`. Разбор текста зависит от СУБД, поэтому в рабочем проекте проверяют имя ограничения. В учебной работе достаточно двух веток, но в отчёте назовите ограничение этого решения.

`PUT` не позволяет менять логин: логин это часть идентичности учётной записи, а его смена ломает ссылки и журналы. Почта, ФИО, роль, пароль и блокировка меняются. При смене роли проверьте профиль: у преподавателя должен появиться предмет, у студента группа. Если профиль не создан, верните `400`, а не оставляйте пользователя без роли в связанной таблице.

Удаление себя запрещено: сравните `g.user["id"]` с путём. Ответ `400 CANNOT_DELETE_SELF`. Удаление пользователя, на которого ссылаются `teachers`, `students`, `slots` или `bookings`, упрётся во внешний ключ `ON DELETE RESTRICT`. Верните `409 USER_IN_USE`, а не `500`. Администратор должен сначала удалить зависимые строки или заблокировать пользователя.

Проверьте уникальность гонкой. Отправьте два одинаковых `POST /api/users` почти одновременно через Collection Runner. Один запрос вернёт `201`, второй `409`. Если оба вернули `201`, уникальный индекс не создан или приложение вставляет строки в разные базы.

### Шаг 8. Реализуйте GET /api/slots с JOIN и агрегацией

Маршрут принимает `date` в формате `YYYY-MM-DD` и необязательный `teacherId`. Без даты возвращается `400 VALIDATION_ERROR`: список всех слотов за все даты бесполезен и слишком велик. Преподаватель может запросить только свой `teacherId`; администратор и студент видят свободные и занятые слоты.

Сначала соберите список слотов. Запрос соединяет `slots`, `teachers`, `users` и активные `bookings`. `LEFT JOIN` обязателен, иначе свободные слоты исчезнут.

```sql
SELECT s.id,
       s.teacher_id,
       u.full_name AS teacher_name,
       s.starts_at,
       s.ends_at,
       s.room,
       CASE WHEN b.id IS NULL THEN 'free' ELSE 'booked' END AS status
FROM slots AS s
JOIN teachers AS t ON t.id = s.teacher_id
JOIN users AS u ON u.id = t.user_id
LEFT JOIN bookings AS b ON b.slot_id = s.id AND b.status = 'booked'
WHERE s.is_open = 1
  AND substr(s.starts_at, 1, 10) = ?
  AND (? IS NULL OR s.teacher_id = ?)
ORDER BY s.starts_at;
```

Три знака вопроса передаются как `(date, teacher_id, teacher_id)`. Если `teacherId` не задан, условие `(? IS NULL OR ...)` пропускает все строки. Такой приём удобен, но скрывает ошибку типов: строка `"1"` и число `1` могут вести себя по-разному. Приведите параметр к целому до запроса и верните `400` при неверном формате.

Затем посчитайте сводку по преподавателям. Агрегация идёт отдельным запросом, потому что смешивать детализацию и итоги в одной строке нельзя без оконных функций.

```sql
SELECT t.id AS teacher_id,
       u.full_name AS teacher_name,
       COUNT(s.id) AS total_slots,
       COALESCE(SUM(CASE WHEN b.id IS NOT NULL THEN 1 ELSE 0 END), 0) AS booked_slots,
       COALESCE(SUM(CASE WHEN b.id IS NULL THEN 1 ELSE 0 END), 0) AS free_slots
FROM teachers AS t
JOIN users AS u ON u.id = t.user_id
LEFT JOIN slots AS s
       ON s.teacher_id = t.id AND s.is_open = 1
      AND substr(s.starts_at, 1, 10) = ?
LEFT JOIN bookings AS b ON b.slot_id = s.id AND b.status = 'booked'
GROUP BY t.id, u.full_name
ORDER BY u.full_name;
```

Ответ содержит дату, сводку и слоты. Имена полей в `camelCase`, время в ISO 8601.

```json
{
  "date": "2026-12-08",
  "summary": [
    {"teacherId": 1, "teacherName": "Иванова Анна Петровна",
     "totalSlots": 2, "bookedSlots": 2, "freeSlots": 0}
  ],
  "slots": [
    {"id": 1, "teacherId": 1, "teacherName": "Иванова Анна Петровна",
     "startsAt": "2026-12-08T14:30:00", "endsAt": "2026-12-08T15:00:00",
     "room": "214", "status": "booked"}
  ]
}
```

Проверьте три вещи. Число слотов в массиве равно сумме `totalSlots` по сводке. Для каждого преподавателя `bookedSlots + freeSlots = totalSlots`. В JSON нет `passwordHash`, `password_hash` и других внутренних полей. Если свободный слот пропал, ищите `INNER JOIN` вместо `LEFT JOIN`. Если итог пустой, проверьте `COALESCE`.

### Шаг 9. Реализуйте GET /api/bookings с ограничением по роли

Маршрут принимает `date` и возвращает записи на консультации. Общий запрос соединяет брони, слоты, преподавателей, студентов и пользователей. Для студента добавляется условие по его `user_id`, для преподавателя по `user_id` преподавателя, для администратора условие не добавляется.

```sql
SELECT b.id,
       b.slot_id,
       s.starts_at,
       s.ends_at,
       s.room,
       tu.full_name AS teacher_name,
       su.full_name AS student_name,
       b.status,
       b.created_at
FROM bookings AS b
JOIN slots AS s ON s.id = b.slot_id
JOIN teachers AS t ON t.id = s.teacher_id
JOIN users AS tu ON tu.id = t.user_id
JOIN students AS st ON st.id = b.student_id
JOIN users AS su ON su.id = st.user_id
WHERE substr(s.starts_at, 1, 10) = ?
  AND st.user_id = ?
ORDER BY s.starts_at;
```

Для преподавателя последняя строка заменяется на `AND t.user_id = ?`, для администратора удаляется вместе с параметром. Не собирайте SQL склейкой строк с идентификатором из запроса: параметры передаются отдельно, иначе появится SQL-инъекция. Разные условия удобно хранить в трёх подготовленных строках и выбирать одну по роли.

JSON повторяет поля в `camelCase`: `id`, `slotId`, `startsAt`, `endsAt`, `room`, `teacherName`, `studentName`, `status`, `createdAt`. Статус `cancelled` тоже возвращается: история отмены нужна студенту и администратору. Если список пуст, ответ `200` с пустым массивом, а не `404`.

Проверьте IDOR запросом. Пользователь `belov` с ролью student получает только свои записи. Тот же запрос с `?studentId=2` не должен добавить записи `guseva`. Преподаватель `ivanova` видит записи на свои слоты и не видит слоты `petrov`. Администратор видит все четыре записи за обе даты.

### Шаг 10. Приведите ошибки к единому формату

Проверьте каждый статус из таблицы. Для неверного JSON отправьте тело `{"login":` без закрывающей скобки: Flask вернёт `400`, а обработчик должен отдать JSON. Для неизвестного маршрута `/api/unknown` верните `404 NOT_FOUND`. Для занятого слота создайте вторую активную запись на слот 1: индекс не даст вставить строку, приложение вернёт `409 SLOT_BUSY`.

Маршрут `/api/error-demo` уже вызывает исключение. Убедитесь, что ответ содержит `Content-Type: application/json`, код `INTERNAL_ERROR` и не содержит слов `Traceback`, `sqlite3` и путей к файлам. Затем посмотрите консоль отладки: трассировка должна быть там. Это разделение и есть правильная обработка: разработчик видит детали, клиент получает безопасный ответ.

Проверьте коды ответов на соответствие смыслу. `401` означает, что личность не подтверждена. `403` означает, что личность подтверждена, но действие запрещено. `404` не должен скрывать `403`: если студент запрашивает чужой объект, допустимы оба варианта, но выбранный вариант фиксируется в документации. `409` означает конфликт с текущим состоянием, а не ошибку формата. `500` не используется для ожидаемых ситуаций.

Заполните таблицу проверок ошибок. В колонке «Ответ» укажите статус и код, в колонке «Доказательство» ссылку на снимок или имя запроса в Postman.

| Ситуация | Запрос | Ответ | Доказательство |
|---|---|---|---|
| Нет токена | `GET /api/users` | 401 `UNAUTHORIZED` |  |
| Чужая роль | `GET /api/users` с токеном студента | 403 `FORBIDDEN` |  |
| Неверный пароль | `POST /api/login` | 401 `INVALID_CREDENTIALS` |  |
| Блокировка | третий неверный пароль | 403 `ACCOUNT_LOCKED` |  |
| Дубль логина | повторный `POST /api/users` | 409 `LOGIN_TAKEN` |  |
| Занятый слот | вторая активная запись | 409 `SLOT_BUSY` |  |
| Неизвестный маршрут | `GET /api/unknown` | 404 `NOT_FOUND` |  |
| Сбой сервера | `GET /api/error-demo` | 500 `INTERNAL_ERROR` |  |

### Шаг 11. Соберите коллекцию Postman

Создайте окружение `Local` с переменными `baseUrl` и `token`. Значение `baseUrl` равно `http://127.0.0.1:5000`, `token` оставьте пустым. Выберите это окружение в правом верхнем углу Postman.

Создайте коллекцию `Consultations API` и пять папок: `Auth`, `Users`, `Slots`, `Bookings`, `Errors`. В каждой папке сохраняйте запросы с понятными именами: `01 Login student`, `02 Login wrong password`, `03 Create user`, `04 Duplicate login`, `05 Slots by date`, `06 Bookings as student`, `07 Error demo`.

Запрос входа использует тело JSON:

```json
{"login": "belov", "password": "Student12345"}
```

На вкладке Tests сохраните токен и проверьте ответ:

```javascript
pm.test("200 и токен", function () {
    pm.response.to.have.status(200);
    const body = pm.response.json();
    pm.expect(body.token).to.be.a("string").and.not.empty;
    pm.expect(body.user.role).to.eql("student");
    pm.environment.set("token", body.token);
});
```

Для защищённых запросов выберите Authorization → Bearer Token и вставьте `{{token}}`. Проверка отказа без токена:

```javascript
pm.test("401 без токена", function () {
    pm.response.to.have.status(401);
    pm.expect(pm.response.json().error.code).to.eql("UNAUTHORIZED");
});
```

Проверка конфликта уникальности:

```javascript
pm.test("409 на повтор логина", function () {
    pm.response.to.have.status(409);
    pm.expect(pm.response.json().error.code).to.eql("LOGIN_TAKEN");
});
```

Проверка намеренного сбоя:

```javascript
pm.test("500 в JSON", function () {
    pm.response.to.have.status(500);
    pm.expect(pm.response.headers.get("Content-Type")).to.include("application/json");
    pm.expect(pm.response.json().error.code).to.eql("INTERNAL_ERROR");
});
```

Проверка схемы слотов. Схема задаёт обязательные поля и типы, а отдельная проверка запрещает секреты в ответе:

```javascript
const slotSchema = {
    type: "object",
    required: ["date", "summary", "slots"],
    properties: {
        date: {type: "string"},
        summary: {type: "array"},
        slots: {
            type: "array",
            items: {
                type: "object",
                required: ["id", "teacherId", "startsAt", "status"],
                properties: {
                    id: {type: "number"},
                    teacherId: {type: "number"},
                    startsAt: {type: "string"},
                    status: {type: "string", enum: ["free", "booked"]}
                }
            }
        }
    }
};

pm.test("Схема и отсутствие секретов", function () {
    pm.response.to.have.status(200);
    pm.response.to.have.jsonSchema(slotSchema);
    pm.expect(pm.response.text()).to.not.include("passwordHash");
    pm.expect(pm.response.text()).to.not.include("password_hash");
});
```

Проверьте негативные сценарии вручную, потому что блокировка меняет состояние базы. Последовательность: неверный пароль, второй неверный, третий неверный с капчей, затем верный во время блокировки. После каждого шага смотрите `failed_attempts` и `locked_until` в базе. Для чистого повтора выполните `init_db.py` заново.

Сохраните коллекцию и окружение: меню коллекции → Export, формат Collection v2.1; окружение → Export. Положите файлы `consultations.postman_collection.json` и `local.postman_environment.json` в папку работы. Скриншоты результатов Collection Runner сохраните в `снимки`.

> [!PITFALL] Токен в окружении истёк
> Токен живёт ограниченное время. Если защищённые запросы начали отвечать `401`, повторно выполните вход: тест запишет новый токен. Не копируйте старый токен в коллекцию вручную, он содержит время выпуска.

### Шаг 12. Проверьте сценарии и соберите отчёт

Пройдите матрицу проверок от начала до конца на чистой базе. Каждая строка подтверждается ответом сервера, а не предположением.

| Проверка | Ожидание | Факт |
|---|---|---|
| Вход студента с верным паролем | 200, есть `token` |  |
| Вход с неверным паролем | 401, счётчик 1 |  |
| Вторая ошибка | 401, счётчик 2, есть капча |  |
| Неверная капча | 400 `CAPTCHA_INVALID` |  |
| Третья ошибка | 403 `ACCOUNT_LOCKED`, время заполнено |  |
| Вход во время блокировки | 403, пароль не проверяется |  |
| Вход после блокировки | 200, счётчик 0 |  |
| Заблокированный администратором | 403 `ACCOUNT_BLOCKED` |  |
| Запрос пользователей студентом | 403 `FORBIDDEN` |  |
| Чужой `studentId` | чужих записей нет |  |
| Чужой `teacherId` преподавателем | 403 `FORBIDDEN` |  |
| Дубль логина | 409 `LOGIN_TAKEN` |  |
| Удаление себя | 400 `CANNOT_DELETE_SELF` |  |
| Слот с активной бронью | 409 `SLOT_BUSY` |  |
| `/api/error-demo` | 500 `INTERNAL_ERROR` |  |
| Журнал `audit_log` | есть входы и изменения |  |

Отдельно проверьте, что пароль и хеш не попадают в ответы. Выполните поиск по сохранённым ответам Postman: строк `password`, `password_hash`, `passwordHash` быть не должно, кроме поля `password` во входе. Это быстрая проверка утечки, которую легко забыть.

Проверьте журнал. После серии входов и изменений в `audit_log` должны появиться строки с действием, пользователем и временем. Журнал не хранит пароль и токен. Если журнал пуст, обработчики не пишут события; добавьте запись в те же транзакции, что и изменение данных.

Соберите отчёт по структуре из следующего раздела. В выводе назовите три решения, которые дались не сразу: где понадобилась серверная проверка вместо клиентской, какое ограничение базы закрыло гонку и как был проверен IDOR.

## Требования к отчёту

Отчёт оформляется в Word или LibreOffice Writer, имя файла `ФИО_Практика_7.docx` или `ФИО_Практика_7.pdf`. Формат страницы: A4, поля 3 см слева, 1,5 см справа, по 2 см сверху и снизу, Times New Roman 14 пт, интервал 1,5, отступ первой строки 1,25 см. Заголовки оформляются стилями Heading 1 и Heading 2, таблицы стилем Table Grid, шапка таблицы выравнивается по центру, название таблицы ставится под таблицей.

Структура отчёта:

1. Цель работы и схема взаимодействия клиента, сервера и базы.
2. Состав базы: таблицы, ключи, ограничения, роли и связи.
3. Реализация входа: хеширование, токен, срок жизни, проверка на каждом запросе.
4. Счётчик неудач, капча и блокировка: состояния и переходы, таблица попыток.
5. Матрица доступа по ролям и проверка владения объектом.
6. CRUD пользователей: валидация, уникальность, транзакция, запрет удаления себя.
7. GET API: контракт, примеры запросов и ответов, JOIN и агрегация.
8. Единый формат ошибок и таблица статусов с доказательствами.
9. Коллекция Postman: папки, окружение, проверки, результаты Collection Runner.
10. Вывод: где клиентская проверка оказалась недостаточной, какое ограничение базы самое важное, какие ограничения у учебного решения.

В отчёт вставляются снимки ответов Postman и фрагменты кода, а не перепечатанные таблицы. Полный текст `app.py` выносится в приложение. Секретный ключ, пароли и токены на снимках замаскируйте.

## Что сдать

- `schema.sql` со схемой, ограничениями и исходными данными.
- `init_db.py`, создающий `consultations.db`.
- `app.py` с реализованными маршрутами входа, CRUD, слотов, записей и ошибок.
- `consultations.db` с состояниями после проверок.
- `consultations.postman_collection.json` и `local.postman_environment.json`.
- `ФИО_Практика_7.docx` или `ФИО_Практика_7.pdf` с отчётом и выводами.
- Снимки в папке `снимки`: вход, блокировка, капча, CRUD, слоты, записи, ошибка 500, результаты Collection Runner.

## Чек-лист выполнения работы

<table class="work-checklist">
<thead><tr><th>Пункт</th><th>Сделано</th><th>Осталось</th></tr></thead>
<tbody>
<tr><td>Папка <code>Практика_7</code> создана, расширения файлов видны</td><td><input type="checkbox" class="check-done" aria-label="Пункт 1 сделан"></td><td><input type="checkbox" class="check-left" aria-label="Пункт 1 остался"></td></tr>
<tr><td>Виртуальное окружение создано из <code>requirements.txt</code>, Flask установлен</td><td><input type="checkbox" class="check-done" aria-label="Пункт 2 сделан"></td><td><input type="checkbox" class="check-left" aria-label="Пункт 2 остался"></td></tr>
<tr><td>База <code>consultations.db</code> создана из <code>schema.sql</code>, количество строк совпало</td><td><input type="checkbox" class="check-done" aria-label="Пункт 3 сделан"></td><td><input type="checkbox" class="check-left" aria-label="Пункт 3 остался"></td></tr>
<tr><td>Сервер запускается по F5 и отвечает по адресу <code>http://127.0.0.1:5000</code></td><td><input type="checkbox" class="check-done" aria-label="Пункт 4 сделан"></td><td><input type="checkbox" class="check-left" aria-label="Пункт 4 остался"></td></tr>
<tr><td>Вход выдаёт подписанный токен, неверный пароль увеличивает счётчик</td><td><input type="checkbox" class="check-done" aria-label="Пункт 5 сделан"></td><td><input type="checkbox" class="check-left" aria-label="Пункт 5 остался"></td></tr>
<tr><td>Капча появляется после второй ошибки и проверяется на сервере</td><td><input type="checkbox" class="check-done" aria-label="Пункт 6 сделан"></td><td><input type="checkbox" class="check-left" aria-label="Пункт 6 остался"></td></tr>
<tr><td>Блокировка наступает после третьей ошибки и снимается по времени</td><td><input type="checkbox" class="check-done" aria-label="Пункт 7 сделан"></td><td><input type="checkbox" class="check-left" aria-label="Пункт 7 остался"></td></tr>
<tr><td>Роли проверяются на сервере, студент не читает чужие записи</td><td><input type="checkbox" class="check-done" aria-label="Пункт 8 сделан"></td><td><input type="checkbox" class="check-left" aria-label="Пункт 8 остался"></td></tr>
<tr><td>CRUD администратора работает, дубль логина даёт <code>409</code></td><td><input type="checkbox" class="check-done" aria-label="Пункт 9 сделан"></td><td><input type="checkbox" class="check-left" aria-label="Пункт 9 остался"></td></tr>
<tr><td>Удаление себя и удаление связанного пользователя обработаны</td><td><input type="checkbox" class="check-done" aria-label="Пункт 10 сделан"></td><td><input type="checkbox" class="check-left" aria-label="Пункт 10 остался"></td></tr>
<tr><td><code>GET /api/slots</code> отдаёт слоты и сводку, свободные не потеряны</td><td><input type="checkbox" class="check-done" aria-label="Пункт 11 сделан"></td><td><input type="checkbox" class="check-left" aria-label="Пункт 11 остался"></td></tr>
<tr><td><code>GET /api/bookings</code> ограничен ролью, чужие записи не видны</td><td><input type="checkbox" class="check-done" aria-label="Пункт 12 сделан"></td><td><input type="checkbox" class="check-left" aria-label="Пункт 12 остался"></td></tr>
<tr><td>Ошибки возвращаются в едином JSON, <code>500</code> без трассировки</td><td><input type="checkbox" class="check-done" aria-label="Пункт 13 сделан"></td><td><input type="checkbox" class="check-left" aria-label="Пункт 13 остался"></td></tr>
<tr><td>Коллекция Postman содержит пять папок и проверки 200, 401, 409, 500</td><td><input type="checkbox" class="check-done" aria-label="Пункт 14 сделан"></td><td><input type="checkbox" class="check-left" aria-label="Пункт 14 остался"></td></tr>
<tr><td>Коллекция и окружение выгружены, снимки и отчёт собраны</td><td><input type="checkbox" class="check-done" aria-label="Пункт 15 сделан"></td><td><input type="checkbox" class="check-left" aria-label="Пункт 15 остался"></td></tr>
</tbody>
</table>

## Критерии оценки

Оценка выставляется по шкале от 1 до 5.

- **5**: вход и блокировка работают по заданным правилам, капча проверяется на сервере и не раскрывает ответ, роли и владение проверены на каждом маршруте, IDOR не проходит, CRUD соблюдает уникальность и валидацию, GET API отдаёт JOIN и агрегацию без потери свободных слотов, ошибки едины, коллекция Postman содержит проверки 200, 401, 409, 500 и JSON-схему, отчёт полный.
- **4**: работа выполнена, но один сценарий проверен неполно: капча не проверена отдельным запросом, не показан чужой `studentId`, отсутствует одна проверка Postman или не все поля приведены к `camelCase`.
- **3**: вход работает без блокировки или капчи, права проверяются только по роли без владения, CRUD частично, GET API теряет свободные слоты или отдаёт `password_hash`, ошибки разного формата, коллекция содержит только успешные запросы.
- **2**: работа не выполнена или сервер не запускается на чистой папке.
- **1**: работа выполнена с использованием ИИ или скопирована полностью или частично, 1 балл без возможности исправления.

## Контрольные вопросы

<div class="selfcheck no-copy" markdown="1">

1. Чем аутентификация отличается от авторизации и почему одной проверки токена недостаточно?
2. Почему пароль хранится в виде хеша с солью, а не в виде зашифрованной строки?
3. Что произойдёт, если сервер будет возвращать ответ капчи вместе с вопросом?
4. Почему проверка «логин уже занят» перед вставкой не гарантирует уникальность?
5. Чем `401` отличается от `403` и какой статус выбрать для заблокированного аккаунта?
6. Как проверить IDOR, если у студента есть токен и известен идентификатор другого студента?
7. Зачем в запросе слотов нужен `LEFT JOIN` и где появляется `COALESCE`?
8. Почему коллекция Postman считается доказательством, а набор ручных кликов нет?

</div>
