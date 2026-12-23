"""Steps for ChatBy usage, branding, the Send Link window and conversations.

No step sends a real email or SMS.
"""

from __future__ import annotations

import base64
from typing import Any

import pytest
from playwright.sync_api import Page
from pytest_bdd import given, parsers, then, when

from ai_qa.pages.chatby_links_page import ChatbyLinksPage
from ai_qa.pages.chatby_plans_page import ChatbyUsagePage
from ai_qa.pages.chatby_portal_page import ChatbyPortalPage
from ai_qa.pages.chatby_send_link_page import ChatbySendLinkWindow
from ai_qa.pages.chatby_template_editor_page import ChatbyTemplateEditorPage

ONE_PIXEL_PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
)


@pytest.fixture()
def usage_page(page: Page, base_url: str, signed_in_portal: ChatbyPortalPage) -> ChatbyUsagePage:
    return ChatbyUsagePage(page, base_url)


@pytest.fixture()
def send_window(page: Page) -> ChatbySendLinkWindow:
    return ChatbySendLinkWindow(page)


# Usage


@given("I open the usage page")
@when("I open the usage page")
def open_usage(usage_page: ChatbyUsagePage) -> None:
    usage_page.open()


@then(parsers.parse('the usage of "{name}" has a limit of "{limit}"'))
def usage_limit(usage_page: ChatbyUsagePage, name: str, limit: str) -> None:
    assert usage_page.rows()[name][1] == limit


@then(parsers.parse('"{name}" is "{status}" on the usage page'))
def usage_status(usage_page: ChatbyUsagePage, name: str, status: str) -> None:
    assert usage_page.rows()[name][0] == status


@then("every usage row has a readable name and a description")
def usage_rows_readable(usage_page: ChatbyUsagePage) -> None:
    descriptions = usage_page.descriptions()
    assert descriptions
    assert [name for name, description in descriptions.items() if " " not in description] == []
    # A technical key such as MonthlySmsMessages has capitals inside one word.
    words = [word for name in descriptions for word in name.split()]
    assert [word for word in words if not (word.isupper() or word[1:].islower())] == []


@then(parsers.parse('the usage table has no "{name}" column'))
def no_usage_column(usage_page: ChatbyUsagePage, name: str) -> None:
    assert name not in usage_page.headers()


@given(parsers.parse('I note the usage of "{name}"'))
def note_usage(usage_page: ChatbyUsagePage, world: dict[str, Any], name: str) -> None:
    usage_page.open()
    world.setdefault("usage", {})[name] = usage_page.consumed(name)


@then(parsers.parse('the usage of "{name}" went up by {count:d}'))
def usage_went_up(usage_page: ChatbyUsagePage, world: dict[str, Any], name: str, count: int) -> None:
    usage_page.open()
    assert usage_page.consumed(name) - world["usage"][name] == count


@then(parsers.parse('the usage page says "{text}"'))
def usage_says(usage_page: ChatbyUsagePage, text: str) -> None:
    assert text in usage_page.text()


@then(parsers.parse('I can ask for a warning about "{names}"'))
def warning_limits(usage_page: ChatbyUsagePage, names: str) -> None:
    assert usage_page.notification_limits() == names.split(", ")


@when("I save the usage warnings without choosing a limit")
def save_no_limit(usage_page: ChatbyUsagePage) -> None:
    usage_page.save_without_a_limit()


@then(parsers.parse('the usage page shows the error "{message}"'))
def usage_error(usage_page: ChatbyUsagePage, message: str) -> None:
    assert message in usage_page.errors()


@then(parsers.parse('a warning at "{percent}" percent is refused'))
def percent_refused(usage_page: ChatbyUsagePage, percent: str) -> None:
    assert not usage_page.is_threshold_accepted(percent)


# Tabs of a chat template that depend on the plan


@when(parsers.parse('I open the "{name}" tab of the chat template'))
def open_template_tab(editor: ChatbyTemplateEditorPage, name: str) -> None:
    editor.open_tab(name)


@then(parsers.parse('the "{name}" tab is off with the note "{note}"'))
def template_tab_off(editor: ChatbyTemplateEditorPage, name: str, note: str) -> None:
    assert note in editor.tab_text(name)
    assert editor.enabled_controls(name) == 0


@then(parsers.parse('the "{tab}" tab lists the events "{names}"'))
def template_tab_events(editor: ChatbyTemplateEditorPage, tab: str, names: str) -> None:
    assert editor.events(tab) == names.split(", ")


@then(parsers.parse('the "{name}" tab says "{text}"'))
def template_tab_says(editor: ChatbyTemplateEditorPage, name: str, text: str) -> None:
    assert text in editor.tab_text(name)


# Send Link window


@given(parsers.parse('I open the Send Link window of the chat link "{name}"'))
@when(parsers.parse('I open the Send Link window of the chat link "{name}"'))
def open_send_window(links_page: ChatbyLinksPage, send_window: ChatbySendLinkWindow, name: str) -> None:
    links_page.choose_action(name, "Send Link")
    send_window.wait_until_open()


@then(parsers.parse('the Send Link window shows the full address of the chat link "{name}"'))
def send_window_link(links_page: ChatbyLinksPage, send_window: ChatbySendLinkWindow, name: str) -> None:
    assert send_window.link() == links_page.link(name).url


@then(parsers.parse('the email preview holds the full address of the chat link "{name}"'))
def preview_link(links_page: ChatbyLinksPage, send_window: ChatbySendLinkWindow, name: str) -> None:
    assert links_page.link(name).url in send_window.preview()


