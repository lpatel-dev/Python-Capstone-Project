
import pytest

from inventory.inventory_operations import (
    add_product,
    update_product,
    delete_product,
)
from inventory.inventory_operations import load_inventory


def test_add_product(sample_products):
    new_product = {
        "product_id": "P111",
        "product_name": "Monitor",
        "category": "Electronics",
        "price": 12000,
        "quantity": 10,
        "min_stock": 3,
        "store_id": "S01",
    }

    add_product(sample_products, new_product)

    assert len(sample_products) == 4
    assert sample_products[-1]["product_id"] == "P111"


def test_add_duplicate_product(sample_products):
    duplicate = sample_products[0].copy()

    with pytest.raises(ValueError, match="already exists"):
        add_product(sample_products, duplicate)


def test_update_product(sample_products):
    updated = update_product(
        sample_products,
        "P101",
        {"price": 57000, "quantity": 12},
    )

    assert updated["price"] == 57000
    assert updated["quantity"] == 12


def test_update_invalid_product(sample_products):
    with pytest.raises(ValueError):
        update_product(
            sample_products,
            "P101",
            {"price": -100},
        )

    # Original data must remain unchanged after failed validation.
    assert sample_products[0]["price"] == 55000


def test_delete_product(sample_products):
    deleted = delete_product(sample_products, "P102")

    assert deleted["product_id"] == "P102"
    assert len(sample_products) == 2


def test_delete_unknown_product(sample_products):
    with pytest.raises(ValueError):
        delete_product(sample_products, "P999")



def test_load_inventory_from_csv(tmp_path):
    csv_file = tmp_path / "inventory.csv"

    csv_file.write_text(
        "product_id,product_name,category,price,quantity,min_stock,store_id\n"
        "P201,Monitor,Electronics,12000,10,3,S01\n",
        encoding="utf-8",
    )

    products = load_inventory(csv_file)

    assert len(products) == 1
    assert products[0]["product_id"] == "P201"
    assert products[0]["price"] == 12000
    assert products[0]["quantity"] == 10


def test_load_missing_csv_file(tmp_path):
    missing_file = tmp_path / "missing.csv"

    with pytest.raises(FileNotFoundError):
        load_inventory(missing_file)
