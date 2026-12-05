-- Учебная база сервиса записи на консультации.
-- Скрипт создаёт шесть таблиц, ограничения и сырые данные для проверки API.
-- Пароли в базе хранятся хешами: Admin12345, Teacher12345, Student12345.
-- Эти пароли учебные и приведены только для входа на локальном стенде.

PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS audit_log;
DROP TABLE IF EXISTS bookings;
DROP TABLE IF EXISTS slots;
DROP TABLE IF EXISTS students;
DROP TABLE IF EXISTS teachers;
DROP TABLE IF EXISTS users;

CREATE TABLE users (
  id INTEGER PRIMARY KEY,
  login TEXT NOT NULL UNIQUE,
  email TEXT NOT NULL UNIQUE,
  password_hash TEXT NOT NULL,
  full_name TEXT NOT NULL,
  role TEXT NOT NULL CHECK (role IN ('student', 'teacher', 'admin')),
  is_blocked INTEGER NOT NULL DEFAULT 0 CHECK (is_blocked IN (0, 1)),
  failed_attempts INTEGER NOT NULL DEFAULT 0 CHECK (failed_attempts >= 0),
  locked_until TEXT,
  created_at TEXT NOT NULL
);

CREATE TABLE teachers (
  id INTEGER PRIMARY KEY,
  user_id INTEGER NOT NULL UNIQUE REFERENCES users(id) ON DELETE RESTRICT,
  subject TEXT NOT NULL,
  room TEXT NOT NULL
);

CREATE TABLE students (
  id INTEGER PRIMARY KEY,
  user_id INTEGER NOT NULL UNIQUE REFERENCES users(id) ON DELETE RESTRICT,
  group_name TEXT NOT NULL
);

CREATE TABLE slots (
  id INTEGER PRIMARY KEY,
  teacher_id INTEGER NOT NULL REFERENCES teachers(id) ON DELETE RESTRICT,
  starts_at TEXT NOT NULL,
  ends_at TEXT NOT NULL,
  room TEXT NOT NULL,
  is_open INTEGER NOT NULL DEFAULT 1 CHECK (is_open IN (0, 1)),
  UNIQUE (teacher_id, starts_at),
  CHECK (ends_at > starts_at)
);

CREATE TABLE bookings (
  id INTEGER PRIMARY KEY,
  slot_id INTEGER NOT NULL REFERENCES slots(id) ON DELETE RESTRICT,
  student_id INTEGER NOT NULL REFERENCES students(id) ON DELETE RESTRICT,
  status TEXT NOT NULL CHECK (status IN ('booked', 'cancelled', 'attended')),
  created_at TEXT NOT NULL,
  UNIQUE (slot_id, student_id)
);

-- На один слот допускается только одна активная запись.
-- Отменённые записи остаются в истории и не мешают новой брони.
CREATE UNIQUE INDEX one_active_booking ON bookings(slot_id) WHERE status = 'booked';

CREATE TABLE audit_log (
  id INTEGER PRIMARY KEY,
  user_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
  action TEXT NOT NULL,
  entity TEXT,
  entity_id INTEGER,
  details TEXT,
  created_at TEXT NOT NULL
);

INSERT INTO users
  (id, login, email, password_hash, full_name, role, is_blocked, failed_attempts, locked_until, created_at)
VALUES
  (1, 'admin', 'admin@college.ru',
   'pbkdf2:sha256:600000$c011d5d80dcef250$702a503f6a882d572e8223560baf6c71a6b5034c79c1caed49de4943f3bdf0a6',
   'Администратор Системы', 'admin', 0, 0, NULL, '2026-11-01T08:00:00'),
  (2, 'ivanova', 'a.ivanova@college.ru',
   'pbkdf2:sha256:600000$19c3cf20d99c23df$d2652d459edf5a4dee4dc4a1c5b6ed9cbf9649218b66a0d227c83507caa15228',
   'Иванова Анна Петровна', 'teacher', 0, 0, NULL, '2026-11-01T08:05:00'),
  (3, 'petrov', 'i.petrov@college.ru',
   'pbkdf2:sha256:600000$44d08586c741fbd2$d110a7f1cd66d92a513657ab091777bd467813c32a2598a1e36a48822b4c4129',
   'Петров Илья Сергеевич', 'teacher', 0, 0, NULL, '2026-11-01T08:10:00'),
  (4, 'belov', 'a.belov@college.ru',
   'pbkdf2:sha256:600000$24d93435f5a9498e$eafcca1fa010e5e0d71a3dc0cf07b485794a9d2e81f65d4bdd6b8c886bd9ab29',
   'Белов Артём', 'student', 0, 0, NULL, '2026-11-01T08:15:00'),
  (5, 'guseva', 'm.guseva@college.ru',
   'pbkdf2:sha256:600000$3a3b60b7107f5372$6ebd92a36f7c94e79d52530c1bbc150533ac67afd51abda286584da29214b65a',
   'Гусева Мария', 'student', 0, 0, NULL, '2026-11-01T08:20:00'),
  (6, 'drozdov', 'n.drozdov@college.ru',
   'pbkdf2:sha256:600000$a8ff743ab3a1f163$c9777ddafb6ec6d2ab55570f721a9ac6d52afdaee1af7f011392ebe03d30d7e9',
   'Дроздов Никита', 'student', 0, 0, NULL, '2026-11-01T08:25:00'),
  (7, 'ershova', 'p.ershova@college.ru',
   'pbkdf2:sha256:600000$40d3a10df3228b2a$e36a958e90132bab3abf1085bee9a7ec4af2a1e4e4e5395e1ec2213cff6f495e',
   'Ершова Полина', 'student', 1, 0, NULL, '2026-11-01T08:30:00');

INSERT INTO teachers (id, user_id, subject, room) VALUES
  (1, 2, 'Базы данных', '214'),
  (2, 3, 'Проектирование ИС', '118');

INSERT INTO students (id, user_id, group_name) VALUES
  (1, 4, 'ИС-31'),
  (2, 5, 'ИС-31'),
  (3, 6, 'ИС-21'),
  (4, 7, 'ИС-31');

INSERT INTO slots (id, teacher_id, starts_at, ends_at, room, is_open) VALUES
  (1, 1, '2026-12-08T14:30:00', '2026-12-08T15:00:00', '214', 1),
  (2, 1, '2026-12-08T15:10:00', '2026-12-08T15:40:00', '214', 1),
  (3, 1, '2026-12-09T14:30:00', '2026-12-09T15:00:00', '214', 1),
  (4, 1, '2026-12-09T15:10:00', '2026-12-09T15:40:00', '214', 1),
  (5, 2, '2026-12-08T10:00:00', '2026-12-08T10:30:00', '118', 1),
  (6, 2, '2026-12-09T10:00:00', '2026-12-09T10:30:00', '118', 1),
  (7, 2, '2026-12-09T11:00:00', '2026-12-09T11:30:00', '302', 1),
  (8, 2, '2026-12-10T10:00:00', '2026-12-10T10:30:00', '118', 0);

INSERT INTO bookings (id, slot_id, student_id, status, created_at) VALUES
  (1, 1, 1, 'booked', '2026-12-05T09:00:00'),
  (2, 2, 2, 'booked', '2026-12-05T09:10:00'),
  (3, 5, 3, 'booked', '2026-12-05T09:20:00'),
  (4, 1, 3, 'cancelled', '2026-12-04T16:40:00');
