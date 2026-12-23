"""Page object for the ChatBy Quick Setup assistant."""

from __future__ import annotations

from playwright.sync_api import Page

from ai_qa.pages.chatby_portal_page import ChatbyPortalPage


class ChatbyQuickSetupPage(ChatbyPortalPage):
    PATH = "/QuickSetup"
    REPLY_TIMEOUT_MS = 45_000

    def __init__(self, page: Page, base_url: str) -> None:
        super().__init__(page, base_url)
        self._options = page.locator("[data-quick-setup-template-id]")
        self._assistant = page.locator("[data-quick-setup-message].assistant")
        self._finished_replies = page.locator("[data-quick-setup-message].assistant[data-render-state=complete]")
        self._user = page.locator("[data-quick-setup-message].user")
        self._input = page.locator("[data-quick-setup-input]")
        self._send = page.locator("[data-quick-setup-send]")
        self._confirm = page.locator("[data-quick-setup-confirm]")
        self._final_messages = self._finished_replies.filter(has_text="Setup is ready.")
        self._file_inputs = page.locator("[data-quick-setup-root] input[type=file]")

    def open(self) -> None:
        self.open_path(self.PATH)

    def template_options(self) -> list[str]:
        return [text.strip() for text in self._options.all_inner_texts()]

    def are_options_outlined(self) -> bool:
        classes = [option.get_attribute("class") or "" for option in self._options.all()]
        return bool(classes) and all({"btn-outline", "btn-success"} <= set(names.split()) for names in classes)

    def choose_template(self, label: str) -> None:
        self._wait_for_reply_after(lambda: self._options.filter(has_text=label).click())

    def send(self, message: str) -> None:
        self._input.fill(message)
        self._wait_for_reply_after(self._send.click)

    def _wait_for_reply_after(self, action) -> None:
        replies = self._finished_replies.count()
        action()
        # The assistant types its answer letter by letter, so wait for the finished answer.
        self._finished_replies.nth(replies).wait_for(timeout=self.REPLY_TIMEOUT_MS)

    def first_reply(self) -> str:
        return self._assistant.first.locator("p").first.inner_text().strip()

    def last_reply(self) -> str:
        return self._assistant.last.locator("p").first.inner_text().strip()

    def user_messages(self) -> list[str]:
        return [text.strip() for text in self._user.locator("p").all_inner_texts()]

    def wait_for_confirm_button(self) -> bool:
        self._confirm.wait_for(timeout=self.REPLY_TIMEOUT_MS)
        return self._confirm.is_enabled()

    def confirm_setup(self) -> None:
        self._confirm.click()
        self._final_messages.first.wait_for(timeout=self.REPLY_TIMEOUT_MS)

    def final_messages(self) -> list[str]:
        return [text.strip() for text in self._final_messages.locator("p").all_inner_texts()]

    def final_links(self) -> list[str]:
        return [link.get_attribute("href") for link in self._final_messages.locator("a").all()]

    def count_in_answers(self, text: str) -> int:
        return " ".join(self._assistant.all_inner_texts()).count(text)

    def allows_attachments(self) -> bool:
        return self._file_inputs.count() > 0
