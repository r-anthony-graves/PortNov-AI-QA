"""Page object for the ChatBy list of contacts."""

from __future__ import annotations

from playwright.sync_api import Locator, Page
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

from ai_qa.pages.chatby_portal_page import ChatbyPortalPage


class ChatbyContactsPage(ChatbyPortalPage):
    PATH = "/Contacts"
    ATTEMPTS = 5
    ATTEMPT_TIMEOUT_MS = 3_000

    def __init__(self, page: Page, base_url: str) -> None:
        super().__init__(page, base_url)
        self._rows = page.locator("tr[data-fb057-contact-row]")
        self._headers = page.locator("#page-wrapper thead th")

    def open(self) -> None:
        self.open_path(self.PATH)

    def headers(self) -> list[str]:
        return [text.strip() for text in self._headers.all_inner_texts()]

    def _row(self, name: str) -> Locator:
        return self._rows.filter(has=self._page.get_by_text(name, exact=True))

    def count(self, name: str) -> int:
        return self._row(name).count()

    def text(self, name: str) -> str:
        return " ".join(self._row(name).inner_text().split())

    def does_contact_show(self, name: str, text: str) -> bool:
        """Reload the list until the contact holds the text, because contacts are saved after the reply."""
        for _ in range(self.ATTEMPTS):
            self.open()
            try:
                self._row(name).filter(has_text=text).wait_for(timeout=self.ATTEMPT_TIMEOUT_MS)
                return True
            except PlaywrightTimeoutError:
                continue
        return False

    def open_sessions(self, name: str) -> str:
        """Open the chat sessions of the contact and return their address."""
        self._row(name).get_by_role("link").click()
        self._page.wait_for_url("**/ChatSessions?ContactId=*")
        return self.path()

    def ask_to_delete(self, name: str) -> None:
        self._row(name).get_by_role("button").click()
