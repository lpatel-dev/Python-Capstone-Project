
import pytest

from inventory.calculations import (
    calculate_stock_value,
    calculate_total_inventory_value,
    calculate_average_price,
    calculate_total_quantity,
    calculate_category_value,
    classify_stock
)



def test_calculate_stock_value():
    assert calculate_stock_value(500, 10) == 5000


def test_calculate_total_inventory_value():
    products = [
        {"price": 500, "quantity": 10},
        {"price": 100, "quantity": 5},
        {"price": 200, "quantity": 3},
    ]

    assert calculate_total_inventory_value(products) == 6100


def test_calculate_average_price():
    products = [
        {"price": 100, "quantity": 5},
        {"price": 200, "quantity": 3},
    ]

    assert calculate_average_price(products) == 150


def test_average_price_for_empty_inventory():
    assert calculate_average_price([]) == 0


def test_calculate_total_quantity():
    products = [
        {"price": 100, "quantity": 5},
        {"price": 200, "quantity": 3},
    ]

    assert calculate_total_quantity(products) == 8


def test_calculate_category_value():
    products = [
        {"price": 500, "quantity": 2, "category": "Electronics"},
        {"price": 100, "quantity": 3, "category": "Groceries"},
        {"price": 200, "quantity": 1, "category": "Electronics"},
    ]

    result = calculate_category_value(products)

    assert result == {
        "Electronics": 1200,
        "Groceries": 300,
    }

    def test_total_quantity(sample_products):
        assert calculate_total_quantity(sample_products) == 68


@pytest.mark.parametrize(
    "quantity, min_stock, expected",
    [
        (0, 5, "OUT_OF_STOCK"),
        (2, 5, "LOW_STOCK"),
        (5, 5, "LOW_STOCK"),
        (6, 5, "AVAILABLE"),
        (20, 5, "AVAILABLE"),
    ],
)
def test_classify_stock(quantity, min_stock, expected):
    assert classify_stock(quantity, min_stock) == expected
