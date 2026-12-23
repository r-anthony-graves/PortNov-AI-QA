"""Steps for what ChatBy keeps after a chat: contacts, the dialog export and local times."""

from __future__ import annotations

import re
from datetime import datetime, timedelta, timezone
from typing import Any, Callable, Generator

import pytest
from playwright.sync_api import Browser, BrowserContext, Page
from pytest_bdd import given, parsers, then, when

from ai_qa.pages.chatby_contacts_page import ChatbyContactsPage
from ai_qa.pages.chatby_export_page import ChatbyExportPage
from ai_qa.pages.chatby_portal_page import ChatbyPortalPage
from ai_qa.pages.chatby_sessions_page import ChatbySessionsPage


@pytest.fixture()
def contacts_page(
    page: Page, base_url: str, signed_in_portal: ChatbyPortalPage, portal_data: dict[str, Any]
) -> Generator[ChatbyContactsPage, None, None]:
    contacts = ChatbyContactsPage(page, base_url)
    _delete_test_contact(contacts, portal_data["contact_name"])
    yield contacts
    _delete_test_contact(contacts, portal_data["contact_name"])


def _delete_test_contact(contacts: ChatbyContactsPage, name: str) -> None:
    contacts.open()
    while contacts.count(name):
        contacts.ask_to_delete(name)
        contacts.confirm_dialog_and_wait_for_page()


@pytest.fixture()
def export_page(page: Page, base_url: str, signed_in_portal: ChatbyPortalPage) -> ChatbyExportPage:
    return ChatbyExportPage(page, base_url)


# Contacts


@given("the test contact does not exist")
def no_test_contact(contacts_page: ChatbyContactsPage, portal_data: dict[str, Any]) -> None:
    assert contacts_page.count(portal_data["contact_name"]) == 0


@when("I open the contacts")
def open_contacts(contacts_page: ChatbyContactsPage) -> None:
    contacts_page.open()


@then(parsers.parse('the contact "{name}" appears with "{text}"'))
def contact_appears(contacts_page: ChatbyContactsPage, name: str, text: str) -> None:
    assert contacts_page.does_contact_show(name, text)


@then(parsers.parse('there is one contact "{name}" with {count:d} sessions'))
def one_contact(contacts_page: ChatbyContactsPage, name: str, count: int) -> None:
    assert contacts_page.count(name) == 1
    assert f"Sessions {count}" in contacts_page.text(name)


@then(parsers.parse('there is no contact "{name}"'))
def no_contact(contacts_page: ChatbyContactsPage, name: str) -> None:
    contacts_page.open()
    assert contacts_page.count(name) == 0


@then(parsers.parse('the contact list has the columns "{names}"'))
def contact_columns(contacts_page: ChatbyContactsPage, names: str) -> None:
    assert contacts_page.headers() == names.split(", ")


@when(parsers.parse('I open the sessions of the contact "{name}"'))
def open_contact_sessions(contacts_page: ChatbyContactsPage, world: dict[str, Any], name: str) -> None:
    world["contact_sessions"] = contacts_page.open_sessions(name)


@then(parsers.parse("{count:d} sessions are listed"))
def listed_sessions(sessions_page: ChatbySessionsPage, count: int) -> None:
    assert sessions_page.row_count() == count


@when(parsers.parse('I ask to delete the contact "{name}"'))
def ask_to_delete_contact(contacts_page: ChatbyContactsPage, name: str) -> None:
    contacts_page.open()
    contacts_page.ask_to_delete(name)


@when("I open the old address of the contact sessions")
def open_old_contact_sessions(sessions_page: ChatbySessionsPage, world: dict[str, Any]) -> None:
    sessions_page.open(world["contact_sessions"].removeprefix(sessions_page.PATH))


@when(parsers.parse('I open the chat sessions with "{query}"'))
def open_sessions_with(sessions_page: ChatbySessionsPage, query: str) -> None:
    sessions_page.open(query)


@then("chat sessions are listed")
def sessions_listed(sessions_page: ChatbySessionsPage) -> None:
    assert sessions_page.row_count() > 0


# Dialog export


@given("I open the dialog export")
def open_export(export_page: ChatbyExportPage) -> None:
    export_page.open()


