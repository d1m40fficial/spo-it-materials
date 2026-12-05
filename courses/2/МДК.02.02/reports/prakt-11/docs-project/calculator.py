def apply_discount(total: float) -> float:
    if total >= 500:
        return total * 0.8
    if total >= 100:
        return total * 0.9
    return total
