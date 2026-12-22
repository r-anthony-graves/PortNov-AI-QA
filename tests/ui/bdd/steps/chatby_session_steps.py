"""Steps for ChatBy chat sessions, operator mode and the dashboard."""

from __future__ import annotations

import re
from datetime import date, timedelta
from typing import Any

import pytest
from playwright.sync_api import Page
from pytest_bdd import given, parsers, then, when

from ai_qa.pages.chatby_dashboard_page import ChatbyDashboardPage
from ai_qa.pages.chatby_portal_page import ChatbyPortalPage
from ai_qa.pages.chatby_sessions_page import ChatbySessionDetailsPage, ChatbySessionsPage


@pytest.fixture()
def sessions_page(page: Page, base_url: str, signed_in_portal: ChatbyPortalPage) -> ChatbySessionsPage:
    return ChatbySessionsPage(page, base_url)


@pytest.fixture()
def session_details(page: Page, base_url: str) -> ChatbySessionDetailsPage:
    return ChatbySessionDetailsPage(page, base_url)


@pytest.fixture()
def dashboard(page: Page, base_url: str, signed_in_portal: ChatbyPortalPage) -> ChatbyDashboardPage:
    return ChatbyDashboardPage(page, base_url)


# Session list


@given("I open the chat sessions")
@when("I open the chat sessions")
def open_sessions(sessions_page: ChatbySessionsPage) -> None:
    sessions_page.open()


@then(parsers.parse('the session list has the columns "{names}"'))
def session_columns(sessions_page: ChatbySessionsPage, names: str) -> None:
    assert [name for name in names.split(", ") if name not in sessions_page.headers()] == []


@when(parsers.parse('I filter the sessions by status "{status}"'))
def filter_status(sessions_page: ChatbySessionsPage, status: str) -> None:
    sessions_page.filter_by_status(status)


@then(parsers.parse('only "{status}" sessions are listed'))
def only_status(sessions_page: ChatbySessionsPage, status: str) -> None:
    assert sessions_page.selected_status() == status
    assert sessions_page.statuses() <= {status}


@when("I reload the chat sessions")
def reload_sessions(sessions_page: ChatbySessionsPage) -> None:
    sessions_page.reload()


@when("I filter the sessions from a date in the future")
def filter_future(sessions_page: ChatbySessionsPage) -> None:
    sessions_page.filter_from_date((date.today() + timedelta(days=30)).isoformat())


@then(parsers.parse('the session list says "{text}"'))
def sessions_say(sessions_page: ChatbySessionsPage, text: str) -> None:
    assert text in sessions_page.text()


@given("there is more than one page of sessions")
def several_pages(sessions_page: ChatbySessionsPage) -> None:
    sessions_page.open()
    if sessions_page.shown_range()[2] <= 25:
        pytest.skip("The account has 25 chat sessions or fewer")


@when(parsers.parse('I go to the "{name}" page of sessions'))
def turn_session_page(sessions_page: ChatbySessionsPage, name: str) -> None:
    sessions_page.turn_page(name)


@then(parsers.parse("the sessions from number {first:d} are shown"))
def sessions_from(sessions_page: ChatbySessionsPage, first: int) -> None:
    start, end, total = sessions_page.shown_range()
    assert start == first
    assert end == min(first + 24, total)
    assert sessions_page.row_count() == end - start + 1


# Session details and operator mode


@given(parsers.parse('I open the "{status}" session list and its newest session'))
def open_session_with_status(sessions_page: ChatbySessionsPage, status: str) -> None:
    sessions_page.open()
    sessions_page.filter_by_status(status)
    if sessions_page.row_count() == 0:
        pytest.skip(f"The account has no {status} chat session")
    sessions_page.open_newest_session()


@given("I watch the chat session list")
def watch_session_list(sessions_page: ChatbySessionsPage, world: dict[str, Any]) -> None:
    sessions_page.open()
    sessions_page.wait_until_live()
    world["known_sessions"] = sessions_page.session_ids()


@then(parsers.parse('the session of the chat link "{name}" appears without reloading'))
def session_appears(sessions_page: ChatbySessionsPage, world: dict[str, Any], name: str) -> None:
    # Older runs leave sessions with the same link name, so only a new one counts.
    assert sessions_page.does_new_session_appear(name, world["known_sessions"])


