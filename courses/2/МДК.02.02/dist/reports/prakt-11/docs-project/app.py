from calculator import apply_discount


def main() -> None:
    total = 650
    print("Сумма к оплате:", apply_discount(total))


if __name__ == "__main__":
    main()
