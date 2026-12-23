"""Component object for the help chat in the corner of every portal page."""

from __future__ import annotations

import re
from dataclasses import dataclass

from playwright.sync_api import Page
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError


@dataclass(frozen=True)
class SupportChatRequest:
    url: str
    page_context: str


class ChatbySupportChat:
    ANSWER_TIMEOUT_MS = 30_000

    def __init__(self, page: Page) -> None:
        self._page = page
        self._launcher = page.get_by_test_id("fb045-support-chat-launcher")
        self._panel = page.get_by_test_id("fb045-support-chat-panel")
        self._messages = self._panel.locator(".support-chat-message")
        self._answers = self._panel.locator(
            "[data-role=support]:not([data-status=opening]) .support-chat-message-text:not(:empty)"
        )
        self._input = page.get_by_test_id("fb045-support-chat-input")
        self._send = page.get_by_test_id("fb045-support-chat-send")
        self._error = page.get_by_test_id("fb045-support-chat-error")

    def is_offered(self) -> bool:
        return self._launcher.is_visible()

    def open(self) -> None:
        self._launcher.click()
        self._input.wait_for()

    def messages(self) -> list[str]:
        return [text.strip() for text in self._messages.all_inner_texts()]

    def send(self, message: str) -> None:
        self._input.fill(message)
        self._send.click()

    def send_and_capture(self, message: str) -> SupportChatRequest:
        """Send a message and return where the browser sent it and what it told about the page."""
        with self._page.expect_request(lambda request: request.method == "POST") as info:
            self.send(message)
        body = info.value.post_data or ""
        context = re.search(r'name="CurrentPage"\r\n\r\n(.*?)\r\n--', body, re.DOTALL)
        return SupportChatRequest(info.value.url, context.group(1) if context else "")

    def draft(self) -> str:
        return self._input.input_value()

    def error(self) -> str:
        return self._error.inner_text().strip()

    def does_answer_appear(self) -> bool:
        try:
            self._answers.first.wait_for(timeout=self.ANSWER_TIMEOUT_MS)
        except PlaywrightTimeoutError:
            return False
        return True
