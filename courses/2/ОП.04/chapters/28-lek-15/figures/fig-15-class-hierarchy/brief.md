# Figure brief: fig-15-class-hierarchy

Интерактивное дерево классов товаров: нажатие класса показывает, что он наследует, переопределяет и добавляет.

- **Course / chapter / position:** ОП.04, лекция 15, Fig 1
- **Size:** Visualise, интерактивный HTML
- **Reader:** читатель 2 курса, разбирающий базовый класс, наследников и переопределение методов.

## The idea it must make obvious
Иерархия Product, Book, Pen и DiscountedBook показывает, что наследник не копирует код родителя, а получает доступ к его полям и методам. В карточке видно, какие методы унаследованы без изменений, какие переопределены, какие добавлены и где вызывается super().

## Classes and card text
| Класс | Наследует | Переопределяет | Добавляет | Вызов super |
|---|---|---|---|---|
| Product | object | нет | name, price, __init__, describe, with_discount | не используется |
| Book | name, price, with_discount | describe | author, __init__ | super().__init__(name, price) |
| Pen | name, price, with_discount | describe | color, __init__ | super().__init__(name, price) |
| DiscountedBook | name, price, author, with_discount, основа Book.describe | describe | discount, final_price | super().__init__ в конструкторе и super().describe() в описании |

## Interaction
- Нажатие на класс в дереве выделяет его и обновляет карточку.
- Карточка показывает путь наследования, список наследуемых и переопределяемых методов, новые поля и вызов super.
- Стрелки клавиатуры переключают классы по кругу, счётчик показывает номер из четырёх.

## Card text
- **Fig:** Fig 1
- **Title:** Иерархия классов товаров
- **Hint:** Нажимайте класс: карточка показывает, что он наследует и переопределяет.
- **Caption:** Нажимайте класс: карточка показывает, что он наследует и переопределяет.
