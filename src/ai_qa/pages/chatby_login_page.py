"""Page object for the ChatBy portal login page."""

from __future__ import annotations

from playwright.sync_api import Page

from ai_qa.config import ChatbyConfig


class ChatbyLoginPage:
    def __init__(self, page: Page, url: str) -> None:
        self._page = page
        self._url = url
        self._email = page.locator("#Input_Email")
        self._password = page.locator("#Input_Password")
        self._login_button = page.get_by_role("button", name="Login", exact=True)
        self._error = page.locator(".validation-summary-errors")
        self._portal_menu = page.locator("#side-menu")

    def open(self) -> None:
        self._page.goto(self._url)

    def login(self, credentials: ChatbyConfig) -> None:
        # Takes the config object because its repr hides the password in reports.
        self._email.fill(credentials.email)
        self._password.fill(credentials.password)
        self.submit()

    def submit(self) -> None:
        self._login_button.click()

    def wait_for_portal(self) -> None:
        self._portal_menu.wait_for()

    def title(self) -> str:
        return self._page.title()

    def error_message(self) -> str:
        return self._error.inner_text().strip()

    def missing_required_fields(self) -> list[str]:
        """Return the names of fields the browser reports as required but empty."""
        fields = {"email": self._email, "password": self._password}
        return [
            name
            for name, field in fields.items()
            if field.evaluate("element => element.validity.valueMissing")
        ]
