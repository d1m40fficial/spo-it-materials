# Figure brief: fig-03-configurations

Переключатель Debug и Release: что меняется в выходной папке, символах и оптимизации.

- **Course / chapter / position:** МДК.02.02 · Лекция 3 · Fig 2
- **Reader:** читает раздел о конфигурациях сборки.

## The idea it must make obvious
Debug и Release это два режима одной сборки. Меняются выходная папка, отладочные символы, оптимизация и константы.

## Truth
- Debug: `bin/Debug/net10.0`, PDB есть, оптимизация выключена, константа DEBUG.
- Release: `bin/Release/net10.0`, PDB обычно нет, оптимизация включена, константа RELEASE.

## Interaction
- Кнопки Debug/Release переключают карточки.
- Readout: выбранная конфигурация.

## Card text
- **Fig:** Fig 2
- **Title:** Debug и Release
- **Hint:** Переключите конфигурацию
- **Caption:** Debug нужна для разработки, Release для выпуска. Проверяйте поведение в той конфигурации, в которой будете сдавать.
