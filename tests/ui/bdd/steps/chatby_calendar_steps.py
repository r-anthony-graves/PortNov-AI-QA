"""Steps for ChatBy calendars. Every calendar that a scenario creates is archived afterwards."""

from __future__ import annotations

from datetime import date, datetime, timedelta
from typing import Any, Generator

import pytest
from playwright.sync_api import Page
from pytest_bdd import given, parsers, then, when

from ai_qa.pages.chatby_calendars_page import ChatbyCalendarsPage
from ai_qa.pages.chatby_portal_page import ChatbyPortalPage

TUESDAY = 1


@pytest.fixture()
def created_calendars() -> list[str]:
    return []


@pytest.fixture()
def calendars_page(
    page: Page, base_url: str, signed_in_portal: ChatbyPortalPage, created_calendars: list[str]
) -> Generator[ChatbyCalendarsPage, None, None]:
    calendars = ChatbyCalendarsPage(page, base_url)
    yield calendars
    calendars.open()
    for name in [name for name in calendars.names() if name in created_calendars]:
        calendars.archive_by_name(name)


def _day(name: str) -> date:
    """Return a day by its name in the scenario. "Tuesday" is always one to two weeks from now."""
    today = date.today()
    tuesday = today + timedelta(days=(TUESDAY - today.weekday()) % 7 + 7)
    days = {
        "Tuesday": tuesday,
        "Wednesday": tuesday + timedelta(days=1),
        "Saturday": tuesday + timedelta(days=4),
        "a day after the booking horizon": tuesday + timedelta(days=35),
    }
    return days[name]


@given(parsers.parse('I have a calendar "{name}" with {minutes} minutes between events'))
@when(parsers.parse('I have a calendar "{name}" with {minutes} minutes between events'))
def have_calendar(
    calendars_page: ChatbyCalendarsPage,
    created_calendars: list[str],
    portal_data: dict[str, Any],
    name: str,
    minutes: str,
) -> None:
    created_calendars.append(name)
    calendars_page.create(name, portal_data["calendar_time_zone"], minutes)


@given("I open the form for a new calendar")
@when("I open the form for a new calendar")
def open_calendar_form(calendars_page: ChatbyCalendarsPage) -> None:
    calendars_page.open_create_form()


@then(parsers.parse('the calendar setting "{name}" is "{value}"'))
def calendar_setting(calendars_page: ChatbyCalendarsPage, name: str, value: str) -> None:
    assert calendars_page.setting(name) == value


@when(parsers.re(r'I try to save the calendar "(?P<calendar>[^"]+)" with "(?P<field>[^"]+)" set to "(?P<value>.*)"'))
def save_wrong_calendar(
    calendars_page: ChatbyCalendarsPage, created_calendars: list[str], calendar: str, field: str, value: str
) -> None:
    created_calendars.append(calendar)
    calendars_page.fill_setting("Name", calendar)
    calendars_page.fill_setting(field, value)
    calendars_page.save_new_calendar()


@when(parsers.parse('I try to save the calendar "{calendar}" without any weekday'))
def save_without_weekdays(calendars_page: ChatbyCalendarsPage, created_calendars: list[str], calendar: str) -> None:
    created_calendars.append(calendar)
    calendars_page.fill_setting("Name", calendar)
    calendars_page.clear_weekdays()
    calendars_page.save_new_calendar()


@then(parsers.parse('the calendar setting "{name}" is refused'))
def calendar_setting_refused(calendars_page: ChatbyCalendarsPage, name: str) -> None:
    assert not calendars_page.is_setting_accepted(name)


@then(parsers.parse('the calendar form shows the error "{message}"'))
def calendar_error(calendars_page: ChatbyCalendarsPage, message: str) -> None:
    assert message in calendars_page.errors()


@then(parsers.parse('the calendar "{name}" is not in the list'))
def calendar_missing(calendars_page: ChatbyCalendarsPage, name: str) -> None:
    calendars_page.open()
    assert name not in calendars_page.names()


@then(parsers.parse('the calendar "{name}" is in the list'))
def calendar_listed(calendars_page: ChatbyCalendarsPage, name: str) -> None:
    calendars_page.open()
    assert name in calendars_page.names()


