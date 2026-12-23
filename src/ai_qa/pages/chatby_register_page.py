"""Page object for the ChatBy portal registration page."""

from __future__ import annotations

from playwright.sync_api import Page

from ai_qa.pages.chatby_portal_page import ChatbyPortalPage


class ChatbyRegisterPage(ChatbyPortalPage):
    PATH = "/Identity/Account/Register"
    CAMPAIGN_COOKIE = "ChatByLink.AcquisitionAttribution"

    def __init__(self, page: Page, base_url: str) -> None:
        super().__init__(page, base_url)
        self._fields = {
            "Email": page.locator("#Input_Email"),
            "Password": page.locator("#Input_Password"),
            "Confirm password": page.locator("#Input_ConfirmPassword"),
        }
        self._register = page.get_by_role("button", name="Register", exact=True)
        self._google = page.get_by_role("button", name="Continue with Google")
        self._page_text = page.locator("body")
        self._hidden_fields = page.locator("form input[type=hidden]")
        self._errors = page.locator(".text-danger, .validation-summary-errors")

    def open(self, campaign: str = "") -> None:
        self.open_path(f"{self.PATH}?{campaign}" if campaign else self.PATH)

    def text(self) -> str:
        return " ".join(self._page_text.inner_text().split())

    def extra_field_names(self) -> list[str]:
        """Return the names of form fields that a visitor does not see, except the security token."""
        names = self._hidden_fields.evaluate_all("fields => fields.map(field => field.name)")
        return [name for name in names if name != "__RequestVerificationToken"]

    def remembered_campaign(self) -> str | None:
        """Return the encrypted campaign cookie, or None when there is none."""
        cookie = self._campaign_cookie()
        return cookie["value"] if cookie else None

    def is_campaign_hidden_from_scripts(self) -> bool:
        return self._campaign_cookie()["httpOnly"]

    def _campaign_cookie(self) -> dict | None:
        cookies = self._page.context.cookies(self._base_url)
        return next((cookie for cookie in cookies if cookie["name"] == self.CAMPAIGN_COOKIE), None)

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
