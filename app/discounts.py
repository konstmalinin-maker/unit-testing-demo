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
