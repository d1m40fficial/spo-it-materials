from orders import format_total
from orders import calculate_discount


def main():
    total = 650
    print(format_total(total))
    print("Скидка:", calculate_discount(total))
    unused = 42


if __name__ == "__main__":
    main()