@given(parsers.parse('I watch the session of the chat link "{name}"'))
@when(parsers.parse('I watch the session of the chat link "{name}"'))
def watch_session(
    sessions_page: ChatbySessionsPage, session_details: ChatbySessionDetailsPage, name: str
) -> None:
    sessions_page.open()
    sessions_page.open_newest_session(name)
    session_details.wait_until_live()


@then(parsers.parse('the Portal shows the "{role}" message "{text}" without reloading'))
def live_message(session_details: ChatbySessionDetailsPage, role: str, text: str) -> None:
    session_details.wait_for_message(role, text)


@given("I pause the bot")
@when("I pause the bot")
def pause_bot(session_details: ChatbySessionDetailsPage) -> None:
    session_details.pause_bot()


@when("I resume the bot")
def resume_bot(session_details: ChatbySessionDetailsPage) -> None:
    session_details.resume_bot()


@then("I cannot write as the operator")
def operator_off(session_details: ChatbySessionDetailsPage) -> None:
    assert not session_details.can_write_as_operator()


@then("I can write as the operator")
def operator_on(session_details: ChatbySessionDetailsPage) -> None:
    assert session_details.can_write_as_operator()


@then("I cannot pause or resume the bot")
def bot_controls_off(session_details: ChatbySessionDetailsPage) -> None:
    assert not session_details.can_control_bot()


@when(parsers.parse('I write "{text}" as the operator'))
def write_as_operator(session_details: ChatbySessionDetailsPage, text: str) -> None:
    session_details.send_as_operator(text)


@when("I write only spaces as the operator")
def write_blank(session_details: ChatbySessionDetailsPage, world: dict[str, Any]) -> None:
    world["message_count"] = session_details.message_count()
    session_details.send_as_operator("   ")


@then("the transcript did not grow")
def transcript_same(session_details: ChatbySessionDetailsPage, world: dict[str, Any]) -> None:
    assert session_details.message_count() == world["message_count"]


@then("no message can be edited or deleted")
def transcript_read_only(session_details: ChatbySessionDetailsPage) -> None:
    assert session_details.transcript_controls() == 0


@then(parsers.parse('the attachments block says "{text}"'))
def attachments_say(session_details: ChatbySessionDetailsPage, text: str) -> None:
    assert session_details.attachments_text() == text


# Dashboard


@given("I open the dashboard")
@when("I open the dashboard")
def open_dashboard(dashboard: ChatbyDashboardPage) -> None:
    dashboard.open()


@when(parsers.parse('I open the dashboard with "{query}"'))
def open_dashboard_with(dashboard: ChatbyDashboardPage, query: str) -> None:
    dashboard.open(query)


@when(parsers.parse('I choose the dashboard period "{name}"'))
def choose_period(dashboard: ChatbyDashboardPage, name: str) -> None:
    dashboard.choose_period(name)


@when("I reload the dashboard")
def reload_dashboard(dashboard: ChatbyDashboardPage) -> None:
    dashboard.reload()


@when("I choose a start date after the end date")
def choose_wrong_dates(dashboard: ChatbyDashboardPage) -> None:
    dashboard.choose_dates(date.today(), date.today() - timedelta(days=10))


@then(parsers.parse('the dashboard period is "{name}"'))
def period_is(dashboard: ChatbyDashboardPage, name: str) -> None:
    assert dashboard.period() == name


@then(parsers.parse('the dashboard cards are "{names}"'))
def dashboard_cards(dashboard: ChatbyDashboardPage, names: str) -> None:
    assert dashboard.cards_in_order() == names.split(", ")


@then(parsers.parse('the dashboard says "{text}"'))
def dashboard_says(dashboard: ChatbyDashboardPage, text: str) -> None:
    assert text in dashboard.text()


@then(parsers.parse('the dashboard does not show "{text}"'))
def dashboard_hides(dashboard: ChatbyDashboardPage, text: str) -> None:
    assert text not in dashboard.text()


@then(parsers.parse("the dashboard covers {days:d} days"))
def dashboard_days(dashboard: ChatbyDashboardPage, days: int) -> None:
    start, end = re.search(r"Showing (\S+) to (\S+?)\.", dashboard.text()).groups()
    assert (date.fromisoformat(end) - date.fromisoformat(start)).days + 1 == days


@then("the abandoned percentage matches its session counts")
def abandoned_share(dashboard: ChatbyDashboardPage) -> None:
    percent, abandoned, total = re.search(
        r"Abandoned sessions (\d+)% (\d+) of (\d+) sessions abandoned", dashboard.text()
    ).groups()
    assert abs(int(percent) - 100 * int(abandoned) / int(total)) <= 0.5
