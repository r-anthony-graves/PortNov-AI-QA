"""Page object for the public chat page that a visitor opens from a chat link."""

from __future__ import annotations

from playwright.sync_api import Page


class ChatbyPublicChatPage:
    def __init__(self, page: Page) -> None:
        self._page = page
        self._body = page.locator("body")
        self._enter = page.get_by_text("Enter Chat", exact=True)
        self._message = page.locator("#MessageInput_Message")
        self._password = page.locator("#PasswordInput_Password")
        self._continue = page.get_by_role("button", name="Continue", exact=True)

    def open(self, url: str) -> None:
        self._page.goto(url, wait_until="networkidle")

    def text(self) -> str:
        return " ".join(self._body.inner_text().split())

    def enter_chat(self) -> None:
        self._enter.click()
        self._message.wait_for()

    def is_entry_offered(self) -> bool:
        return self._enter.is_visible()

    def is_password_required(self) -> bool:
        return self._password.is_visible()

    def submit_password(self, password: str) -> None:
        self._password.fill(password)
        self._continue.click()
        self._page.wait_for_load_state("networkidle")
