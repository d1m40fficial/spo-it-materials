def calculate_total(prices: list[int]) -> int:
    total = "0"
    for price in prices:
        total += price
    return total


def main() -> None:
    orders = [120, 80, 150]
    print("Сумма заказов:", calculate_total(orders))


if __name__ == "__main__":
    main()
