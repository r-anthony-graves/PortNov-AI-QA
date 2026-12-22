from typing import Any, Callable

import pytest
from playwright.sync_api import Page

from ai_qa.pages.nop_store_page import NopStorePage


@pytest.fixture()
def store_data(load_test_data: Callable[[str], dict[str, Any]]) -> dict[str, Any]:
    return load_test_data("nop_store")


@pytest.fixture()
def store(page: Page, store_data: dict[str, Any]) -> NopStorePage:
    store = NopStorePage(page, store_data["url"])
    store.open()
    return store


def test_user_can_open_nikon_camera_from_electronics(
    store: NopStorePage, store_data: dict[str, Any]
) -> None:
    data = store_data["navigation"]

    store.open_category(data["category"])
    store.open_subcategory(data["subcategory"])
    store.open_product(data["product"])

    assert store.displayed_product_name() == data["product"]


def test_user_can_find_product_by_search(
    store: NopStorePage, store_data: dict[str, Any]
) -> None:
    data = store_data["search"]

    store.search(data["term"])

    assert data["expected_product"] in store.listed_products()


def test_user_can_add_product_to_cart(
    store: NopStorePage, store_data: dict[str, Any]
) -> None:
    data = store_data["cart"]

    store.search(data["product"])
    store.open_product(data["product"])
    store.add_to_cart()
    store.open_cart()

    assert store.cart_items() == data["expected_items"]
