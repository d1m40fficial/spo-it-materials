# Figure brief: fig-08-dependency-tree

Дерево зависимостей: app, requests и четыре транзитивные библиотеки.

- **Course / chapter / position:** МДК.02.02 · Лекция 8 · Fig 1
- **Reader:** читает раздел о прямых и транзитивных зависимостях.

## The idea it must make obvious
Прямая зависимость указана в проекте. Транзитивные приходят вместе с ней. Их версии тоже влияют на сборку.

## Truth
- app зависит от requests;
- requests зависит от urllib3, certifi, idna, charset-normalizer;
- все версии фиксируются в lock-файле.

## Interaction
- Клик по узлу показывает тип и версию.
- Readout: выбранный пакет.

## Card text
- **Fig:** Fig 1
- **Title:** Дерево зависимостей
- **Hint:** Нажмите пакет
- **Caption:** Прямая зависимость тянет транзитивные. Их версии тоже нужно фиксировать.
