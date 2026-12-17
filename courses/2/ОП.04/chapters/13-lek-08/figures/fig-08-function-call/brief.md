# Figure brief: fig-08-function-call

Шаги вызова функции apply_discount(1200, 10): карточки показывают аргументы, локальные переменные и результат, а стек вызовов показывает момент входа в функцию и возврата.

- **Course / chapter / position:** ОП.04 · Лекция 8 «Функции и модули» · Fig 1
- **Size:** Visualise, интерактивный HTML
- **Reader:** видит объявление функции с параметрами и хочет проследить, что происходит при вызове и возврате.

## The idea it must make obvious
Аргументы связываются с параметрами при входе в функцию, тело выполняется строка за строкой в собственном кадре, локальные имена существуют только внутри кадра, а return завершает вызов и передаёт значение в место вызова.

## Truth (the call)
Код:

    def apply_discount(subtotal, discount):
        if subtotal < 1000:
            return subtotal
        discount_value = subtotal * discount / 100
        return subtotal - discount_value

    total = apply_discount(1200, 10)

| Шаг | Строка | Аргументы и параметры | Локальные переменные | Результат | Стек |
|---|---|---|---|---|
| 0 | total = apply_discount(1200, 10) | вызов не начат | кадра нет | ожидание | пуст |
| 1 | def apply_discount(subtotal, discount) | subtotal = 1200, discount = 10 | пока пусто | вызов выполняется | кадр apply_discount |
| 2 | if subtotal < 1000 | subtotal = 1200, discount = 10 | пока пусто | условие ложно, 1200 < 1000 неверно | кадр apply_discount |
| 3 | discount_value = subtotal * discount / 100 | subtotal = 1200, discount = 10 | discount_value = 120.0 | вычисление скидки | кадр apply_discount |
| 4 | return subtotal - discount_value | subtotal = 1200, discount = 10 | discount_value = 120.0 | 1200 - 120.0 = 1080.0 | кадр apply_discount |
| 5 | total = apply_discount(1200, 10) | кадр закрыт | имена исчезли | total = 1080.0 | пуст |

## Interaction
- Кнопка «Шаг» переводит к следующей строке выполнения, кнопка «Назад» возвращает на предыдущий шаг, «Сброс» начинает заново.
- Текущая строка кода подсвечена.
- Readout: «шаг N из 6», номер строки.
- Карточка результата выделяется на последнем шаге.

## Card text
- **Fig:** Fig 1
- **Title:** Вызов функции apply_discount(1200, 10)
- **Hint:** Нажмите «Шаг», чтобы выполнить вызов по строкам.
- **Caption:** Пройдите вызов: карточка показывает аргументы, локальные переменные и результат.
