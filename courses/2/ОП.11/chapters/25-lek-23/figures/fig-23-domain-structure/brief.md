# Figure brief: fig-23-domain-structure

Кликабельная карта домена: восемь объектов (контроллер домена, подразделения пользователей и компьютеров, GPO, учётная запись, группа, общая папка, принтер). Нажатие на объект меняет карточку с ролью, связями, примером и типичной ошибкой; связанные объекты подсвечиваются.

- **Course / chapter / position:** ОП.11 · Лекция 23 «Сетевые ОС и домены» · Fig 1 of the chapter
- **Size:** Widget (map of eight objects, one detail card)
- **Reader:** прочитал о рабочей группе, домене, контроллере, подразделениях и группах. Ещё путает контейнер OU с группой доступа и не видит, на что влияет объект.

## The idea it must make obvious

Домен это набор объектов каталога со связями. Контроллер хранит каталог и проверяет вход. Подразделения организуют управление и область политик, GPO хранит настройки, группы выдают права на общие папки и принтеры. Учётная запись получает права не сама по себе, а через членство в группе и доменные механизмы.

## Truth (the model)

- objects: dc, ou-users, ou-computers, gpo, user, group, share, printer.
- rule: each object has роль, связи, пример and типичная ошибка.
- links: DC связан с DNS, OU и клиентами; OU связан с GPO и объектами; пользователь входит в группу; группа получает права на общую папку и принтер.
- the opening state is DC, then the reader explores OU, GPO, user, group and resources.

## Interaction

- **Pointer and keyboard:** восемь кнопок объектов с `aria-pressed`; карточка является `aria-live` регионом, фокус остаётся видимым.
- **Readout:** название, бейдж, роль, связи, пример и ошибка меняются вместе; связанные объекты получают рамку.
- **Reduced motion:** анимаций нет, виджет одинаково работает при `prefers-reduced-motion`.

## Card text

- **Title:** Структура домена: выберите объект
- **Hint:** Нажимайте объект на карте: карточка показывает его роль, связи в домене, пример и типичную ошибку.
- **Objects:** Контроллер домена · OU Пользователи · OU Компьютеры · GPO · Учётная запись · Группа · Общая папка · Принтер
- **Rows:** Роль · Связи · Пример · Ошибка

## How the chapter uses it

Before: описание OU, групп безопасности, областей действия и схемы AGDLP. After: «Рассмотрите схему по объектам» и разбор, чем контейнер отличается от группы и как группа связывает пользователя с ресурсом.

## Done when

- the HTML opens without external dependencies and stays light in both page themes;
- all eight buttons change the card and keyboard focus remains visible;
- at 390 px the map folds into two columns and there is no horizontal scroll;
- the wording matches the lecture and has no long dashes.
