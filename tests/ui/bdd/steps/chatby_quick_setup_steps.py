"""Steps for the ChatBy Quick Setup assistant. Nothing is created, because no setup is confirmed."""

from __future__ import annotations

from typing import Any

import pytest
from playwright.sync_api import Page
from pytest_bdd import given, parsers, then, when

from ai_qa.pages.chatby_portal_page import ChatbyPortalPage
from ai_qa.pages.chatby_quick_setup_page import ChatbyQuickSetupPage


@pytest.fixture()
def quick_setup(page: Page, base_url: str, signed_in_portal: ChatbyPortalPage) -> ChatbyQuickSetupPage:
    return ChatbyQuickSetupPage(page, base_url)


@given("I open Quick Setup")
@when("I open Quick Setup")
def open_quick_setup(quick_setup: ChatbyQuickSetupPage) -> None:
    quick_setup.open()


@then("the assistant shows only its first message and the ready-made templates")
def fresh_dialog(quick_setup: ChatbyQuickSetupPage, portal_data: dict[str, Any]) -> None:
    assert quick_setup.first_reply() == portal_data["quick_setup_first_message"]
    assert quick_setup.user_messages() == []
    assert quick_setup.template_options()


@then('every ready-made template is named "Domain - Description"')
def template_labels(quick_setup: ChatbyQuickSetupPage) -> None:
    assert [label for label in quick_setup.template_options() if " - " not in label] == []


@given(parsers.parse('I choose the ready-made template "{label}"'))
@when(parsers.parse('I choose the ready-made template "{label}"'))
def choose_ready_made(quick_setup: ChatbyQuickSetupPage, label: str) -> None:
    quick_setup.choose_template(label)


@given(parsers.parse('I tell the assistant "{message}"'))
@when(parsers.parse('I tell the assistant "{message}"'))
def tell_assistant(quick_setup: ChatbyQuickSetupPage, message: str) -> None:
    quick_setup.send(message)


@when("I send the assistant only spaces")
def send_spaces(quick_setup: ChatbyQuickSetupPage) -> None:
    quick_setup.send("   ")


@then(parsers.parse('the assistant answers "{text}"'))
def assistant_answers(quick_setup: ChatbyQuickSetupPage, text: str) -> None:
    assert text in quick_setup.last_reply()


@then("my message was not sent")
def message_not_sent(quick_setup: ChatbyQuickSetupPage) -> None:
    assert quick_setup.user_messages() == []


@then(parsers.parse('my message "{message}" is shown unchanged'))
def message_shown(quick_setup: ChatbyQuickSetupPage, message: str) -> None:
    assert quick_setup.user_messages()[-1] == message


@then("I am asked to confirm the setup in the chat")
def confirm_offered(quick_setup: ChatbyQuickSetupPage) -> None:
    assert quick_setup.wait_for_confirm_button()


@then("I cannot attach a file")
def no_attachments(quick_setup: ChatbyQuickSetupPage) -> None:
    assert not quick_setup.allows_attachments()


@then("every ready-made template is a button with a green outline")
def outlined_options(quick_setup: ChatbyQuickSetupPage) -> None:
    assert quick_setup.are_options_outlined()


@when(parsers.parse("I tell the assistant {length:d} characters"))
def tell_long_text(quick_setup: ChatbyQuickSetupPage, length: int) -> None:
    quick_setup.send("T" * length)


@then(parsers.parse('the assistant does not mention "{text}"'))
def assistant_does_not_mention(quick_setup: ChatbyQuickSetupPage, text: str) -> None:
    assert text not in quick_setup.last_reply()
