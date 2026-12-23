"""Page object for the Notifications tab of a ChatBy chat template."""

from __future__ import annotations

from playwright.sync_api import Locator, Page

from ai_qa.pages.chatby_portal_page import ChatbyPortalPage


class ChatbyNotificationTemplatesPage(ChatbyPortalPage):
    def __init__(self, page: Page, base_url: str, edit_path: str) -> None:
        super().__init__(page, base_url)
        self._tab_path = f"{edit_path}?tab=client-templates"
        self._tab = page.locator("#client-notification-templates-tab")
        self._rows = self._tab.locator("tbody tr")
        self._new_email = self._tab.locator("[data-fb014-new-client-template]").first
        self._window = page.locator(".modal.show")

    def open(self) -> None:
        self.open_path(self._tab_path)

    def is_open(self) -> bool:
        return self.path() == self._tab_path and self._tab.is_visible()

    def _row(self, name: str) -> Locator:
        return self._rows.filter(has=self._page.get_by_text(name, exact=True))

    def count(self, name: str) -> int:
        return self._row(name).count()

    def can_delete(self, name: str) -> bool:
        return self._row(name).locator("[data-fb014-delete-client-template]").is_enabled()

    def add_email(self, name: str, subject: str) -> None:
        self._new_email.click()
        self._window.wait_for()
        self._window.locator("[name=Name]").fill(name)
        self._save_subject(subject)

    def change_subject(self, name: str, subject: str) -> None:
        self._open_editor(name)
        self._save_subject(subject)

    def subject(self, name: str) -> str:
        self._open_editor(name)
        return self._window.locator("[name=Subject]").input_value()

    def delete(self, name: str) -> None:
        self._row(name).locator("[data-fb014-delete-client-template]").click()
        self.confirm_dialog_and_wait_for_page()

    def _open_editor(self, name: str) -> None:
        self._row(name).locator("[data-fb014-edit-client-template]").click()
        self._window.wait_for()

    def _save_subject(self, subject: str) -> None:
        self._window.locator("[name=Subject]").fill(subject)
        with self._page.expect_navigation(wait_until="networkidle"):
            self._window.locator("button[type=submit]").click()
