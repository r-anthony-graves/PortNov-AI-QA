"""Page object for the public chat page that a visitor opens from a chat link."""

from __future__ import annotations

from urllib.parse import urljoin

from playwright.sync_api import Page
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError


class ChatbyPublicChatPage:
    REPLY_TIMEOUT_MS = 45_000
    LIVE_UPDATE_TIMEOUT_MS = 10_000

    def __init__(self, page: Page) -> None:
        self._page = page
        self._body = page.locator("body")
        self._enter = page.get_by_text("Enter Chat", exact=True)
        self._message = page.locator("#MessageInput_Message")
        self._password = page.locator("#PasswordInput_Password")
        self._send = page.get_by_role("button", name="Send", exact=True)
        self._transcript = page.locator("[data-chat-transcript]")
        self._messages = self._transcript.locator("article")
        self._header = page.locator(".chat-header")
        self._logo = page.locator(".chat-logo")
        self._attachment = page.locator("#AttachmentInput_File")
        self._continue = page.get_by_role("button", name="Continue", exact=True)

    def open(self, url: str) -> None:
        self._page.goto(url, wait_until="networkidle")

    def text(self) -> str:
        return " ".join(self._body.inner_text().split())

    def enter_chat(self) -> None:
        self._enter.click()
        try:
            self._message.wait_for()
        except PlaywrightTimeoutError as error:
            raise RuntimeError(f"The chat did not open. The page says: {self.text()}") from error

    def is_entry_offered(self) -> bool:
        return self._enter.is_visible()

    def is_password_required(self) -> bool:
        return self._password.is_visible()

    def submit_password(self, password: str) -> None:
        self._password.fill(password)
        self._continue.click()
        self._page.wait_for_load_state("networkidle")

    def open_legal_page(self, name: str) -> str:
        """Follow a legal link in the same window and return the heading of the page."""
        address = self._page.get_by_role("link", name=name, exact=True).get_attribute("href")
        self._page.goto(urljoin(self._page.url, address))
        return self._page.get_by_role("heading").first.inner_text().strip()

    def send(self, message: str) -> None:
        self._message.fill(message)
        self._send.click()

    def does_reply_appear(self) -> bool:
        """Wait for a second message: the sent message and an answer to it."""
        try:
            self._messages.nth(1).wait_for(timeout=self.LIVE_UPDATE_TIMEOUT_MS)
        except PlaywrightTimeoutError:
            return False
        return True

    def send_with_enter_key(self, message: str) -> None:
        self._message.fill(message)
        self._message.press("Enter")

    def typed_message(self) -> str:
        return self._message.input_value()

    def messages(self) -> list[str]:
        return [" ".join(text.split()) for text in self._messages.all_inner_texts()]

    def wait_for_messages(self, count: int) -> None:
        """Wait until the chat holds this many messages and the last one has stopped growing."""
        self._messages.nth(count - 1).wait_for(timeout=self.REPLY_TIMEOUT_MS)
        self._page.wait_for_function(
            """() => {
                const text = document.querySelector('[data-chat-transcript]').innerText;
                const now = Date.now();
                if (window.lastChatText !== text) { window.lastChatText = text; window.lastChatChange = now; }
                return now - window.lastChatChange > 2000;
            }""",
            timeout=self.REPLY_TIMEOUT_MS,
        )

    def does_text_appear(self, text: str) -> bool:
        try:
            self._body.get_by_text(text).first.wait_for(timeout=self.LIVE_UPDATE_TIMEOUT_MS)
        except PlaywrightTimeoutError:
            return False
        return True

    def is_message_box_shown(self) -> bool:
        return self._message.is_visible()

    def reload(self) -> None:
        # The chat keeps a live connection open, so the network may never become idle.
        self._page.reload(wait_until="load")

    def attach_file(self, name: str, content: bytes) -> None:
        self._attachment.set_input_files({"name": name, "mimeType": "image/png", "buffer": content})

    def use_phone_size(self) -> None:
        self._page.set_viewport_size({"width": 390, "height": 844})

    def fits_the_screen(self) -> bool:
        """The page itself must not scroll in any direction."""
        return self._page.evaluate(
            """() => { const page = document.documentElement;
                return page.scrollWidth <= innerWidth && page.scrollHeight <= innerHeight; }"""
        )

    def logo_size(self) -> tuple[int, int]:
        box = self._logo.bounding_box()
        return round(box["width"]), round(box["height"])
