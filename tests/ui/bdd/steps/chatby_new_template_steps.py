"""Steps that create a chat template, by hand or with Quick Setup, and delete it afterwards.

They need one free chat template, so do not run them in parallel with other tests that create one.
"""

from __future__ import annotations

import re
from typing import Any, Callable

import pytest
from playwright.sync_api import Page
from pytest_bdd import given, parsers, then, when

from ai_qa.pages.chatby_public_chat_page import ChatbyPublicChatPage
from ai_qa.pages.chatby_quick_setup_page import ChatbyQuickSetupPage
from ai_qa.pages.chatby_sessions_page import ChatbySessionDetailsPage
from ai_qa.pages.chatby_template_editor_page import ChatbyTemplateEditorPage
from ai_qa.pages.chatby_templates_page import ChatbyTemplatesPage


@pytest.fixture()
def edit_path(templates_page: ChatbyTemplatesPage, world: dict[str, Any]) -> str:
    """Let the shared editor and link steps use the new template instead of the existing one."""
    templates_page.open()
    path = templates_page.edit_path(world["new_title"])
    assert path, f"No chat template is named {world['new_title']}"
    return path


@pytest.fixture()
def new_template(page: Page, base_url: str, added_templates: set[str]) -> ChatbyTemplateEditorPage:
    return ChatbyTemplateEditorPage(page, base_url, "/Chats/Create")


# Create by hand


@given("my plan has a free chat template")
def free_template(templates_page: ChatbyTemplatesPage, added_templates: set[str]) -> None:
    if templates_page.is_limit_reached():
        pytest.skip("All chat templates of the plan are in use")


@when("I start a new chat template")
def start_new_template(templates_page: ChatbyTemplatesPage, new_template: ChatbyTemplateEditorPage) -> None:
    templates_page.open()
    templates_page.start_new_template()


@when("I start the new chat template again")
def restart_new_template(new_template: ChatbyTemplateEditorPage) -> None:
    new_template.open()


@then("the new System Prompt is empty")
def new_prompt_empty(new_template: ChatbyTemplateEditorPage) -> None:
    assert new_template.prompt() == ""


@then(parsers.parse('the new chat template has no "{name}" tab'))
def new_template_without_tab(new_template: ChatbyTemplateEditorPage, name: str) -> None:
    assert new_template.tabs() and name not in new_template.tabs()


@when(parsers.parse('I name the new chat template "{title}"'))
def name_new_template(
    new_template: ChatbyTemplateEditorPage, added_templates: set[str], world: dict[str, Any], title: str
) -> None:
    added_templates.add(title)
    world["new_title"] = title
    new_template.fill("Title", title)


@when("I fill in all details of the new chat template")
def fill_new_template(
    new_template: ChatbyTemplateEditorPage,
    added_templates: set[str],
    portal_data: dict[str, Any],
    world: dict[str, Any],
) -> None:
    world["new_title"] = portal_data["new_template"]["Title"]
    added_templates.add(world["new_title"])
    new_template.fill_details(portal_data["new_template"])


@when(parsers.parse('I choose "{name}" as the initiator of the new chat template'))
def choose_new_initiator(new_template: ChatbyTemplateEditorPage, name: str) -> None:
    new_template.choose_initiator(name)


@when("I save the new chat template")
def save_new_template(new_template: ChatbyTemplateEditorPage) -> None:
    new_template.save()


@then(parsers.parse('the new chat template shows the error "{message}"'))
def new_template_error(new_template: ChatbyTemplateEditorPage, message: str) -> None:
    assert message in new_template.errors()


@then("the saved chat template has all details that I entered")
def saved_details(editor: ChatbyTemplateEditorPage, portal_data: dict[str, Any]) -> None:
    assert editor.snapshot() == portal_data["new_template"]


@then(parsers.parse('the chat template "{title}" is listed with the initiator "{initiator}"'))
def listed_with_initiator(templates_page: ChatbyTemplatesPage, title: str, initiator: str) -> None:
    templates_page.open()
    assert templates_page.titles().count(title) == 1
    assert templates_page.initiator(title) == initiator


@then("I have one chat template more than before")
def one_template_more(templates_page: ChatbyTemplatesPage, world: dict[str, Any]) -> None:
    templates_page.open()
    assert len(templates_page.titles()) == len(world["templates"]) + 1


# System templates


@when(parsers.parse('I choose the system template "{label}" for the new chat template'))
def choose_new_system_template(new_template: ChatbyTemplateEditorPage, world: dict[str, Any], label: str) -> None:
    world["system_prompt"] = new_template.system_template_bodies()[label]
    new_template.choose_system_template(label)


@then("the new System Prompt holds the text of the system template")
def new_prompt_from_system_template(new_template: ChatbyTemplateEditorPage, world: dict[str, Any]) -> None:
    new_template.wait_until_prompt_is_filled()
    # A text box always turns Windows line endings into plain ones.
    assert new_template.prompt().strip() == world["system_prompt"].replace("\r\n", "\n").strip()


@when(parsers.parse('I add "{text}" to the new System Prompt'))
def add_to_new_prompt(new_template: ChatbyTemplateEditorPage, world: dict[str, Any], text: str) -> None:
    world["prompt"] = f"{new_template.prompt().rstrip()}\n{text}"
    new_template.write_prompt(world["prompt"])


# Collected fields


@then(parsers.parse('the Portal has collected the "{name}" "{value}"'))
def field_collected(session_details: ChatbySessionDetailsPage, name: str, value: str) -> None:
    assert session_details.wait_for_collected_field(name, value), session_details.collected_fields_text()


@then(parsers.parse('the collected fields do not show "{names}"'))
def fields_hide_internals(session_details: ChatbySessionDetailsPage, names: str) -> None:
    shown = re.sub(r"[\s_]", "", session_details.collected_fields_text()).lower()
    assert [name for name in names.split(", ") if name.lower() in shown] == []


# Quick Setup


@when("I confirm the setup")
def confirm_setup(quick_setup: ChatbyQuickSetupPage, added_templates: set[str], world: dict[str, Any]) -> None:
    # The assistant can choose the title itself, so read it from the summary before anything is created.
    title = re.search(r'Chat Template named "([^"]+)"', quick_setup.last_reply())
    assert title, quick_setup.last_reply()
    world["new_title"] = title.group(1)
    added_templates.add(world["new_title"])
    quick_setup.confirm_setup()


@then("the assistant gives one final message with one link to the chat")
def one_final_message(quick_setup: ChatbyQuickSetupPage, world: dict[str, Any]) -> None:
    messages, links = quick_setup.final_messages(), quick_setup.final_links()
    assert len(links) == 1
    assert messages == [f"Setup is ready. Open this link to test the chat: {links[0]}"]
    assert quick_setup.count_in_answers(links[0]) == 1
    world["final_link"] = links[0]


@when("a new visitor opens the link of the final message")
def visitor_opens_final_link(new_visitor: Callable[[], ChatbyPublicChatPage], world: dict[str, Any]) -> None:
    world["visitor"] = new_visitor()
    world["visitor"].open(world["final_link"])
