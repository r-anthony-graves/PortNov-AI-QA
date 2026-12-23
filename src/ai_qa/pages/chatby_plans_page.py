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
        self._content = page.locator("#page-wrapper")
        self._notification_limits = page.locator("[name$=SelectedQuotaKeys][type=checkbox]")
        self._threshold = page.locator("#SubscriptionForm_ThresholdPercent")
        self._save_notifications = page.get_by_role("button", name="Save notifications")
        self._errors = page.locator("#page-wrapper .text-danger")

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

    def text(self) -> str:
        return " ".join(self._content.inner_text().split())

    def notification_limits(self) -> list[str]:
        """Return the names of the limits that can send a warning, without the usage behind each name."""
        labels = [box.evaluate("element => element.labels[0].innerText") for box in self._notification_limits.all()]
        return [label.split("(")[0].strip() for label in labels]

    def save_without_a_limit(self) -> None:
        for box in self._notification_limits.all():
            box.uncheck()
        with self._page.expect_navigation(wait_until="networkidle"):
            self._save_notifications.click()

    def errors(self) -> list[str]:
        return self._visible_texts(self._errors)

    def is_threshold_accepted(self, percent: str) -> bool:
        self._threshold.fill(percent)
        return self._threshold.evaluate("element => element.checkValidity()")

    def consumed(self, name: str) -> int:
        return int(self.rows()[name][self.COLUMNS.index("Consumed") - 1].split()[0].replace(",", ""))
