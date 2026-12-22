"""Page object for the nopCommerce demo store."""

from __future__ import annotations

from playwright.sync_api import Page


class NopStorePage:
    def __init__(self, page: Page, url: str) -> None:
        self._page = page
        self._url = url

    def open(self) -> None:
        self._page.goto(self._url)

    def open_category(self, name: str) -> None:
        # The category is linked from both the top menu and the page body.
        self._page.get_by_role("link", name=name).first.click()

    def open_subcategory(self, name: str) -> None:
        self._page.get_by_role("link", name=f"Picture for category {name}").click()

    def open_product(self, name: str) -> None:
        self._page.get_by_role("link", name=name, exact=True).click()

    def displayed_product_name(self) -> str:
        return self._page.locator(".product-name").inner_text().strip()

    def search(self, term: str) -> None:
        search_box = self._page.get_by_role("textbox", name="Search store")
        search_box.fill(term)
        search_box.press("Enter")
        self._page.wait_for_url("**/search?**")

    def listed_products(self) -> list[str]:
        return [title.strip() for title in self._page.locator(".product-item .product-title").all_inner_texts()]

    def add_to_cart(self) -> None:
        """Add the product on the open product page to the cart."""
        product = self._page.locator(".product-essential")
        product.wait_for()
        # The button does nothing until the page's scripts have loaded.
        self._page.wait_for_load_state("load")
        # Leaving the page before the response arrives would lose the item.
        with self._page.expect_response("**/addproducttocart/**"):
            product.get_by_role("button", name="Add to cart").click()

    def open_cart(self) -> None:
        self._page.get_by_role("link", name="Shopping cart").first.click()
        self._page.wait_for_url("**/cart")

    def cart_items(self) -> list[dict[str, str]]:
        return [
            {
                "product": row.locator(".product-name").inner_text().strip(),
                "price": row.locator(".product-unit-price").inner_text().strip(),
                "quantity": row.locator(".qty-input").input_value(),
            }
            for row in self._page.locator("tr:has(.product-name)").all()
        ]
