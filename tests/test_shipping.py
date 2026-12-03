from itertools import product

import pytest

from app.discounts import calculate_shipping


# All 18 triples also cover every pair. Expected values are independent tariff data.
EXAMPLES = list(
    product(
        [(2, 100), (10, 250), (25, 500)],
        [("local", 0), ("country", 80), ("international", 250)],
        [(False, 0), (True, 150)],
    )
)


@pytest.mark.parametrize("mass,zone,speed", EXAMPLES)
def test_shipping_combinations(mass, zone, speed):
    weight, weight_tariff = mass
    region, region_tariff = zone
    express, express_tariff = speed
    assert calculate_shipping(weight, region, express) == (
        weight_tariff + region_tariff + express_tariff
    )


@pytest.mark.parametrize("weight,expected", [(0.01, 100), (1, 100), (4.99, 100), (5, 250), (20, 250), (20.01, 500)])
def test_shipping_boundaries(weight, expected):
    assert calculate_shipping(weight, "local", False) == expected


@pytest.mark.parametrize("weight", [-0.01, 0])
def test_shipping_invalid_weight(weight):
    with pytest.raises(ValueError) as error:
        calculate_shipping(weight, "country", False)
    assert str(error.value) == "Вес должен быть положительным"


def test_shipping_unknown_region():
    with pytest.raises(ValueError) as error:
        calculate_shipping(2, "moon", True)
    assert str(error.value) == "Неизвестный регион доставки"
