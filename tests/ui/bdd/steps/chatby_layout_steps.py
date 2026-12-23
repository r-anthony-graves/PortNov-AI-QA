"""Steps for the parts shared by all ChatBy portal pages: menu, page width, help buttons and help chat."""

from __future__ import annotations

from typing import Any

import pytest
from playwright.sync_api import Page
from pytest_bdd import given, parsers, then, when

from ai_qa.config import config
from ai_qa.pages.chatby_inline_help_page import ChatbyInlineHelp
from ai_qa.pages.chatby_portal_page import ChatbyPortalPage
from ai_qa.pages.chatby_support_chat_page import ChatbySupportChat


@pytest.fixture()
def inline_help(page: Page) -> ChatbyInlineHelp:
    return ChatbyInlineHelp(page)


@pytest.fixture()
def support_chat(page: Page) -> ChatbySupportChat:
    return ChatbySupportChat(page)


# Menu and page width


@when(parsers.parse('I choose "{name}" in the menu'))
def choose_menu_item(portal: ChatbyPortalPage, name: str) -> None:
    portal.open_menu_item(name)


@when("I click the menu button in the top bar")
def click_menu_button(portal: ChatbyPortalPage) -> None:
    portal.toggle_menu()


@then("the side menu is collapsed")
def menu_collapsed(portal: ChatbyPortalPage) -> None:
    assert portal.is_menu_collapsed()


@then("the side menu is open")
def menu_open(portal: ChatbyPortalPage) -> None:
    assert not portal.is_menu_collapsed()


@then(parsers.parse('the menu button has the icon "{icon}"'))
def menu_button_icon(portal: ChatbyPortalPage, icon: str) -> None:
    assert icon in portal.menu_toggle_icon().split()


@then("the logo and the user settings show no tap colour and no text selection")
def no_tap_highlight(portal: ChatbyPortalPage) -> None:
    assert portal.tap_highlights() == {("rgba(0, 0, 0, 0)", "none")}


@then("the header shows the first 27 characters of an email of 30 characters or more")
def header_email_length(portal: ChatbyPortalPage) -> None:
    email = config.chatby.email
    expected = email if len(email) < 30 else f"{email[:27]}..."
    # Compared first, so a failed check does not print the email in the report.
    is_expected = portal.signed_in_email() == expected
    assert is_expected, "The header does not follow the email length rule"


@given(parsers.parse("I use a screen of {width:d} pixels wide"))
@when(parsers.parse("I use a screen of {width:d} pixels wide"))
def use_screen_width(portal: ChatbyPortalPage, width: int) -> None:
    portal.use_screen_width(width)


@then(parsers.parse("the page content is at most {width:d} pixels wide and centred"))
def content_centred(portal: ChatbyPortalPage, width: int) -> None:
    content, left, right = portal.content_width_and_gaps()
    assert content <= width
    assert abs(left - right) <= 2


@then("the top bar and the footer use the full width")
def bars_full_width(portal: ChatbyPortalPage) -> None:
    assert portal.are_bars_full_width()


@when(parsers.parse('I open the Portal page "{path}" without a secure connection'))
def open_without_https(portal: ChatbyPortalPage, world: dict[str, Any], path: str) -> None:
    world["final_url"] = portal.open_without_https(path)


@then("I end on a secure connection")
def secure_connection(world: dict[str, Any]) -> None:
    assert world["final_url"].startswith("https://")


# Help buttons


@then(parsers.parse('there are help buttons for "{names}"'))
def help_buttons(inline_help: ChatbyInlineHelp, names: str) -> None:
    assert [name for name in names.split(", ") if not inline_help.is_offered(name)] == []


@when(parsers.parse('I open the help for "{name}"'))
def open_help(inline_help: ChatbyInlineHelp, name: str) -> None:
    inline_help.open(name)


@when(parsers.parse('I open the help for "{name}" with the {key} key'))
def open_help_with_key(inline_help: ChatbyInlineHelp, name: str, key: str) -> None:
    inline_help.open_with_key(name, key)


@then(parsers.parse('only the help text "{text}" is shown'))
def only_help_text(inline_help: ChatbyInlineHelp, text: str) -> None:
    assert inline_help.texts() == [text]


@then("one readable help text is shown")
def readable_help(inline_help: ChatbyInlineHelp) -> None:
    texts = inline_help.texts()
    assert len(texts) == 1
    # A text key such as Help_Title has no spaces and no full stop.
    assert " " in texts[0] and texts[0].endswith(".")


@when(parsers.parse('I close the help with "{how}"'))
def close_help(inline_help: ChatbyInlineHelp, how: str) -> None:
    inline_help.close(how)


@then("no help text is shown")
def no_help_text(inline_help: ChatbyInlineHelp) -> None:
    assert inline_help.texts() == []


@then("the help text stays inside the screen")
def help_inside_screen(inline_help: ChatbyInlineHelp) -> None:
    assert inline_help.is_inside_screen()


# Help chat. No step creates a support ticket, because a ticket sends a real email.


@then("the help chat is offered")
def help_chat_offered(support_chat: ChatbySupportChat) -> None:
    assert support_chat.is_offered()


@then("the help chat is not offered")
def help_chat_missing(support_chat: ChatbySupportChat) -> None:
    assert not support_chat.is_offered()


@given("I open the help chat")
@when("I open the help chat")
def open_help_chat(support_chat: ChatbySupportChat) -> None:
    support_chat.open()


@then("the help chat starts with its opening text")
def help_chat_opening(support_chat: ChatbySupportChat, portal_data: dict[str, Any]) -> None:
    assert support_chat.messages() == [portal_data["support_chat_opening"]]


@when("I send only spaces to the help chat")
def send_spaces_to_help(support_chat: ChatbySupportChat) -> None:
    support_chat.send("   ")


@when(parsers.parse("I send {length:d} characters to the help chat"))
def send_long_to_help(support_chat: ChatbySupportChat, length: int) -> None:
    support_chat.send("x" * length)


@then(parsers.parse('the help chat refuses it with "{message}"'))
def help_chat_refuses(support_chat: ChatbySupportChat, portal_data: dict[str, Any], message: str) -> None:
    assert support_chat.error() == message
    assert support_chat.draft() != ""
    assert support_chat.messages() == [portal_data["support_chat_opening"]]


@when(parsers.parse('I ask the help chat "{question}"'))
def ask_help_chat(support_chat: ChatbySupportChat, world: dict[str, Any], question: str) -> None:
    world["support_request"] = support_chat.send_and_capture(question)


@then("the help chat answers")
def help_chat_answers(support_chat: ChatbySupportChat) -> None:
    assert support_chat.does_answer_appear(), support_chat.error()


@then(parsers.parse('the help chat still shows my question "{question}"'))
def help_chat_history(support_chat: ChatbySupportChat, question: str) -> None:
    assert question in support_chat.messages()


@then("my question goes only to the Portal")
def question_goes_to_portal(world: dict[str, Any], base_url: str) -> None:
    assert world["support_request"].url == f"{base_url}/SupportChat/Message"


@then(parsers.parse('the page details in my question mention "{text}"'))
def page_details_mention(world: dict[str, Any], text: str) -> None:
    assert text in world["support_request"].page_context


@then("the page details in my question hold no secrets")
def page_details_safe(world: dict[str, Any]) -> None:
    context = world["support_request"].page_context.lower()
    secrets = {"password": config.chatby.password, "email": config.chatby.email, "token": "__requestverificationtoken"}
    # Only the kind of secret is reported, never its value.
    assert [kind for kind, value in secrets.items() if value.lower() in context] == []
