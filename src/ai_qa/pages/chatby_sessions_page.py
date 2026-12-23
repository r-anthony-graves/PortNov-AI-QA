"""Page objects for the ChatBy list of chat sessions and the details of one session."""

from __future__ import annotations

import re

from playwright.sync_api import Page
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

from ai_qa.pages.chatby_portal_page import ChatbyPortalPage


class ChatbySessionsPage(ChatbyPortalPage):
    PATH = "/ChatSessions"

    def __init__(self, page: Page, base_url: str) -> None:
        super().__init__(page, base_url)
        self._heading = page.get_by_role("heading", name="Sessions", exact=True)
        self._rows = page.locator("tr[data-fb010-session-row]")
        self._headers = page.locator("#page-wrapper thead th")
        self._status_labels = self._rows.locator("[data-fb011-status-label]")
        self._live = page.locator("[data-fb011-realtime-state=connected]")
        self._times = self._rows.locator("time[data-utc]")
        self._content = page.locator("#page-wrapper")
        self._status = page.locator("#Status")
        self._date_from = page.locator("#DateFrom")
        self._apply = page.locator("#page-wrapper button", has_text="Apply")

    def open(self, query: str = "") -> None:
        # Live updates keep a connection open here, so the network never becomes idle.
        self._page.goto(f"{self._base_url}{self.PATH}{query}")
        self._heading.wait_for()

    def headers(self) -> list[str]:
        return [text.strip() for text in self._headers.all_inner_texts()]

    def row_count(self) -> int:
        return self._rows.count()

    def activity_times(self) -> list[tuple[str, str]]:
        """Return the exact UTC time and the shown local time of each row."""
        return [(time.get_attribute("data-utc"), time.inner_text().strip()) for time in self._times.all()]

    def statuses(self) -> set[str]:
        return {text.strip() for text in self._status_labels.all_inner_texts()}

    def selected_status(self) -> str:
        return self._status.locator("option:checked").inner_text().strip()

    def filter_by_status(self, status: str) -> None:
        self._status.select_option(label=status)
        self._submit_filter()

    def filter_from_date(self, iso_date: str) -> None:
        self._date_from.fill(iso_date)
        self._submit_filter()

    def _submit_filter(self) -> None:
        with self._page.expect_navigation(wait_until="domcontentloaded"):
            self._apply.click()

    def reload(self) -> None:
        self._page.reload(wait_until="domcontentloaded")

    def text(self) -> str:
        return " ".join(self._content.inner_text().split())

    def shown_range(self) -> tuple[int, int, int]:
        """Return the numbers of "Showing 1-25 of 38 sessions"."""
        match = re.search(r"Showing (\d+)-(\d+) of (\d+) sessions", self.text())
        return tuple(int(number) for number in match.groups()) if match else (0, 0, 0)

    def turn_page(self, name: str) -> None:
        with self._page.expect_navigation(wait_until="domcontentloaded"):
            self._content.get_by_text(name, exact=True).click()

    def wait_until_live(self) -> None:
        self._live.wait_for()

    def session_ids(self) -> list[str]:
        return self._rows.evaluate_all("rows => rows.map(row => row.dataset.fb011SessionRow)")

    def does_new_session_appear(self, link_name: str, known_ids: list[str]) -> bool:
        """Wait for a live update that adds a session of this link that was not listed before."""
        try:
            self._page.wait_for_function(
                """([name, known]) => [...document.querySelectorAll('tr[data-fb010-session-row]')]
                    .some(row => row.innerText.includes(name) && !known.includes(row.dataset.fb011SessionRow))""",
                arg=[link_name, known_ids],
            )
        except PlaywrightTimeoutError:
            return False
        return True

    def open_newest_session(self, link_name: str = "") -> None:
        self._rows.filter(has_text=link_name).first.get_by_role("link", name="Open").click()
        self._page.wait_for_url("**/ChatSessions/*")


class ChatbySessionDetailsPage(ChatbyPortalPage):
    def __init__(self, page: Page, base_url: str) -> None:
        super().__init__(page, base_url)
        self._transcript = page.locator("[data-fb011-transcript]")
        self._messages = page.locator("[data-fb011-transcript-message]")
        self._live = page.locator("[data-fb011-realtime-state=connected]")
        self._bot_state = page.locator("[data-fb011-operator-panel]").locator("xpath=..").locator(
            "[data-fb011-bot-state]"
        )
        self._pause = page.locator("[data-fb011-pause-bot] button")
        self._resume = page.locator("[data-fb011-resume-bot] button")
        self._operator_message = page.locator("#OperatorMessageBody")
        self._operator_send = page.locator("[data-fb011-operator-message-form] button[type=submit]")
        self._attachments = page.locator("[data-fb026-attachments]")

    def wait_until_live(self) -> None:
        self._live.wait_for()

    def wait_for_message(self, role: str, text: str) -> None:
        self._messages.filter(has_text=role).filter(has_text=text).first.wait_for()

    def message_count(self) -> int:
        return self._messages.count()

    def transcript_controls(self) -> int:
        """Count buttons, links and inputs inside the transcript, such as edit or delete."""
        return self._transcript.locator("button, a, input, textarea").count()

    def pause_bot(self) -> None:
        self._pause.click()
        self.confirm_dialog()
        self._bot_state.filter(has_text="Bot paused").wait_for()

    def resume_bot(self) -> None:
        self._resume.click()
        self.confirm_dialog()
        self._bot_state.filter(has_text="Bot active").wait_for()

    def can_write_as_operator(self) -> bool:
        return self._operator_message.is_visible() and self._operator_message.is_enabled()

    def can_control_bot(self) -> bool:
        return any(button.is_visible() and button.is_enabled() for button in (self._pause, self._resume))

    def send_as_operator(self, text: str) -> None:
        self._operator_message.fill(text)
        self._operator_send.click()

    def attachments_text(self) -> str:
        return self._attachments.inner_text().strip()