@then(parsers.parse('the calendar has the tabs "{names}"'))
def calendar_tabs(calendars_page: ChatbyCalendarsPage, names: str) -> None:
    assert calendars_page.tabs() == names.split(", ")


@when("I archive the calendar")
def archive_calendar(calendars_page: ChatbyCalendarsPage) -> None:
    calendars_page.archive()


# Events


@given(parsers.parse('I add the event "{title}" on "{day}" at "{start}"'))
@when(parsers.parse('I add the event "{title}" on "{day}" at "{start}"'))
def add_event(calendars_page: ChatbyCalendarsPage, title: str, day: str, start: str) -> None:
    calendars_page.add_event(title, _day(day), start)


@given(parsers.parse('I add the event "{title}" on "{day}" at "{start}" with the note "{note}"'))
def add_event_with_note(calendars_page: ChatbyCalendarsPage, title: str, day: str, start: str, note: str) -> None:
    calendars_page.add_event(title, _day(day), start, note)


@given(parsers.parse('I add {count:d} events on "{day}" from "{start}" on'))
def add_events(calendars_page: ChatbyCalendarsPage, count: int, day: str, start: str) -> None:
    hour = int(start.split(":")[0])
    for number in range(count):
        calendars_page.add_event(f"Visit {number + 1}", _day(day), f"{hour + number:02d}:00")


@given(parsers.parse('I close the calendar on "{day}"'))
def exclude_day(calendars_page: ChatbyCalendarsPage, day: str) -> None:
    calendars_page.exclude_date(_day(day))


@when(parsers.parse('I move the event "{title}" to "{day}" at "{start}"'))
def move_event(calendars_page: ChatbyCalendarsPage, title: str, day: str, start: str) -> None:
    calendars_page.move_event(title, _day(day), start)


@when(parsers.parse('I cancel the event "{title}"'))
def cancel_event(calendars_page: ChatbyCalendarsPage, title: str) -> None:
    calendars_page.cancel_event(title)


@then(parsers.parse('the event "{title}" takes place from "{start}" to "{end}"'))
def event_time(calendars_page: ChatbyCalendarsPage, title: str, start: str, end: str) -> None:
    assert f"{start} - {end}" in calendars_page.event_text(title)


@then(parsers.parse('the event "{title}" is not active'))
def event_not_active(calendars_page: ChatbyCalendarsPage, title: str) -> None:
    assert "Active" not in calendars_page.event_text(title)


@then(parsers.parse('there is no event "{title}"'))
def no_event(calendars_page: ChatbyCalendarsPage, title: str) -> None:
    assert calendars_page.event_text(title) == ""


# Month view


@when(parsers.parse('I open the month of "{day}"'))
def open_month_of(calendars_page: ChatbyCalendarsPage, day: str) -> None:
    calendars_page.open_month(f"{_day(day):%Y-%m}")


@when(parsers.parse('I open the month "{month}"'))
def open_month(calendars_page: ChatbyCalendarsPage, month: str) -> None:
    calendars_page.open_month(month)


@when("I show the next month")
def next_month(calendars_page: ChatbyCalendarsPage) -> None:
    calendars_page.show_next_month()


@when("I reload the calendar")
def reload_calendar(calendars_page: ChatbyCalendarsPage) -> None:
    calendars_page.reload()


@then("the calendar shows the current month")
def current_month(calendars_page: ChatbyCalendarsPage) -> None:
    assert calendars_page.month() == f"{date.today():%B %Y}"


@then("the calendar shows the next month")
def shows_next_month(calendars_page: ChatbyCalendarsPage) -> None:
    following = date.today().replace(day=1) + timedelta(days=32)
    assert calendars_page.month() == f"{following:%B %Y}"


@then(parsers.parse('the month shows the event "{text}"'))
def month_shows(calendars_page: ChatbyCalendarsPage, text: str) -> None:
    assert text in calendars_page.month_events()


@then(parsers.parse('the busy day shows "{label}"'))
def busy_day(calendars_page: ChatbyCalendarsPage, label: str) -> None:
    assert calendars_page.more_events_label() == label


