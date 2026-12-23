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
        self._table = page.locator("#page-wrapper .table-responsive").first
        self._new_template = page.locator("[data-fb022-new-template]")
        self._new_template_blocked = page.locator("[data-fb022-new-template-disabled]")

    def open(self) -> None:
        self.open_path(self.PATH)

    def titles(self) -> list[str]:
        return [row.locator("td").first.inner_text().strip() for row in self._rows.all()]

    def edit_paths(self) -> list[str]:
        return [row.locator("form[action*='/Chats/Edit/']").first.get_attribute("action") for row in self._rows.all()]

    def initiator(self, title: str) -> str:
        return self._rows.filter(has_text=title).locator("td").nth(1).inner_text().strip()

    def start_new_template(self) -> None:
        self._new_template.click()
        self._page.wait_for_load_state("networkidle")

    def delete(self, edit_path: str) -> None:
        row = self._rows.filter(has=self._page.locator(f"form[action='{edit_path}']"))
        row.locator("[data-actions-menu-button]").click()
        self._row_menu_items.filter(has_text="Delete").click()
        self.confirm_dialog_and_wait_for_page()

    def edit_path(self, title_start: str) -> str | None:
        """Return the edit address of the first template whose title starts with the given text."""
        for row in self._rows.all():
            if row.locator("td").first.inner_text().strip().startswith(title_start):
                return row.locator("form[action*='/Chats/Edit/']").first.get_attribute("action")
        return None

    def open_row_menu(self, title_start: str) -> None:
        for row in self._rows.all():
            if row.locator("td").first.inner_text().strip().startswith(title_start):
                row.locator("[data-actions-menu-button]").click()
                return
        raise ValueError(f"No chat template starts with {title_start}")

    def choose_row_action(self, title_start: str, action: str) -> None:
        self.open_row_menu(title_start)
        self._row_menu_items.filter(has_text=action).click()

    def row_menu_buttons(self) -> list[int]:
        """Return the number of menu buttons in each row."""
        return [row.locator("[data-actions-menu-button]").count() for row in self._rows.all()]

    def table_size(self) -> list[int]:
        return self._table.evaluate("table => [table.scrollWidth, table.scrollHeight]")

    def is_limit_reached(self) -> bool:
        return self._new_template_blocked.count() > 0

    def is_new_template_button_disabled(self) -> bool:
        return "disabled" in (self._new_template_blocked.get_attribute("class") or "")

    def text(self) -> str:
        return " ".join(self._content.inner_text().split())
