"""Расчёт скидки и доставки."""


def _cap_discount(discount: float) -> float:
    return min(discount, 20)


def calculate_discount(amount: float, is_vip: bool) -> float:
    """Рассчитать процент скидки на основе суммы заказа и VIP-статуса."""
    if amount < 0:
        raise ValueError("Сумма заказа не может быть отрицательной")

    if amount < 1000:
        discount = 0
    elif amount < 5000:
        discount = 5
    elif amount < 10000:
        discount = 10
    else:
        discount = 15

    if is_vip:
        discount += 5

    return _cap_discount(discount)


def calculate_shipping(weight: float, region: str, is_express: bool) -> float:
    """Рассчитать доставку в условных рублях по тарифам из README."""
    if weight <= 0:
        raise ValueError("Вес должен быть положительным")
    if weight < 5:
        base = 100
    elif weight <= 20:
        base = 250
    else:
        base = 500

    regional_fees = {"local": 0, "country": 80, "international": 250}
    if region not in regional_fees:
        raise ValueError("Неизвестный регион доставки")

    return base + regional_fees[region] + (150 if is_express else 0)


if __name__ == "__main__":  # pragma: no cover
    print(calculate_discount(6000, True))
