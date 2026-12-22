"""Page object for the ChatBy portal registration page."""

from __future__ import annotations

from playwright.sync_api import Page

from ai_qa.pages.chatby_portal_page import ChatbyPortalPage


class ChatbyRegisterPage(ChatbyPortalPage):
    PATH = "/Identity/Account/Register"

    def __init__(self, page: Page, base_url: str) -> None:
        super().__init__(page, base_url)
        self._fields = {
            "Email": page.locator("#Input_Email"),
            "Password": page.locator("#Input_Password"),
            "Confirm password": page.locator("#Input_ConfirmPassword"),
        }
        self._register = page.get_by_role("button", name="Register", exact=True)
        self._google = page.get_by_role("button", name="Continue with Google")
        self._errors = page.locator(".text-danger, .validation-summary-errors")

    def open(self) -> None:
        self.open_path(self.PATH)

    def visible_fields(self) -> list[str]:
        return [name for name, field in self._fields.items() if field.is_visible()]

    def register(self, email: str, password: str, confirm_password: str) -> None:
        self._fields["Email"].fill(email)
        self._fields["Password"].fill(password)
        self._fields["Confirm password"].fill(confirm_password)
        self.submit()

    def submit(self) -> None:
        self._register.click()
        self._page.wait_for_load_state("networkidle")

    def rejected_fields(self) -> list[str]:
        """Return the names of the fields the browser refuses to send."""
        return [n for n, f in self._fields.items() if not f.evaluate("element => element.checkValidity()")]

    def errors(self) -> list[str]:
        return self._visible_texts(self._errors)

    def has_google_button(self) -> bool:
        return self._google.is_visible()

    def continue_with_google(self) -> None:
        self._google.click()
        self._page.wait_for_load_state()

    def current_host(self) -> str:
        return self._page.evaluate("location.host")
