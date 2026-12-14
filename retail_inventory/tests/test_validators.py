
import pytest

from inventory.validators import (
    validate_product,
    validate_inventory,
)


def test_valid_product(sample_products):
    assert validate_product(sample_products[0]) is True


def test_negative_price_is_rejected(sample_products):
    product = sample_products[0].copy()
    product["price"] = -100

    with pytest.raises(ValueError):
        validate_product(product)


def test_zero_price_is_rejected(sample_products):
    product = sample_products[0].copy()
    product["price"] = 0

    with pytest.raises(ValueError):
        validate_product(product)


def test_negative_quantity_is_rejected(sample_products):
    product = sample_products[0].copy()
    product["quantity"] = -5

    with pytest.raises(ValueError):
        validate_product(product)


def test_duplicate_product_id_is_rejected(sample_products):
    duplicate_products = [
        sample_products[0].copy(),
        sample_products[1].copy(),
    ]

    duplicate_products[1]["product_id"] = "P101"

    with pytest.raises(ValueError, match="Duplicate product ID"):
        validate_inventory(duplicate_products)