@when("I open the hidden events of the busy day")
def open_busy_day(calendars_page: ChatbyCalendarsPage) -> None:
    calendars_page.show_all_events_of_busy_day()


@then(parsers.parse('the calendar shows {count:d} events of "{day}"'))
def day_events(calendars_page: ChatbyCalendarsPage, count: int, day: str) -> None:
    shown = _day(day)
    assert calendars_page.month() == f"{shown:%B} {shown.day}, {shown.year}"
    assert len(calendars_page.month_events()) == count


@then(parsers.parse('the event window of "{title}" can only be read and shows "{text}"'))
def event_window(calendars_page: ChatbyCalendarsPage, title: str, text: str) -> None:
    assert text in calendars_page.open_event_window(title)
    assert calendars_page.editable_controls_in_event_window() == 0


# Public link


@when("I open the Sync tab of the calendar")
def open_sync(calendars_page: ChatbyCalendarsPage) -> None:
    calendars_page.open_tab("sync")


@then(parsers.parse('I can share the calendar for "{periods}" and "{default}" is chosen'))
def sharing_periods(calendars_page: ChatbyCalendarsPage, periods: str, default: str) -> None:
    assert calendars_page.sharing_periods() == periods.split(", ")
    assert calendars_page.sharing_period() == default


@then("notes are not shared")
def notes_not_shared(calendars_page: ChatbyCalendarsPage) -> None:
    assert not calendars_page.shares_notes()


@then(parsers.parse('the public name "{name}" is refused'))
def public_name_refused(calendars_page: ChatbyCalendarsPage, name: str) -> None:
    assert not calendars_page.is_public_name_accepted(name)


@when(parsers.parse('I share the calendar with a new public name that starts with "{start}"'))
def share_calendar(calendars_page: ChatbyCalendarsPage, world: dict[str, Any], start: str) -> None:
    # ChatBy never frees the name of an archived calendar, so every run needs its own name.
    world["public_name"] = f"{start}-{datetime.now():%Y%m%d%H%M%S%f}"
    calendars_page.open_tab("sync")
    calendars_page.save_public_name(world["public_name"])
    world["public_link"] = calendars_page.generate_public_link()


@when("I give the calendar the same public name")
def reuse_public_name(calendars_page: ChatbyCalendarsPage, world: dict[str, Any]) -> None:
    calendars_page.open_tab("sync")
    calendars_page.save_public_name(world["public_name"])


@then("the public link starts with the address of the Portal")
def public_link_address(world: dict[str, Any], base_url: str) -> None:
    server = world["public_link"].split("/calendars/")[0]
    assert server == base_url


@then(parsers.parse('someone who is not signed in reads the event "{title}" without the note "{note}"'))
def public_link_readable(calendars_page: ChatbyCalendarsPage, world: dict[str, Any], title: str, note: str) -> None:
    status, content_type, text = calendars_page.fetch_signed_out(calendars_page.on_this_site(world["public_link"]))
    assert (status, content_type.split(";")[0]) == (200, "text/calendar")
    assert f"SUMMARY:{title}" in text
    assert note not in text


@then("the public link no longer works")
def public_link_closed(calendars_page: ChatbyCalendarsPage, world: dict[str, Any]) -> None:
    assert calendars_page.fetch_signed_out(calendars_page.on_this_site(world["public_link"]))[0] == 404


@then("the public link does not work with a wrong or missing key")
def public_link_wrong_key(calendars_page: ChatbyCalendarsPage, world: dict[str, Any]) -> None:
    address = calendars_page.on_this_site(world["public_link"])
    assert calendars_page.fetch_signed_out(f"{address[:-4]}zzzz")[0] == 404
    assert calendars_page.fetch_signed_out(address.split("?")[0])[0] == 404


@then("the key of the public link is hidden after a reload")
def public_link_hidden(calendars_page: ChatbyCalendarsPage, world: dict[str, Any]) -> None:
    calendars_page.open_tab("sync")
    is_hidden = world["public_link"].split("token=")[1] not in calendars_page.shown_public_link()
    assert is_hidden, "The full public link is still shown"
