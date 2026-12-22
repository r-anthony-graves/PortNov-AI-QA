"""Page object for the ChatBy usage page."""

from __future__ import annotations

from playwright.sync_api import Page

from ai_qa.pages.chatby_portal_page import ChatbyPortalPage


class ChatbyUsagePage(ChatbyPortalPage):
    PATH = "/Usage"
    COLUMNS = ("Limit", "Status", "Maximum", "Consumed", "Remaining", "Used")

    def __init__(self, page: Page, base_url: str) -> None:
        super().__init__(page, base_url)
        self._rows = page.locator("#page-wrapper table tbody tr")
        self._headers = page.locator("#page-wrapper table thead th")

    def open(self) -> None:
        self.open_path(self.PATH)

    def headers(self) -> list[str]:
        return [text.strip() for text in self._headers.all_inner_texts()]

    def rows(self) -> dict[str, list[str]]:
        """Return the cells after the name for each row, by the name of the limit."""
        table = {}
        for row in self._rows.all():
            cells = [text.strip() for text in row.locator("td").all_inner_texts()]
            table[cells[0].splitlines()[0].strip()] = cells[1:]
        return table

    def descriptions(self) -> dict[str, str]:
        names = [row.locator("td").first.inner_text().strip().splitlines() for row in self._rows.all()]
        return {lines[0].strip(): " ".join(lines[1:]).strip() for lines in names}

    def consumed(self, name: str) -> int:
        return int(self.rows()[name][self.COLUMNS.index("Consumed") - 1].split()[0].replace(",", ""))
