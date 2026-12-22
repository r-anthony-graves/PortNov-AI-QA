"""Page object for the ChatBy list of chat templates."""

from __future__ import annotations

from playwright.sync_api import Page

from ai_qa.pages.chatby_portal_page import ChatbyPortalPage


class ChatbyTemplatesPage(ChatbyPortalPage):
    PATH = "/Chats"

    def __init__(self, page: Page, base_url: str) -> None:
        super().__init__(page, base_url)
        self._content = page.locator("#page-wrapper")
        self._rows = page.locator("tbody tr:has(form[action*='/Chats/Edit/'])")
        self._new_template_blocked = page.locator("[data-fb022-new-template-disabled]")

    def open(self) -> None:
        self.open_path(self.PATH)

    def titles(self) -> list[str]:
        return [row.locator("td").first.inner_text().strip() for row in self._rows.all()]

    def edit_path(self, title_start: str) -> str | None:
        """Return the edit address of the first template whose title starts with the given text."""
        for row in self._rows.all():
            if row.locator("td").first.inner_text().strip().startswith(title_start):
                return row.locator("form[action*='/Chats/Edit/']").first.get_attribute("action")
        return None

    def is_limit_reached(self) -> bool:
        return self._new_template_blocked.count() > 0

    def is_new_template_button_disabled(self) -> bool:
        return "disabled" in (self._new_template_blocked.get_attribute("class") or "")

    def text(self) -> str:
        return " ".join(self._content.inner_text().split())
