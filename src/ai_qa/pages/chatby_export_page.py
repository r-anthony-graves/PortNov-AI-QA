"""Page object for the ChatBy Dialog Export page."""

from __future__ import annotations

import re

from playwright.sync_api import Page

from ai_qa.pages.chatby_portal_page import ChatbyPortalPage


class ChatbyExportPage(ChatbyPortalPage):
    PATH = "/DialogExport"

    def __init__(self, page: Page, base_url: str) -> None:
        super().__init__(page, base_url)
        self._content = page.locator("#page-wrapper .wrapper-content")
        self._selects = {
            "Chat template": page.locator("#ChatTemplateId"),
            "Status": page.locator("#Status"),
            "Period": page.locator("#PeriodType"),
        }
        self._inputs = {
            "From": page.locator("#From"),
            "To": page.locator("#To"),
            "Search": page.locator("#Search"),
        }
        self._apply = self._content.locator("button", has_text="Apply")
        self._downloads = page.locator("[data-fb036-download-button]")
        self._headers = self._content.locator("thead th")
        self._rows = self._content.locator("tbody tr")

    def open(self) -> None:
        self.open_path(self.PATH)

    def filter_names(self) -> list[str]:
        return [name for name, field in (self._selects | self._inputs).items() if field.is_visible()]

    def filter_by(self, name: str, value: str) -> None:
        if name in self._selects:
            self._selects[name].select_option(label=value)
        else:
            self._inputs[name].fill(value)
        with self._page.expect_navigation(wait_until="networkidle"):
            self._apply.click()

    def filter_by_dates(self, start: str, end: str) -> None:
        self._inputs["From"].fill(start)
        self.filter_by("To", end)

    def filter_value(self, name: str) -> str:
        if name in self._selects:
            return self._selects[name].locator("option:checked").inner_text().strip()
        return self._inputs[name].input_value()

    def reload(self) -> None:
        self._page.reload(wait_until="networkidle")

    def text(self) -> str:
        return " ".join(self._content.inner_text().split())

    def matching_dialogs(self) -> int:
        match = re.search(r"([\d,]+) dialogs? match", self.text())
        return int(match.group(1).replace(",", "")) if match else 0

    def column(self, name: str) -> list[str]:
        headers = [text.strip() for text in self._headers.all_inner_texts()]
        position = headers.index(name) + 1
        return [text.strip() for text in self._rows.locator(f"td:nth-child({position})").all_inner_texts()]

    def headers(self) -> list[str]:
        return [text.strip() for text in self._headers.all_inner_texts()]

    def download_formats(self) -> list[str]:
        return [text.strip() for text in self._downloads.all_inner_texts()]

    def enabled_downloads(self) -> int:
        return sum(button.is_enabled() for button in self._downloads.all())
