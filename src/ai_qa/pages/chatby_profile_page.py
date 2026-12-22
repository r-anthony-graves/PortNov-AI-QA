"""Page object for the ChatBy portal profile page."""

from __future__ import annotations

from playwright.sync_api import Page

from ai_qa.pages.chatby_portal_page import ChatbyPortalPage


class ChatbyProfilePage(ChatbyPortalPage):
    PATH = "/Profile/Main"
    FIELDS = {
        "First Name": "FirstName",
        "Last Name": "LastName",
        "Business Name": "BusinessName",
        **{
            f"{kind} {field}": f"{kind}{field}"
            for kind in ("Mailing", "Billing")
            for field in ("Street", "City", "State", "ZIP", "Country")
        },
    }

    def __init__(self, page: Page, base_url: str) -> None:
        super().__init__(page, base_url)
        self._form = page.locator("form:has(#FirstName)")
        self._same_as_mailing = page.locator("#BillingAddressSameAsMailing")
        self._save = page.locator("[data-fb035-save]")

    def _field(self, name: str):
        return self._page.locator(f"#{self.FIELDS[name].replace('ZIP', 'Zip')}")

    def open(self) -> None:
        self.open_path(self.PATH)

    def fill(self, details: dict[str, str]) -> None:
        for name, value in details.items():
            self._field(name).fill(value)

    def fill_beyond_limit(self, name: str, value: str) -> None:
        """Remove the browser's length limit first, so the server's own check is tested."""
        self._field(name).evaluate("element => element.removeAttribute('maxlength')")
        self._field(name).fill(value)

    def set_billing_same_as_mailing(self, same: bool) -> None:
        # The switch is drawn by a script on top of the real checkbox.
        if self._same_as_mailing.is_checked() != same:
            self._same_as_mailing.evaluate("element => element.click()")

    def is_billing_same_as_mailing(self) -> bool:
        return self._same_as_mailing.is_checked()

    def is_billing_address_shown(self) -> bool:
        return self._field("Billing Street").is_visible()

    def save(self) -> None:
        with self._page.expect_response(lambda r: r.request.method == "POST" and self.PATH in r.url):
            self._save.click()
        self._page.wait_for_load_state("networkidle")

    def save_without_security_token(self) -> int:
        """Save as a forged request would, and return the HTTP status."""
        self._form.locator("[name=__RequestVerificationToken]").evaluate("element => element.remove()")
        with self._page.expect_response(lambda r: r.request.method == "POST" and self.PATH in r.url) as info:
            self._save.click()
        return info.value.status

    def value(self, name: str) -> str:
        return self._field(name).input_value()

    def values(self) -> dict[str, str]:
        return {name: self.value(name) for name in self.FIELDS}

    def field_error(self, name: str) -> str:
        field_id = self.FIELDS[name].replace("ZIP", "Zip")
        return self._page.locator(f"[data-valmsg-for={field_id}]").inner_text().strip()

    def restore(self, values: dict[str, str], same_as_mailing: bool) -> None:
        self.open()
        if self.values() == values and self.is_billing_same_as_mailing() == same_as_mailing:
            return
        self.set_billing_same_as_mailing(False)
        self.fill(values)
        self.set_billing_same_as_mailing(same_as_mailing)
        self.save()
