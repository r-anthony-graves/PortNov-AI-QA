"""Parts shared by every signed-in ChatBy portal page: menu, header, messages and dialogs."""

from __future__ import annotations

from playwright.sync_api import Locator, Page


class ChatbyPortalPage:
    def __init__(self, page: Page, base_url: str) -> None:
        self._page = page
        self._base_url = base_url.rstrip("/")
        self._menu_links = page.locator("#side-menu > li:not(.nav-header) > a")
        self._header = page.locator("#side-menu .profile-element")
        self._header_email = self._header.locator(".font-bold")
        self._settings_items = self._header.locator(".dropdown-item")
        self._top_bar_logout = page.locator("form[action$='/Logout'] button", has_text="Log out")
        self._notification = page.locator(".portal-notification-message")
        self._dialog = page.locator("#portal-confirmation-modal")

    def open_path(self, path: str) -> int:
        """Open a portal address and return its HTTP status."""
        response = self._page.goto(f"{self._base_url}{path}", wait_until="networkidle")
        return response.status if response else 0

    def path(self) -> str:
        return self._page.url.removeprefix(self._base_url)

    def is_login_required(self) -> bool:
        return "/Identity/Account/Login" in self._page.url

    def wait_until_ready(self) -> None:
        """Wait for the page scripts, because menus do not open before they are loaded."""
        self._page.wait_for_load_state("networkidle")

    def menu_items(self) -> list[str]:
        return [text.strip() for text in self._menu_links.all_inner_texts()]

    def signed_in_email(self) -> str:
        return self._header_email.inner_text().strip()

    def header_text(self) -> str:
        return self._header.inner_text()

    def open_user_settings(self) -> None:
        self._header.locator("[data-toggle=dropdown]").click()
        self._settings_items.first.wait_for()

    def user_settings_items(self) -> list[str]:
        return [text.strip() for text in self._settings_items.all_inner_texts()]

    def choose_user_setting(self, name: str) -> None:
        self.open_user_settings()
        self._settings_items.filter(has_text=name).click()
        self._page.wait_for_load_state("networkidle")

    def log_out_from_top_bar(self) -> None:
        self._top_bar_logout.click()
        self._page.wait_for_load_state("networkidle")

    def notification(self) -> str:
        self._notification.first.wait_for()
        return self._notification.first.inner_text().strip()

    def dialog_message(self) -> str:
        self._dialog.wait_for()
        return self._dialog.locator(".modal-body").inner_text().strip()

    def confirm_dialog(self) -> None:
        self._dialog.locator("#portal-confirmation-ok").click()
        self._dialog.wait_for(state="hidden")

    def confirm_dialog_and_wait_for_page(self) -> None:
        """Confirm a question whose answer sends a form and loads the page again."""
        with self._page.expect_navigation(wait_until="networkidle"):
            self._dialog.locator("#portal-confirmation-ok").click()

    def dismiss_dialog(self, how: str) -> None:
        self._dialog.wait_for()
        if how == "Cancel":
            self._dialog.locator("#portal-confirmation-cancel").click()
        elif how == "close button":
            self._dialog.locator(".close").click()
        elif how == "Esc key":
            self._page.keyboard.press("Escape")
        elif how == "click outside":
            self._dialog.click(position={"x": 5, "y": 5})
        else:
            raise ValueError(f"Unknown way to dismiss a dialog: {how}")
        self._dialog.wait_for(state="hidden")

    def use_phone_size(self) -> None:
        self._page.set_viewport_size({"width": 375, "height": 800})

    def is_wider_than_screen(self) -> bool:
        return self._page.evaluate("document.documentElement.scrollWidth > window.innerWidth")

    @staticmethod
    def _visible_texts(messages: Locator) -> list[str]:
        return [m.inner_text().strip() for m in messages.all() if m.is_visible() and m.inner_text().strip()]
