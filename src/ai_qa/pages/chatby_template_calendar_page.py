"""Page object for the Calendars tab of a ChatBy chat template."""

from __future__ import annotations

from playwright.sync_api import Page

from ai_qa.pages.chatby_portal_page import ChatbyPortalPage


class ChatbyTemplateCalendarPage(ChatbyPortalPage):
    NO_CALENDAR = "No calendar"

    def __init__(self, page: Page, base_url: str, edit_path: str) -> None:
        super().__init__(page, base_url)
        self._tab_path = f"{edit_path}?tab=calendars"
        self._calendar = page.locator("#chat-template-calendar-id")
        self._event_title = page.locator("#chat-template-calendar-title")
        self._save = page.locator("[data-chat-template-save]")

    def open(self) -> None:
        self.open_path(self._tab_path)

    def offered_calendars(self) -> list[str]:
        """Return the calendars in the list. Each one is shown as "Name (time zone)"."""
        return [text.strip() for text in self._calendar.locator("option").all_inner_texts()]

    def is_single_choice(self) -> bool:
        return self._calendar.get_attribute("multiple") is None

    def assigned_calendar(self) -> str:
        return self._calendar.locator("option:checked").inner_text().strip()

    def event_title(self) -> str:
        return self._event_title.input_value()

    def assign(self, calendar: str, event_title: str) -> None:
        self._calendar.select_option(value=self._calendar_id(calendar))
        self._event_title.fill(event_title)
        self._save.click()

    def remove_assignment(self) -> None:
        self.assign(self.NO_CALENDAR, "")

    def _calendar_id(self, calendar: str) -> str:
        return self._calendar.locator("option", has_text=calendar).get_attribute("value")
