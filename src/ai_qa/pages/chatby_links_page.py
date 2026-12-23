"""Page object for the Links tab of a ChatBy chat template."""

from __future__ import annotations

from dataclasses import dataclass

from playwright.sync_api import Locator, Page
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

from ai_qa.pages.chatby_portal_page import ChatbyPortalPage


@dataclass(frozen=True)
class ChatLinkRow:
    url: str
    mode: str
    opens: str
    password: str
    status: str


class ChatbyLinksPage(ChatbyPortalPage):
    def __init__(self, page: Page, base_url: str, edit_path: str) -> None:
        super().__init__(page, base_url)
        self._tab_path = f"{edit_path}?tab=links"
        self._identifier_type = page.locator("#CreateLink_IdentifierType")
        self._usage_mode = page.locator("#CreateLink_UsageMode")
        self._open_limit = page.locator("#CreateLink_OpenLimit")
        self._display_name = page.locator("#CreateLink_DisplayName")
        self._protected = page.locator("#create-link-password-protected-switch")
        self._protected_switch = page.locator("label[for=create-link-password-protected-switch]")
        self._password = page.locator("#CreateLink_Password")
        self._create = page.locator("form[action$='/Links/Create'] button[type=submit]")
        self._tab = page.locator("#links-tab")
        self._rows = page.locator("tr[data-chat-link-id]")
        self._qr = page.locator("#chat-link-qr-modal")
        self._qr_error = self._qr.get_by_text("QR preview could not be loaded.")
        self._edit_form = page.locator(".modal.show")
        self._created_names: set[str] = set()

    def open(self) -> None:
        self.open_path(self._tab_path)

    def text(self) -> str:
        return " ".join(self._tab.inner_text().split())

    def is_custom_identifier_available(self) -> bool:
        return self._identifier_type.locator("option", has_text="Custom").is_enabled()

    def default_usage_mode(self) -> str:
        return self._usage_mode.locator("option:checked").inner_text().strip()

    def create(self, name: str, mode: str = "Reusable", limit: str = "", password: str = "") -> None:
        self._created_names.add(name)
        self._display_name.fill(name)
        self._usage_mode.select_option(label=mode)
        if limit:
            self._open_limit.fill(limit)
        if password:
            # The switch is drawn by a script on top of the real checkbox.
            self._protected.evaluate("element => element.click()")
            self._password.fill(password)
        self._create.click()
        self._page.wait_for_load_state("networkidle")

    def switch_password_protection(self) -> None:
        self._protected_switch.click()

    def is_password_protection_on(self) -> bool:
        return self._protected.is_checked()

    def is_password_box_shown(self) -> bool:
        return self._password.is_visible()

    def is_open_limit_accepted(self) -> bool:
        return self._open_limit.evaluate("element => element.checkValidity()")

    def names(self) -> list[str]:
        return [text.strip() for text in self._rows.locator("strong").all_inner_texts()]

    def created_names(self) -> list[str]:
        """Return the listed links that this page object created; other tests may run at the same time."""
        return [name for name in self.names() if name in self._created_names]

    def _row(self, name: str) -> Locator:
        """Return the newest link with this name."""
        return self._rows.filter(has=self._page.get_by_text(name, exact=True)).first

    def link(self, name: str) -> ChatLinkRow:
        row = self._row(name)
        cells = [text.strip() for text in row.locator("td").all_inner_texts()]
        return ChatLinkRow(row.locator(".chat-link-url").input_value(), *cells[1:5])

    def choose_action(self, name: str, action: str) -> None:
        self._row(name).locator("[data-actions-menu-button]").click()
        self._row_menu_items.filter(has_text=action).click()

    def actions(self, name: str) -> list[str]:
        self.open_row_menu(name)
        return [item.inner_text().strip() for item in self._row_menu_items.all() if item.is_enabled()]

    def open_row_menu(self, name: str) -> None:
        self._row(name).locator("[data-actions-menu-button]").click()

    def delete(self, name: str) -> None:
        self.choose_action(name, "Delete Link")
        self.confirm_dialog_and_wait_for_page()

    def set_password(self, name: str, password: str) -> None:
        self._open_edit_form(name)
        self._edit_form.locator("[name=Password]").fill(password)
        self._save_edit_form()

    def remove_password(self, name: str) -> None:
        self._open_edit_form(name)
        self._edit_form.locator("[name=PasswordProtected][type=checkbox]").evaluate("element => element.click()")
        self._save_edit_form()

    def rename(self, name: str, new_name: str, save: bool) -> None:
        """Type a new name in the Edit Link window, and then save it or press Cancel."""
        self._created_names.add(new_name)
        self._open_edit_form(name)
        self._edit_form.locator("[name=DisplayName]").fill(new_name)
        if save:
            self._save_edit_form()
        else:
            self._edit_form.get_by_role("button", name="Cancel").click()
            self._edit_form.wait_for(state="hidden")

    def is_open_limit_editable_for(self, name: str, mode: str) -> bool:
        """Choose a mode in the Edit Link window and tell whether the open limit can be changed."""
        self._open_edit_form(name)
        self._edit_form.locator("[name=UsageMode]").select_option(label=mode)
        return self._edit_form.locator("[name=OpenLimit]").is_enabled()

    def _open_edit_form(self, name: str) -> None:
        self.choose_action(name, "Edit Link")
        self._edit_form.wait_for()

    def _save_edit_form(self) -> None:
        self._edit_form.get_by_role("button", name="Save Link").click()
        self._page.wait_for_load_state("networkidle")

    # QR code window

    def qr_link(self) -> str:
        return self._qr.locator(".chat-link-qr-url").input_value()

    def is_qr_image_loaded(self) -> bool:
        try:
            self._page.wait_for_function(
                "() => { const image = document.querySelector('.chat-link-qr-image');"
                " return image.complete && image.naturalWidth > 0; }"
            )
        except PlaywrightTimeoutError:
            return False
        return True

    def break_qr_image(self) -> None:
        self._qr.locator(".chat-link-qr-image").evaluate("image => { image.src = '/qa-missing-picture.png'; }")
        self._qr_error.wait_for()

    def is_qr_error_shown(self) -> bool:
        return self._qr_error.is_visible()

    def download_qr_code(self) -> tuple[str, bytes]:
        with self._page.expect_download() as info:
            self._qr.locator(".chat-link-qr-download").click()
        return info.value.suggested_filename, info.value.path().read_bytes()

    def close_qr_code(self) -> None:
        self._qr.get_by_text("Close", exact=True).click()
        self._qr.wait_for(state="hidden")