@then(parsers.parse('the export has the filters "{names}"'))
def export_filters(export_page: ChatbyExportPage, names: str) -> None:
    assert export_page.filter_names() == names.split(", ")


@then(parsers.parse('the export has the columns "{names}"'))
def export_columns(export_page: ChatbyExportPage, names: str) -> None:
    assert export_page.headers() == names.split(", ")


@then(parsers.parse('the export offers "{formats}" but no download is possible'))
def export_blocked(export_page: ChatbyExportPage, formats: str) -> None:
    assert export_page.download_formats() == formats.split(", ")
    assert export_page.enabled_downloads() == 0


@when(parsers.parse('I filter the export by "{name}" "{value}"'))
def filter_export(export_page: ChatbyExportPage, name: str, value: str) -> None:
    export_page.filter_by(name, value)


@when(parsers.parse('I filter the export from "{start}" to "{end}"'))
def filter_export_dates(export_page: ChatbyExportPage, start: str, end: str) -> None:
    export_page.filter_by_dates(start, end)


@when("I reload the dialog export")
def reload_export(export_page: ChatbyExportPage) -> None:
    export_page.reload()


@then(parsers.parse('the export filter "{name}" is "{value}"'))
def export_filter_is(export_page: ChatbyExportPage, name: str, value: str) -> None:
    assert export_page.filter_value(name) == value


@then(parsers.parse('every listed dialog has "{value}" in the column "{column}"'))
def export_column_is(export_page: ChatbyExportPage, value: str, column: str) -> None:
    assert set(export_page.column(column)) == {value}


@then(parsers.parse('the export says "{text}"'))
def export_says(export_page: ChatbyExportPage, text: str) -> None:
    assert text in export_page.text()


@given(parsers.parse("more than {count:d} dialogs match the export filters"))
def many_dialogs(export_page: ChatbyExportPage, count: int) -> None:
    if export_page.matching_dialogs() <= count:
        pytest.skip(f"The account has {count} dialogs or fewer")


@then(parsers.parse('every time in the export looks like "MM/dd/yyyy h:mm AM (zone)", or "-" when there is none'))
def export_time_format(export_page: ChatbyExportPage) -> None:
    pattern = r"\d{2}/\d{2}/\d{4} \d{1,2}:\d{2} [AP]M \([^)]+\)"
    for column in ("Started", "Last activity"):
        assert [text for text in export_page.column(column) if not re.fullmatch(pattern, text)] == []
    completed = export_page.column("Completed")
    assert [text for text in completed if text != "-" and not re.fullmatch(pattern, text)] == []


# Local times


@pytest.fixture()
def sessions_in_time_zone(
    page: Page, browser: Browser, base_url: str, signed_in_portal: ChatbyPortalPage
) -> Generator[Callable[[str], ChatbySessionsPage], None, None]:
    """Return an action that opens the session list, still signed in, on a computer in another time zone."""
    contexts: list[BrowserContext] = []

    def _open(time_zone: str) -> ChatbySessionsPage:
        contexts.append(
            browser.new_context(
                locale="en-US", timezone_id=time_zone, storage_state=page.context.storage_state()
            )
        )
        sessions = ChatbySessionsPage(contexts[-1].new_page(), base_url)
        sessions.open()
        return sessions

    yield _open
    for context in contexts:
        context.close()


@when(parsers.parse('I open the chat sessions on a computer in the time zone "{name}"'))
def open_in_time_zone(
    sessions_in_time_zone: Callable[[str], ChatbySessionsPage], world: dict[str, Any], name: str
) -> None:
    world["sessions_page"] = sessions_in_time_zone(name)


@then(parsers.parse("the session times are the UTC times {hours:d} hours shifted"))
def session_times_local(world: dict[str, Any], hours: int) -> None:
    zone = timezone(timedelta(hours=hours))
    times = world["sessions_page"].activity_times()
    assert times
    for exact, shown in times:
        local = datetime.fromisoformat(exact.replace("Z", "+00:00")).astimezone(zone)
        clock = f"{local.hour % 12 or 12}:{local:%M %p}"
        assert f"{local:%b} {local.day}, {local.year}, {clock}" in shown.replace("\u202f", " ")
