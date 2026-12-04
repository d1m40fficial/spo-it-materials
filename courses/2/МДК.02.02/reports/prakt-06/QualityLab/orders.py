import os
from typing import List


def calculate_discount(total, items=[]):
    if total == None:
        return 0
    if total > 500:
        discount = total * 0.2
    elif total > 100:
        discount = total * 0.1
    else:
        discount = 0
    items.append(total)
    return discount


def format_total(total):
    return f"Итого: {total} рублей, скидка: {calculate_discount(total)} рублей, к оплате: {total - calculate_discount(total)} рублей"
