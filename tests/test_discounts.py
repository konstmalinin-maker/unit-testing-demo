import pytest

from app.discounts import _cap_discount, calculate_discount


def test_regular_customer_small_order():
    assert calculate_discount(500, False) == 0


def test_vip_customer_large_order():
    assert calculate_discount(15000, True) == 20


def test_negative_amount_raises_error():
    with pytest.raises(ValueError) as error:
        calculate_discount(-100, False)
    assert str(error.value) == "Сумма заказа не может быть отрицательной"


@pytest.mark.parametrize(
    "amount,is_vip,expected",
    [
        (0, False, 0),
        (999.99, False, 0),
        (1000.0, False, 5),
        (4999.99, False, 5),
        (5000.0, False, 10),
        (9999.99, False, 10),
        (10000.0, False, 15),
        (10000.0, True, 20),
        (500.0, True, 5),
        (1000.0, True, 10),
        (5000.0, True, 15),
    ],
)
def test_boundary_values(amount, is_vip, expected):
    assert calculate_discount(amount, is_vip) == expected


@pytest.mark.parametrize("value,expected", [(19, 19), (20, 20), (25, 20)])
def test_cap_discount_explicitly(value, expected):
    assert _cap_discount(value) == expected
