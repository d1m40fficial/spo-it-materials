# script.md: lek-17-release

Mode: motion
Aspect: 16:9
Audience: technical
Max duration: 180
Style: style.json
Voice: onecore:Pavel
Captions: on
Music: synth:warm
Music level: -21
Sound effects: subtle

## Narration
- s01: У меня собирается, это не свойство проекта, а свойство одной машины. На другой нет зависимости, другая версия SDK, другие переменные. Релиз это воспроизводимый артефакт, а не папка с файлами.
- s02: Воспроизводимая сборка фиксирует версии зависимостей, команду сборки и окружение. Один скрипт должен собирать проект с нуля. Результат это артефакт с версией и происхождением.
- s03: Semver: major, minor, patch. Major означает несовместимое изменение, minor новую функциональность, patch исправление. Номер версии это обещание совместимости.
- s04: Changelog пишут для человека: что добавили, что исправили, что сломали. Артефакт связывают с коммитом и сборкой. Если непонятно, из чего собран файл, его нельзя поддерживать.
- s05: Проверка установки на чистой среде: распаковать, установить, запустить, пройти главный сценарий. Чек-лист релиза: версия, changelog, артефакт, установка, откат.
- s06: Релиз это обещание, что артефакт соберётся и установится снова. Сначала воспроизводимость, потом номер версии.

## Scenes
| id | start | end | visual | note |
|---|---|---|---|---|
| s01 | 0.00 | 15.87 | graphic: graphics/world.html | my machine |
| s02 | 15.87 | 29.47 | graphic: graphics/world.html | build |
| s03 | 29.47 | 43.40 | graphic: graphics/world.html | semver |
| s04 | 43.40 | 58.00 | graphic: graphics/world.html | changelog |
| s05 | 58.00 | 72.27 | graphic: graphics/world.html | install |
| s06 | 72.27 | 81.43 | graphic: graphics/world.html | takeaway |

## Sound
- @s01+2.0: pop 0.6
- @s01+8.0: impact 0.7
- @s02+3.0: chime 0.6
- @s03+3.0: whoosh 0.6
- @s04+3.0: pop 0.6
- @s05+3.0: chime 0.6
