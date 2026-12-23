"""Steps that assign a calendar to the existing chat template and remove it afterwards."""

from __future__ import annotations

from typing import Any, Generator

import pytest
from playwright.sync_api import Page
from pytest_bdd import given, parsers, then, when

from ai_qa.pages.chatby_calendars_page import ChatbyCalendarsPage
from ai_qa.pages.chatby_template_calendar_page import ChatbyTemplateCalendarPage


@pytest.fixture()
def template_calendar(
    page: Page, base_url: str, edit_path: str, calendars_page: ChatbyCalendarsPage
) -> Generator[ChatbyTemplateCalendarPage, None, None]:
    # This fixture uses calendars_page, so the calendar is removed from the template before it is archived.
    tab = ChatbyTemplateCalendarPage(page, base_url, edit_path)
    tab.open()
    if tab.assigned_calendar() != tab.NO_CALENDAR:
        pytest.skip("The existing chat template already has a calendar")
    yield tab
    tab.open()
    if tab.assigned_calendar() != tab.NO_CALENDAR:
        tab.remove_assignment()
        tab.notification()


@given("I open the Calendars tab of an existing chat template")
@when("I open the Calendars tab again")
def open_calendar_tab(template_calendar: ChatbyTemplateCalendarPage) -> None:
    template_calendar.open()


@then("the chat template offers only my active calendars and one can be chosen")
def offers_active_calendars(
    template_calendar: ChatbyTemplateCalendarPage, created_calendars: list[str], portal_data: dict[str, Any]
) -> None:
    active = [f"{name} ({portal_data['calendar_time_zone']})" for name in created_calendars]
    assert template_calendar.offered_calendars() == [template_calendar.NO_CALENDAR, *active]
    assert template_calendar.is_single_choice()


@when(parsers.re(r'I assign the calendar "(?P<name>[^"]+)" with the event title "(?P<title>.*)"'))
def assign_calendar(template_calendar: ChatbyTemplateCalendarPage, name: str, title: str) -> None:
    template_calendar.assign(name, title)


@when("I remove the calendar from the chat template")
def remove_calendar(template_calendar: ChatbyTemplateCalendarPage) -> None:
    template_calendar.remove_assignment()


@then("the chat template has no calendar")
def no_calendar(template_calendar: ChatbyTemplateCalendarPage) -> None:
    assert template_calendar.assigned_calendar() == template_calendar.NO_CALENDAR


@then(parsers.parse('the chat template uses the calendar "{name}" with the event title "{title}"'))
def uses_calendar(template_calendar: ChatbyTemplateCalendarPage, name: str, title: str) -> None:
    assert template_calendar.assigned_calendar().startswith(f"{name} (")
    assert template_calendar.event_title() == title
