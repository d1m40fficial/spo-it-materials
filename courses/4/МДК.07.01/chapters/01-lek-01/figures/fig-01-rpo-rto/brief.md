# Figure brief: fig-01-rpo-rto

Два ползунка задают допустимую потерю данных и допустимый простой, а карточка показывает стратегию копирования, её требования, цену и слабое место.

- **Course / chapter / position:** МДК.07.01 · Лекция 1 · Fig 2 of the chapter
- **Size:** Widget (two inputs, four outcome states)
- **Reader:** знает, что RPO измеряет допустимую потерю данных, а RTO время возврата сервиса. Считает, что частота дампа задаёт оба показателя.

## The idea it must make obvious

RPO и RTO это независимые требования, а стратегия выбирается по более строгому из них. Частый дамп снижает потерю данных, но не сокращает время восстановления: RTO зависит от процедуры, второго сервера и тренировок. Каждое ужесточение требования поднимает цену: диск, журнал, второй сервер, дежурство.

## Truth (the model)

- states: ночной дамп; дамп плюс двоичный журнал; реплика и журнал; синхронная репликация с переключением.
- rule: the strategy level is the maximum of the RPO level and the RTO level, so a strict requirement in one dimension raises the whole plan.
- concrete values: RPO steps are 24 hours, 6 hours, 1 hour, 15 minutes, 1 minute; RTO steps are 8 hours, 4 hours, 2 hours, 1 hour, 30 minutes.
- price scale: 1 to 4, an educational comparison, not a vendor tariff.
- the opening state is RPO 24 hours and RTO 8 hours, because the lecture starts from the simplest scheme and then tightens it.

## Interaction

- **Pointer and keyboard:** two range inputs with visible labels and current values; the card is an `aria-live` region.
- **Readout:** strategy number, name, price badge, what it gives, what it needs, price description and weak point change together.
- **Reduced motion:** no animation; the values update immediately.

## Card text

- **Title:** Два требования задают стратегию и её цену
- **Hint:** Карточка выбирает стратегию по более строгому из двух требований. Шкала цены условная, для сравнения вариантов, а не тариф.
- **States:** Ночной дамп на отдельный диск · Дамп плюс двоичный журнал · Реплика и журнал · Синхронная репликация и переключение
- **Rows:** Что даёт · Что нужно · Цена · Слабое место

## How the chapter uses it

Before: "RPO показывает, сколько данных допустимо потерять, RTO показывает, за сколько база должна снова обслуживать пользователей." After: "Ползунки показывают, что снижение RTO до получаса требует не более частого дампа, а второго сервера и отрепетированного переключения."

## Done when

- the HTML opens without external dependencies and stays light in both page themes;
- both sliders update the card and the labels;
- at 390 px the controls stack and there is no horizontal scroll;
- the wording matches the lecture and has no long dashes.
