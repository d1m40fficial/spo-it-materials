# Figure brief: fig-08-scope

Кликабельные области видимости вложенного примера: глобальная область, функция order_total, вложенная функция with_fee и встроенные имена Python. Карточка показывает, какие имена видны из выбранной области.

- **Course / chapter / position:** ОП.04 · Лекция 8 «Функции и модули» · Fig 2
- **Size:** Visualise, интерактивный HTML
- **Reader:** прочитал про локальные и глобальные имена и проверяет, откуда видно каждое имя.

## The idea it must make obvious
Имя ищется от ближайшей области к внешней: локальные, объемлющие, глобальные, встроенные. Локальные имена одной функции не видны в другой, вложенная функция читает имена объемлющей, а глобальные и встроенные имена доступны на внешних уровнях. Ближайшее найденное имя перекрывает остальные.

## Truth (the scopes)
Код примера:

    rate = 0.2

    def order_total(subtotal, discount=10):
        fee = 50
        def with_fee(amount):
            return (amount - amount * discount / 100) + fee + rate
        return with_fee(subtotal)

    total = order_total(1200)

| Область | Свои имена | Видны отсюда | Не видны |
|---|---|---|---|
| Глобальная (модуль) | rate, order_total, total | rate, order_total, total; print, len, min, max | subtotal, discount, fee, with_fee, amount |
| order_total() | subtotal, discount, fee, with_fee | subtotal, discount, fee, with_fee; rate, order_total, total; print, len, min, max | amount |
| with_fee() | amount | amount; subtotal, discount, fee, with_fee; rate, order_total, total; print, len, min, max | нет |
| Встроенные имена Python | print, len, min, max | print, len, min, max из любой области, пока их не перекрыли | нет |

Значение rate = 0.2, fee = 50, discount = 10, вызов order_total(1200) даёт amount = 1200 и возвращает 1200 - 120 + 50 + 0.2 = 1130.2.

## Interaction
- Четыре кликабельные области: глобальная, order_total, with_fee, встроенные имена.
- Выбор области обновляет карточку: описание, видимые имена по группам, невидимые имена.
- Стрелки клавиатуры вверх и вниз переключают область, когда фокус на кнопке области.
- Readout: название выбранной области и её номер.

## Card text
- **Fig:** Fig 2
- **Title:** Области видимости и доступность имён
- **Hint:** Нажимайте область: карточка показывает, какие имена видны.
- **Caption:** Нажимайте область: карточка показывает, какие имена видны.
