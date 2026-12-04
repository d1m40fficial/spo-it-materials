def apply_discount(total: float) -> float:
    if total >= 500:
        return total * 0.8
    if total >= 100:
        return total * 0.9
    return total


def main() -> None:
    print("Сумма к оплате:", apply_discount(650))


if __name__ == "__main__":
    main()