@then("the email preview has no unfilled placeholder")
def preview_filled(send_window: ChatbySendLinkWindow) -> None:
    assert "{{" not in send_window.preview()


@then(parsers.parse('the Send Link window says "{text}"'))
def send_window_says(send_window: ChatbySendLinkWindow, text: str) -> None:
    assert text in send_window.text()


@when(parsers.parse('I enter the recipient "{recipient}"'))
def enter_recipient(send_window: ChatbySendLinkWindow, recipient: str) -> None:
    send_window.fill_recipient(recipient)


@when("I tick the permission box")
def tick_permission(send_window: ChatbySendLinkWindow) -> None:
    send_window.give_permission()


@then(parsers.parse('the permission box says "{label}" and is not ticked'))
def permission_unticked(send_window: ChatbySendLinkWindow, label: str) -> None:
    assert send_window.permission_label() == label
    assert not send_window.has_permission()


@then("I can send the link")
def can_send(send_window: ChatbySendLinkWindow) -> None:
    assert send_window.can_send()


@then("I cannot send the link")
def cannot_send(send_window: ChatbySendLinkWindow) -> None:
    assert not send_window.can_send()


@when("I close the Send Link window")
def close_send_window(send_window: ChatbySendLinkWindow) -> None:
    send_window.cancel()


@when(parsers.parse('I try to send the link to the invalid address "{recipient}"'))
def send_to_invalid(send_window: ChatbySendLinkWindow, recipient: str) -> None:
    send_window.fill_recipient(recipient)
    send_window.give_permission()
    send_window.send()


@then(parsers.parse('the recipient is still "{recipient}"'))
def recipient_kept(send_window: ChatbySendLinkWindow, recipient: str) -> None:
    assert send_window.recipient() == recipient


@then(parsers.parse("the email preview is at most {height:d} pixels high and scrolls"))
def preview_height(send_window: ChatbySendLinkWindow, height: int) -> None:
    assert send_window.preview_height() <= height
    assert send_window.is_preview_scrollable()


@when(parsers.parse('a forged request sends the link to "{recipient}" without permission'))
def forged_send(send_window: ChatbySendLinkWindow, world: dict[str, Any], recipient: str) -> None:
    world["status"], world["body"] = send_window.send_without_permission(recipient)


@then(parsers.parse('the answer has the reason "{reason}" and the message "{message}"'))
def forged_answer(world: dict[str, Any], reason: str, message: str) -> None:
    body = world["body"]
    assert (body.get("failureReason"), body.get("message"), body.get("attemptId")) == (reason, message, None)


# Conversations


@then(parsers.parse('the visitor can read "{link}" at the page "{title}"'))
def legal_page(world: dict[str, Any], link: str, title: str) -> None:
    assert title in world["visitor"].open_legal_page(link)


@when("the visitor sends only spaces")
def visitor_sends_spaces(world: dict[str, Any]) -> None:
    world["visitor"].send("   ")


@when(parsers.parse("the visitor sends a message of {length:d} characters"))
def visitor_sends_long(world: dict[str, Any], length: int) -> None:
    world["visitor"].send("a" * length)


@when(parsers.parse('the visitor types "{message}" and presses Enter'))
def visitor_sends(world: dict[str, Any], message: str) -> None:
    world["visitor"].send_with_enter_key(message)


@when("the visitor tries to attach a picture")
def visitor_attaches(world: dict[str, Any]) -> None:
    world["visitor"].attach_file("qa.png", ONE_PIXEL_PNG)


@when("the visitor reloads the page")
def visitor_reloads(world: dict[str, Any]) -> None:
    world["visitor"].reload()


@given("the visitor uses a phone-sized screen")
@when("the visitor uses a phone-sized screen")
def visitor_phone(world: dict[str, Any]) -> None:
    world["visitor"].use_phone_size()


@when(parsers.parse("the chat has {count:d} messages"))
@then(parsers.parse("the chat has {count:d} messages"))
def chat_has_messages(world: dict[str, Any], count: int) -> None:
    if count:
        world["visitor"].wait_for_messages(count)
    assert len(world["visitor"].messages()) == count


@then(parsers.parse('message {number:d} of the chat contains "{text}"'))
def chat_message(world: dict[str, Any], number: int, text: str) -> None:
    assert text in world["visitor"].messages()[number - 1]


@then(parsers.parse('the visitor is told "{text}"'))
def visitor_told(world: dict[str, Any], text: str) -> None:
    assert world["visitor"].does_text_appear(text)


@then("the assistant does not answer")
def no_answer(world: dict[str, Any]) -> None:
    assert not world["visitor"].does_reply_appear()


@then("the visitor can still write a message")
def visitor_can_write(world: dict[str, Any]) -> None:
    assert world["visitor"].is_message_box_shown()


@then("the message box is empty")
def message_box_empty(world: dict[str, Any]) -> None:
    assert world["visitor"].typed_message() == ""


@then("the visitor sees no message box")
def no_message_box(world: dict[str, Any]) -> None:
    assert not world["visitor"].is_message_box_shown()


@then("the chat page fits the screen without scrolling")
def chat_fits(world: dict[str, Any]) -> None:
    assert world["visitor"].fits_the_screen()


@then(parsers.parse("the chat logo is {width:d} by {height:d} pixels"))
def chat_logo(world: dict[str, Any], width: int, height: int) -> None:
    assert world["visitor"].logo_size() == (width, height)
