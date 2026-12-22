"""Page object for the ChatBy dashboard."""

from __future__ import annotations

from datetime import date

from playwright.sync_api import Page

from ai_qa.pages.chatby_portal_page import ChatbyPortalPage


class ChatbyDashboardPage(ChatbyPortalPage):
    PATH = "/Home/Main"
    CARDS = ("Completion rate", "Abandoned sessions", "Active chats", "Average time")

    def __init__(self, page: Page, base_url: str) -> None:
        super().__init__(page, base_url)
        self._period = page.locator("#Period")
        self._date_from = page.locator("#DateFrom")
        self._date_to = page.locator("#DateTo")
        self._apply = page.locator("#page-wrapper button", has_text="Apply")
        self._content = page.locator("#page-wrapper")

    def open(self, query: str = "") -> int:
        return self.open_path(f"{self.PATH}{query}")

    def period(self) -> str:
        return self._period.locator("option:checked").inner_text().strip()

    def choose_period(self, name: str) -> None:
        self._period.select_option(label=name)
        self._submit()

    def choose_dates(self, start: date, end: date) -> None:
        self._period.select_option(label="Custom range")
        self._date_from.fill(start.isoformat())
        self._date_to.fill(end.isoformat())
        self._submit()

    def _submit(self) -> None:
        with self._page.expect_navigation(wait_until="networkidle"):
            self._apply.click()

    def reload(self) -> None:
        self._page.reload(wait_until="networkidle")

    def text(self) -> str:
        return " ".join(self._content.inner_text().split())

    def cards_in_order(self) -> list[str]:
        """Return the names of the cards in the order they appear before the drop-off section."""
        text = self.text().split("Drop-off by question")[0]
        return sorted((card for card in self.CARDS if card in text), key=text.index)
