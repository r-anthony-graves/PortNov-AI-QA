"""Page object for ChatBy calendars: settings, events, month view and the public link."""

from __future__ import annotations

from datetime import date

from playwright.sync_api import Page

from ai_qa.pages.chatby_portal_page import ChatbyPortalPage


class ChatbyCalendarsPage(ChatbyPortalPage):
    PATH = "/Calendars"
    CREATE_PATH = "/Calendars/Create"

    def __init__(self, page: Page, base_url: str) -> None:
        super().__init__(page, base_url)
        self._content = page.locator("#page-wrapper .wrapper-content")
        self._create_fields = {
            "Name": page.locator("#Name"),
            "Start": page.locator("#AllowedStartTime"),
            "End": page.locator("#AllowedEndTime"),
            "Duration": page.locator("#AppointmentDurationMinutes"),
            "Interval": page.locator("#MinimumIntervalMinutes"),
            "Events per slot": page.locator("#MaxEventsPerSlot"),
            "Booking horizon": page.locator("#BookingHorizonDays"),
        }
        self._time_zone = page.locator("#TimeZoneId")
        self._weekdays = page.locator("[name=AllowedWeekdays]:visible")
        self._create_submit = self._content.locator("button[type=submit]", has_text="Save").first
        self._errors = self._content.locator(".text-danger")
        self._tabs = page.locator(".nav-tabs a")
        self._links = self._content.locator("table a")
        self._event_title = page.locator("#Title")
        self._event_date = page.locator("#LocalDate")
        self._event_start = page.locator("#LocalStartTime")
        self._event_notes = page.locator("#Notes")
        self._event_submit = page.locator("#calendar-add-event-tab button[type=submit]")
        self._event_rows = page.locator("#calendar-events-tab table").first.locator("tbody tr")
        self._month_events = page.locator(".fc-event")
        self._month_more = page.locator(".fc-more")
        self._excluded_date = page.locator("[name=ExcludedDateToAdd]")
        self._excluded_submit = page.get_by_role("button", name="Add excluded date")
        self._month_title = page.locator(".fc-toolbar h2")
        self._month_next = page.locator(".fc-next-button")
        self._event_window = page.locator(".modal.show")
        self._archive = page.get_by_role("button", name="Archive calendar")
        self._sync = page.locator("#calendar-sync-tab")
        self._public_name = page.get_by_test_id("fb058-public-link-name")
        self._public_period = self._sync.locator("[name=SharingPeriodDays]")
        self._public_notes = self._sync.locator("[name=IncludeNotesInIcs][type=checkbox]")
        self._public_save = self._sync.locator("button[type=submit]", has_text="Save")
        self._public_generate = self._sync.locator("button", has_text="Generate link")
        self._public_url = self._sync.locator("input[readonly]")
        self._calendar_path = ""

    # List and settings

    def open(self) -> None:
        self.open_path(self.PATH)

    def names(self) -> list[str]:
        return [text.strip() for text in self._links.all_inner_texts() if text.strip() != "Open"]

    def open_create_form(self) -> None:
        self.open_path(self.CREATE_PATH)

    def setting(self, name: str) -> str:
        return self._create_fields[name].input_value()

    def is_setting_accepted(self, name: str) -> bool:
        return self._create_fields[name].evaluate("element => element.checkValidity()")

    def fill_setting(self, name: str, value: str) -> None:
        self._create_fields[name].fill(value)

    def clear_weekdays(self) -> None:
        for weekday in self._weekdays.all():
            weekday.uncheck()

    def save_new_calendar(self) -> None:
        self._create_submit.click()
        self._page.wait_for_load_state("networkidle")

    def create(self, name: str, time_zone: str, interval: str) -> None:
        self.open_create_form()
        self.fill_setting("Name", name)
        self.fill_setting("Interval", interval)
        self._time_zone.select_option(value=time_zone)
        self.save_new_calendar()
        self._page.wait_for_url(lambda url: not url.endswith(self.CREATE_PATH))
        self._calendar_path = self.path().split("?")[0]

    def errors(self) -> list[str]:
        return self._visible_texts(self._errors)

    def tabs(self) -> list[str]:
        return [text.strip() for text in self._tabs.all_inner_texts()]

    def open_tab(self, tab: str) -> None:
        self.open_path(f"{self._calendar_path}?tab={tab}")

    def archive(self) -> None:
        self.open_tab("settings")
        self._archive.click()
        self.confirm_dialog_and_wait_for_page()

    def archive_by_name(self, name: str) -> None:
        self.open()
        self._links.filter(has_text=name).first.click()
        self._page.wait_for_load_state("networkidle")
        self._calendar_path = self.path().split("?")[0]
        self.archive()

    # Events

    def add_event(self, title: str, day: date, start: str, notes: str = "") -> None:
        self.open_tab("add")
        self._fill_event(title, day, start, notes)

    def move_event(self, title: str, day: date, start: str) -> None:
        self.open_tab("events")
        self._event_row(title).get_by_role("link", name="Edit").click()
        self._page.wait_for_load_state("networkidle")
        self._fill_event(title, day, start, "")

    def _fill_event(self, title: str, day: date, start: str, notes: str) -> None:
        self._event_title.fill(title)
        self._event_date.fill(day.isoformat())
        self._event_start.fill(start)
        self._event_notes.fill(notes)
        with self._page.expect_navigation(wait_until="networkidle"):
            self._event_submit.click()

    def _event_row(self, title: str):
        return self._event_rows.filter(has_text=title)

    def event_text(self, title: str) -> str:
        self.open_tab("events")
        row = self._event_row(title)
        return " ".join(row.inner_text().split()) if row.count() else ""

    def cancel_event(self, title: str) -> None:
        self.open_tab("events")
        self._event_row(title).get_by_role("button", name="Cancel").click()
        self.confirm_dialog_and_wait_for_page()

    def exclude_date(self, day: date) -> None:
        self.open_tab("settings")
        self._excluded_date.fill(day.isoformat())
        with self._page.expect_navigation(wait_until="networkidle"):
            self._excluded_submit.click()

    # Month view

    def more_events_label(self) -> str:
        return self._month_more.first.inner_text().strip()

    def show_all_events_of_busy_day(self) -> None:
        self._month_more.first.click()
        self._month_more.first.wait_for(state="hidden")

    def open_month(self, month: str) -> None:
        self.open_path(f"{self._calendar_path}?month={month}")

    def month(self) -> str:
        return self._month_title.inner_text().strip()

    def month_events(self) -> list[str]:
        self._month_events.first.wait_for()
        return [" ".join(text.split()) for text in self._month_events.all_inner_texts()]

    def show_next_month(self) -> None:
        self._month_next.click()

    def reload(self) -> None:
        self._page.reload(wait_until="networkidle")

    def open_event_window(self, title: str) -> str:
        self._month_events.filter(has_text=title).click()
        self._event_window.wait_for()
        return " ".join(self._event_window.inner_text().split())

    def editable_controls_in_event_window(self) -> int:
        return self._event_window.locator("input, textarea, select, a").count()

    # Public link

    def sharing_periods(self) -> list[str]:
        return [text.strip() for text in self._public_period.locator("option").all_inner_texts()]

    def sharing_period(self) -> str:
        return self._public_period.locator("option:checked").inner_text().strip()

    def shares_notes(self) -> bool:
        return self._public_notes.is_checked()

    def is_public_name_accepted(self, name: str) -> bool:
        self._public_name.fill(name)
        return self._public_name.evaluate("element => element.checkValidity()")

    def save_public_name(self, name: str) -> None:
        self._public_name.fill(name)
        with self._page.expect_navigation(wait_until="networkidle"):
            self._public_save.click()

    def generate_public_link(self) -> str:
        """Create the public link and return its address, which is shown only once."""
        with self._page.expect_navigation(wait_until="networkidle"):
            self._public_generate.click()
        return self._public_url.input_value()

    def shown_public_link(self) -> str:
        return self._public_url.input_value() if self._public_url.count() else ""

    def on_this_site(self, public_link: str) -> str:
        """Return the same calendar address on the tested site, whatever server name the link has."""
        return f"{self._base_url}/calendars/{public_link.split('/calendars/', 1)[1]}"

    def fetch_signed_out(self, address: str) -> tuple[int, str, str]:
        """Read an address as a visitor who is not signed in: status, content type and text."""
        visitor = self._page.context.browser.new_context()
        try:
            response = visitor.request.get(address)
            return response.status, response.headers.get("content-type", ""), response.text()
        finally:
            visitor.close()
