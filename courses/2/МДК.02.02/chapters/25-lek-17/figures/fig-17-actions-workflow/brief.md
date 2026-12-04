# Figure brief: fig-17-actions-workflow

Устройство workflow GitHub Actions: событие, job, runner, шаги, секреты.

- **Course / chapter / position:** МДК.02.02 · Лекция 17 · Fig 2
- **Reader:** читает раздел о структуре workflow.

## The idea it must make obvious
Workflow запускается событием, job выполняется на runner, шаги идут по порядку, секреты подставляются из настроек.

## Truth
- on: push;
- jobs.test;
- runs-on: ubuntu-latest;
- steps: checkout, setup-python;
- secrets.TOKEN.

## Interaction
- Клик по части workflow показывает описание.
- Readout: выбранная часть.

## Card text
- **Fig:** Fig 2
- **Title:** Workflow Actions
- **Hint:** Нажмите часть
- **Caption:** Событие запускает job, job выполняется на runner, шаги идут по порядку, секреты не хранятся в YAML.
