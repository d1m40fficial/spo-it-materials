# Figure brief: fig-18-docstring

Анатомия docstring: назначение, параметры, результат, исключения.

- **Course / chapter / position:** МДК.02.02 · Лекция 18 · Fig 1
- **Reader:** читает раздел о docstring функции.

## The idea it must make obvious
Docstring объясняет контракт функции: что делает, какие параметры, что возвращает и какие ошибки возможны. Он не пересказывает строки кода.

## Truth
- summary: одно предложение;
- params: `total`, сумма в рублях;
- returns: сумма после скидки;
- raises: `ValueError` при отрицательной сумме.

## Interaction
- Клик по строке подсвечивает часть docstring.
- Readout: выбранная часть.

## Card text
- **Fig:** Fig 1
- **Title:** Анатомия docstring
- **Hint:** Нажмите строку
- **Caption:** Docstring описывает контракт функции, а не пересказывает код.
