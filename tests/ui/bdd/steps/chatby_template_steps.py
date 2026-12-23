
"""Steps for ChatBy chat templates, the prompt editor and chat links.

An existing QA template is used, because the Free plan allows only three templates.
Its details are put back after each scenario, and links and prompts made by a scenario are deleted.
"""

from __future__ import annotations

import re
from typing import Any, Callable, Generator

import pytest
from playwright.sync_api import Browser, BrowserContext, Page
from pytest_bdd import given, parsers, then, when

from ai_qa.pages.chatby_links_page import ChatbyLinksPage
from ai_qa.pages.chatby_notification_templates_page import ChatbyNotificationTemplatesPage
from ai_qa.pages.chatby_portal_page import ChatbyPortalPage
from ai_qa.pages.chatby_public_chat_page import ChatbyPublicChatPage
from ai_qa.pages.chatby_template_editor_page import ChatbyTemplateEditorPage
from ai_qa.pages.chatby_templates_page import ChatbyTemplatesPage


@pytest.fixture()
def templates_page(page: Page, base_url: str, signed_in_portal: ChatbyPortalPage) -> ChatbyTemplatesPage:
    return ChatbyTemplatesPage(page, base_url)


@pytest.fixture()
def edit_path(templates_page: ChatbyTemplatesPage, portal_data: dict[str, Any]) -> str:
    templates_page.open()
    path = templates_page.edit_path(portal_data["existing_template_title"])
    if path is None:
        pytest.skip(f"The account has no template named {portal_data['existing_template_title']}")
    return path


@pytest.fixture()
def editor(
    page: Page, base_url: str, edit_path: str, portal_data: dict[str, Any]
) -> Generator[ChatbyTemplateEditorPage, None, None]:
    editor = ChatbyTemplateEditorPage(page, base_url, edit_path)
    editor.open()
    original = editor.snapshot()
    yield editor
    editor.restore(original)
    editor.open()
    for name in editor.saved_prompts():
        if name.startswith(portal_data["test_item_prefix"]):
            editor.delete_saved_prompt(name)
            editor.confirm_dialog()
            editor.wait_until_prompt_is_deleted(name)


@pytest.fixture()
def links_page(
    page: Page, base_url: str, edit_path: str, portal_data: dict[str, Any]
) -> Generator[ChatbyLinksPage, None, None]:
    links = ChatbyLinksPage(page, base_url, edit_path)
    links.open()
    yield links
    links.open()
    # ChatBy refuses to delete a link after a failed send, so one such link is kept and reused.
    for name in _created_links(links, portal_data):
        links.delete(name)
    links.open()
    if left := _created_links(links, portal_data):
        raise RuntimeError(f"These test links could not be deleted: {left}")


def _created_links(links: ChatbyLinksPage, portal_data: dict[str, Any]) -> list[str]:
    return [name for name in links.created_names() if name != portal_data["kept_link_name"]]


@pytest.fixture()
def new_visitor(browser: Browser) -> Generator[Callable[[], ChatbyPublicChatPage], None, None]:
    """Return an action that opens a new private browser window, as a client who is not signed in."""
    contexts: list[BrowserContext] = []

    def _new_visitor() -> ChatbyPublicChatPage:
        contexts.append(browser.new_context(locale="en-US"))
        return ChatbyPublicChatPage(contexts[-1].new_page())

    yield _new_visitor
    for context in contexts:
        context.close()


# Template list


@pytest.fixture()
def added_templates(templates_page: ChatbyTemplatesPage) -> Generator[set[str], None, None]:
    """Collect the titles that a scenario adds. Only new templates with these titles are deleted afterwards."""
    templates_page.close_tour_tips_when_shown()
    templates_page.open()
    earlier_paths = set(templates_page.edit_paths())
    titles: set[str] = set()
    yield titles
    templates_page.open()
    for path, title in zip(templates_page.edit_paths(), templates_page.titles()):
        if path not in earlier_paths and title in titles:
            templates_page.delete(path)
            templates_page.open()


@given("all chat templates of my plan are in use")
def limit_reached(
    page: Page,
    base_url: str,
    templates_page: ChatbyTemplatesPage,
    added_templates: set[str],
    portal_data: dict[str, Any],
) -> None:
    details = portal_data["new_template"]
    while not templates_page.is_limit_reached():
        used = len(templates_page.titles())
        added_templates.add(details["Title"])
        new_template = ChatbyTemplateEditorPage(page, base_url, "/Chats/Create")
        new_template.open()
        new_template.fill_details(details)
        new_template.save()
        templates_page.open()
        assert len(templates_page.titles()) == used + 1


@when("I open the chat template list")
def open_template_list(templates_page: ChatbyTemplatesPage) -> None:
    templates_page.open()


@given("I note my chat templates")
def note_templates(templates_page: ChatbyTemplatesPage, world: dict[str, Any]) -> None:
    templates_page.open()
    world["templates"] = templates_page.titles()


@then("my chat templates are unchanged")
def templates_unchanged(templates_page: ChatbyTemplatesPage, world: dict[str, Any]) -> None:
    templates_page.open()
    assert templates_page.titles() == world["templates"]


@then("I cannot start a new chat template")
def new_template_disabled(templates_page: ChatbyTemplatesPage) -> None:
    assert templates_page.is_new_template_button_disabled()


@then(parsers.parse('the page says "{text}"'))
def page_says(templates_page: ChatbyTemplatesPage, text: str) -> None:
    assert text in templates_page.text()


@then(parsers.parse('the page does not mention "{text}"'))
def page_does_not_mention(templates_page: ChatbyTemplatesPage, text: str) -> None:
    assert text not in templates_page.text()


@then("every chat template has one menu button")
def one_menu_button(templates_page: ChatbyTemplatesPage) -> None:
    buttons = templates_page.row_menu_buttons()
    assert buttons and set(buttons) == {1}


@when("I open the menu of the existing chat template")
def open_template_menu(templates_page: ChatbyTemplatesPage, portal_data: dict[str, Any], world: dict[str, Any]) -> None:
    world["table_size"] = templates_page.table_size()
    templates_page.open_row_menu(portal_data["existing_template_title"])


@when(parsers.parse('I choose "{action}" in the menu of the existing chat template'))
def choose_template_action(templates_page: ChatbyTemplatesPage, portal_data: dict[str, Any], action: str) -> None:
    templates_page.choose_row_action(portal_data["existing_template_title"], action)


@then(parsers.parse('the open menu offers "{actions}"'))
def row_menu_offers(portal: ChatbyPortalPage, actions: str) -> None:
    assert [f"{name} ({icon})" for name, icon in portal.row_menu()] == actions.split(", ")


@then("the open menu is drawn above the table")
def row_menu_above_table(portal: ChatbyPortalPage) -> None:
    assert not portal.is_row_menu_inside_table()


@then("the table did not change its size")
def table_same_size(templates_page: ChatbyTemplatesPage, world: dict[str, Any]) -> None:
    assert templates_page.table_size() == world["table_size"]


# Notification templates


@pytest.fixture()
def notification_templates(
    page: Page, base_url: str, edit_path: str, portal_data: dict[str, Any]
) -> Generator[ChatbyNotificationTemplatesPage, None, None]:
    notifications = ChatbyNotificationTemplatesPage(page, base_url, edit_path)
    yield notifications
    notifications.open()
    if notifications.count(portal_data["notification_template_name"]):
        notifications.delete(portal_data["notification_template_name"])


@given("I open the Notifications tab of an existing chat template")
@when("I open the Notifications tab again")
def open_notifications(notification_templates: ChatbyNotificationTemplatesPage) -> None:
    notification_templates.open()


@when(parsers.parse('I add the email template "{name}" with the subject "{subject}"'))
def add_email_template(notification_templates: ChatbyNotificationTemplatesPage, name: str, subject: str) -> None:
    notification_templates.add_email(name, subject)


@when(parsers.parse('I change the subject of the email template "{name}" to "{subject}"'))
def change_subject(notification_templates: ChatbyNotificationTemplatesPage, name: str, subject: str) -> None:
    notification_templates.change_subject(name, subject)


@then("I am back on the Notifications tab")
def back_on_notifications(notification_templates: ChatbyNotificationTemplatesPage) -> None:
    assert notification_templates.is_open()


@then(parsers.parse('the subject of the email template "{name}" is "{subject}"'))
def subject_is(notification_templates: ChatbyNotificationTemplatesPage, name: str, subject: str) -> None:
    assert notification_templates.subject(name) == subject


@then(parsers.parse('the email template "{name}" is listed {count:d} times'))
def email_template_listed(notification_templates: ChatbyNotificationTemplatesPage, name: str, count: int) -> None:
    assert notification_templates.count(name) == count


@when(parsers.parse('I delete the email template "{name}"'))
def delete_email_template(notification_templates: ChatbyNotificationTemplatesPage, name: str) -> None:
    notification_templates.delete(name)


@then(parsers.parse('the notification template "{name}" cannot be deleted'))
def template_not_deletable(notification_templates: ChatbyNotificationTemplatesPage, name: str) -> None:
    assert not notification_templates.can_delete(name)


# Template settings


@given("I open an existing chat template")
@when("I open the chat template again")
def open_template(editor: ChatbyTemplateEditorPage) -> None:
    editor.open()


@when(parsers.parse('I open the chat template with "{query}"'))
def open_template_with(editor: ChatbyTemplateEditorPage, world: dict[str, Any], query: str) -> None:
    world["status"] = editor.open(query)


@then("the template editor opens normally")
def editor_opens(editor: ChatbyTemplateEditorPage, world: dict[str, Any]) -> None:
    assert world["status"] == 200
    assert editor.is_template_tab_open()


@when(parsers.re(r'I enter "(?P<value>.*)" as the template "(?P<field>[^"]+)"'))
@given(parsers.re(r'I enter "(?P<value>.*)" as the template "(?P<field>[^"]+)"'))
def enter_template_field(editor: ChatbyTemplateEditorPage, field: str, value: str) -> None:
    editor.fill(field, value)


@when(parsers.parse("I enter a template title of {length:d} characters"))
def enter_long_title(editor: ChatbyTemplateEditorPage, length: int) -> None:
    editor.fill_title_beyond_limit("Q" * length)


@when(parsers.parse('I choose "{name}" as the chat initiator'))
def choose_initiator(editor: ChatbyTemplateEditorPage, name: str) -> None:
    editor.choose_initiator(name)


@when("I save the chat template")
def save_template(editor: ChatbyTemplateEditorPage) -> None:
    editor.save()


@when("I cancel the chat template changes")
def cancel_template(editor: ChatbyTemplateEditorPage) -> None:
    editor.cancel()


@when("I ask to delete the chat template")
def ask_to_delete(editor: ChatbyTemplateEditorPage) -> None:
    editor.delete()


@then(parsers.re(r'the template "(?P<field>[^"]+)" is "(?P<value>.*)"'))
def template_field_is(editor: ChatbyTemplateEditorPage, field: str, value: str) -> None:
    assert editor.value(field) == value


@then(parsers.parse("the template title has {length:d} characters"))
def title_length(editor: ChatbyTemplateEditorPage, length: int) -> None:
    assert len(editor.value("Title")) == length


@then(parsers.parse('the chat initiator is "{name}"'))
def initiator_is(editor: ChatbyTemplateEditorPage, name: str) -> None:
    assert editor.initiator() == name


@then(parsers.parse('the template editor shows the error "{message}"'))
def template_error(editor: ChatbyTemplateEditorPage, message: str) -> None:
    assert message in editor.errors()


@then(parsers.parse('the template editor has no "{name}" tab'))
def no_tab(editor: ChatbyTemplateEditorPage, name: str) -> None:
    assert name not in editor.tabs()


@then(parsers.parse('the template editor has the tabs "{names}"'))
def has_tabs(editor: ChatbyTemplateEditorPage, names: str) -> None:
    assert set(names.split(", ")) <= set(editor.tabs())


# Prompt editor


@given("I note the System Prompt")
def note_prompt(editor: ChatbyTemplateEditorPage, world: dict[str, Any]) -> None:
    world["prompt"] = editor.prompt()


@then("the System Prompt is unchanged")
def prompt_unchanged(editor: ChatbyTemplateEditorPage, world: dict[str, Any]) -> None:
    assert editor.prompt() == world["prompt"]


@given(parsers.re(r'I enter the System Prompt "(?P<text>.*)"'))
@when(parsers.re(r'I enter the System Prompt "(?P<text>.*)"'))
def enter_prompt(editor: ChatbyTemplateEditorPage, text: str) -> None:
    editor.write_prompt(text)


@when("I enter a System Prompt with unsafe code")
def enter_unsafe_prompt(editor: ChatbyTemplateEditorPage, portal_data: dict[str, Any]) -> None:
    editor.write_prompt(portal_data["unsafe_markdown"])


@when(parsers.parse('I add "{text}" to the System Prompt'))
def add_to_prompt(editor: ChatbyTemplateEditorPage, world: dict[str, Any], text: str) -> None:
    world["prompt"] = f"{editor.prompt()}{text}"
    editor.write_prompt(world["prompt"])


@when("I click View/Edit")
def click_view_edit(editor: ChatbyTemplateEditorPage) -> None:
    editor.switch_view_edit()


@then(parsers.re(r'the System Prompt is "(?P<text>.*)"'))
def prompt_is(editor: ChatbyTemplateEditorPage, text: str) -> None:
    assert editor.prompt_once_it_is(text) == text


@then("the System Prompt is in view mode")
def prompt_in_view_mode(editor: ChatbyTemplateEditorPage) -> None:
    assert not editor.is_prompt_editable()


@then("the System Prompt is in edit mode")
def prompt_in_edit_mode(editor: ChatbyTemplateEditorPage) -> None:
    assert editor.is_prompt_editable()


@then(parsers.parse("the System Prompt editor is {height:d} pixels high"))
def editor_height(editor: ChatbyTemplateEditorPage, height: int) -> None:
    assert editor.editor_height() == height


@then(parsers.parse('the editor toolbar has no "{name}" button'))
def no_toolbar_button(editor: ChatbyTemplateEditorPage, name: str) -> None:
    assert name not in editor.toolbar()


@then(parsers.parse('the editor toolbar has a "{name}" button'))
def has_toolbar_button(editor: ChatbyTemplateEditorPage, name: str) -> None:
    assert name in editor.toolbar()


@when(parsers.parse('I use the toolbar button "{name}"'))
def use_toolbar(editor: ChatbyTemplateEditorPage, name: str) -> None:
    editor.use_toolbar(name)


@when("I select the whole System Prompt")
def select_prompt(editor: ChatbyTemplateEditorPage) -> None:
    editor.select_whole_prompt()


@when(parsers.parse('I press "{keys}" in the System Prompt'))
def press_in_prompt(editor: ChatbyTemplateEditorPage, keys: str) -> None:
    editor.press_in_prompt(keys)


@when("I enter a System Prompt with code blocks")
def enter_code_prompt(editor: ChatbyTemplateEditorPage, portal_data: dict[str, Any]) -> None:
    editor.write_prompt(portal_data["code_markdown"])


@then("the preview keeps the line break")
def preview_line_break(editor: ChatbyTemplateEditorPage) -> None:
    assert editor.preview_line_breaks() == 1


@then(parsers.parse('the preview colours the "{language}" code'))
def preview_coloured(editor: ChatbyTemplateEditorPage, language: str) -> None:
    assert editor.coloured_code_parts(language) > 0


@then(parsers.parse('the preview shows the "{language}" code as plain text "{text}"'))
def preview_plain_code(editor: ChatbyTemplateEditorPage, language: str, text: str) -> None:
    assert editor.preview_code(language) == text
    assert editor.coloured_code_parts(language) == 0


@then(parsers.parse("the preview has {pixels:d} pixels of space inside"))
def preview_padding(editor: ChatbyTemplateEditorPage, pixels: int) -> None:
    assert editor.preview_padding() == f"{pixels}px"


@then("the scripts of the preview come from the Portal itself")
def preview_scripts(editor: ChatbyTemplateEditorPage) -> None:
    scripts = editor.preview_scripts()
    assert scripts
    # An address without a server name belongs to the Portal.
    assert [address for address in scripts if not address.startswith("/") or address.startswith("//")] == []


@then(parsers.parse('no system template mentions "{text}"'))
def templates_do_not_mention(editor: ChatbyTemplateEditorPage, text: str) -> None:
    assert [label for label, body in editor.system_template_bodies().items() if text in body] == []


@then("every system template has these parts in order")
def template_parts_in_order(editor: ChatbyTemplateEditorPage, datatable: list[list[str]]) -> None:
    parts = [row[0] for row in datatable[1:]]
    bodies = editor.system_template_bodies()
    assert bodies
    positions = {label: [body.find(part) for part in parts] for label, body in bodies.items()}
    assert {label: found for label, found in positions.items() if -1 in found or found != sorted(found)} == {}


@then(parsers.parse('the system template "{label}" says that a calendar is "{value}"'))
def template_calendar_marker(editor: ChatbyTemplateEditorPage, label: str, value: str) -> None:
    settings = editor.system_template_bodies()[label].split("### Dialog Settings ###")[1]
    assert re.search(r'"calendar_required"\s*:\s*(\w+)', settings).group(1) == value


@then(parsers.parse('the preview shows the heading "{heading}"'))
def preview_heading(editor: ChatbyTemplateEditorPage, heading: str) -> None:
    assert editor.preview_heading() == heading


@then("the preview holds no active code")
def preview_safe(editor: ChatbyTemplateEditorPage) -> None:
    assert editor.active_content_in_preview() == []


@then(parsers.parse('the System Templates list starts with "{placeholder}" and then "{first}"'))
def system_templates_start(editor: ChatbyTemplateEditorPage, placeholder: str, first: str) -> None:
    assert editor.system_templates()[:2] == [placeholder, first]


@given(parsers.parse('I choose the system template "{label}"'))
@when(parsers.parse('I choose the system template "{label}"'))
def choose_system_template(editor: ChatbyTemplateEditorPage, label: str) -> None:
    editor.choose_system_template(label)


@then(parsers.re(r'the System Prompt was replaced and no longer holds "(?P<text>.*)"'))
def prompt_replaced(editor: ChatbyTemplateEditorPage, text: str) -> None:
    assert editor.prompt().strip()
    assert text not in editor.prompt()


@given(parsers.parse('I save the current prompt as "{name}"'))
@when(parsers.parse('I save the current prompt as "{name}"'))
def save_prompt_as(editor: ChatbyTemplateEditorPage, name: str) -> None:
    editor.start_saving_prompt()
    editor.submit_prompt_name(name)
    editor.wait_for_name_form_to_close()


@when(parsers.re(r'I try to save the current prompt as "(?P<name>.*)"'))
def try_prompt_name(editor: ChatbyTemplateEditorPage, name: str) -> None:
    editor.start_saving_prompt()
    editor.submit_prompt_name(name)


@when(parsers.parse("I try to save the current prompt with a name of {length:d} characters"))
def try_long_prompt_name(editor: ChatbyTemplateEditorPage, length: int) -> None:
    editor.start_saving_prompt()
    editor.submit_prompt_name("N" * length)


@then(parsers.parse('the prompt name error is "{message}"'))
def prompt_name_error(editor: ChatbyTemplateEditorPage, message: str) -> None:
    assert editor.prompt_name_error() == message


@when(parsers.parse('I load the saved prompt "{name}"'))
def load_prompt(editor: ChatbyTemplateEditorPage, name: str) -> None:
    editor.load_saved_prompt(name)


@when("I save the current prompt over the selected one")
def save_over_prompt(editor: ChatbyTemplateEditorPage) -> None:
    editor.save_over_selected_prompt()


@then(parsers.parse('the saved prompt "{name}" is removed from the list'))
def prompt_removed(editor: ChatbyTemplateEditorPage, name: str) -> None:
    editor.wait_until_prompt_is_deleted(name)


@when(parsers.parse('I ask to delete the saved prompt "{name}"'))
def ask_to_delete_prompt(editor: ChatbyTemplateEditorPage, name: str) -> None:
    editor.delete_saved_prompt(name)


@then(parsers.parse('the saved prompt "{name}" is listed {count:d} times'))
def prompt_listed(editor: ChatbyTemplateEditorPage, name: str, count: int) -> None:
    assert editor.saved_prompts().count(name) == count


@then("Load is not available until I pick a saved prompt")
def load_disabled(editor: ChatbyTemplateEditorPage) -> None:
    assert not editor.is_load_enabled()


# Chat links


@given("I open the Links tab of an existing chat template")
@when("I open the Links tab again")
def open_links(links_page: ChatbyLinksPage) -> None:
    links_page.open()


@given(parsers.parse('I create a chat link "{name}"'))
@when(parsers.parse('I create a chat link "{name}"'))
def create_link(links_page: ChatbyLinksPage, name: str) -> None:
    links_page.create(name)


@given("the kept test link exists")
def kept_link(links_page: ChatbyLinksPage, portal_data: dict[str, Any]) -> None:
    if portal_data["kept_link_name"] not in links_page.names():
        links_page.create(portal_data["kept_link_name"])


@given(parsers.parse('I create a "{mode}" chat link "{name}"'))
def create_link_with_mode(links_page: ChatbyLinksPage, mode: str, name: str) -> None:
    links_page.create(name, mode=mode)


@given(parsers.parse('I create a chat link "{name}" with an open limit of {limit}'))
@when(parsers.parse('I create a chat link "{name}" with an open limit of {limit}'))
def create_link_with_limit(links_page: ChatbyLinksPage, name: str, limit: str) -> None:
    links_page.create(name, limit=limit)


@given(parsers.parse('I create a chat link "{name}" with the password "{password}"'))
def create_link_with_password(links_page: ChatbyLinksPage, name: str, password: str) -> None:
    links_page.create(name, password=password)


@then("the open limit is refused")
def limit_refused(links_page: ChatbyLinksPage) -> None:
    assert not links_page.is_open_limit_accepted()


@then(parsers.parse('there is no chat link "{name}"'))
def no_link(links_page: ChatbyLinksPage, name: str) -> None:
    links_page.open()
    assert name not in links_page.names()


@then(parsers.parse('the chat link "{name}" has mode "{mode}", opens "{opens}" and status "{status}"'))
def link_state(links_page: ChatbyLinksPage, name: str, mode: str, opens: str, status: str) -> None:
    links_page.open()
    link = links_page.link(name)
    assert (link.mode, link.opens, link.status) == (mode, opens, status)


@then(parsers.parse('the password of the chat link "{name}" is "{state}"'))
def link_password_state(links_page: ChatbyLinksPage, name: str, state: str) -> None:
    assert links_page.link(name).password == state


@then(parsers.parse('the Links tab does not show "{text}"'))
def links_tab_hides(links_page: ChatbyLinksPage, text: str) -> None:
    assert text not in links_page.text()


@then(parsers.parse("the {count:d} new chat links have different random codes of {length:d} letters and digits"))
def random_codes(links_page: ChatbyLinksPage, portal_data: dict[str, Any], count: int, length: int) -> None:
    names = [name for name in links_page.created_names() if name.startswith(portal_data["test_item_prefix"])]
    codes = {links_page.link(name).url.rsplit("/", 1)[1] for name in names}
    assert len(codes) == len(names) == count
    assert all(len(code) == length and code.isascii() and code.isalnum() for code in codes)


@then(parsers.parse('custom link names are off with the note "{note}"'))
def custom_links_off(links_page: ChatbyLinksPage, note: str) -> None:
    assert not links_page.is_custom_identifier_available()
    assert note in links_page.text()


@then(parsers.parse('new links are "{mode}" by default'))
def default_mode(links_page: ChatbyLinksPage, mode: str) -> None:
    assert links_page.default_usage_mode() == mode


@when(parsers.parse('I choose "{action}" for the chat link "{name}"'))
def choose_link_action(links_page: ChatbyLinksPage, action: str, name: str) -> None:
    links_page.choose_action(name, action)


@then(parsers.parse('"{action}" is not offered for the chat link "{name}"'))
def link_action_missing(links_page: ChatbyLinksPage, action: str, name: str) -> None:
    assert action not in links_page.actions(name)


@when(parsers.parse('I change the password of the chat link "{name}" to "{password}"'))
def change_link_password(links_page: ChatbyLinksPage, name: str, password: str) -> None:
    links_page.set_password(name, password)


@when(parsers.parse('I remove the password of the chat link "{name}"'))
def remove_link_password(links_page: ChatbyLinksPage, name: str) -> None:
    links_page.remove_password(name)


@given(parsers.parse('a new visitor opens the chat link "{name}"'))
@when(parsers.parse('a new visitor opens the chat link "{name}"'))
def visitor_opens(
    links_page: ChatbyLinksPage,
    new_visitor: Callable[[], ChatbyPublicChatPage],
    world: dict[str, Any],
    name: str,
) -> None:
    # The address is remembered, so a deleted link can still be visited.
    urls = world.setdefault("urls", {})
    if name in links_page.names():
        urls[name] = links_page.link(name).url
    world["visitor"] = new_visitor()
    world["visitor"].open(urls[name])


@when("a new visitor opens a chat link that does not exist")
def visitor_opens_unknown(
    links_page: ChatbyLinksPage, new_visitor: Callable[[], ChatbyPublicChatPage], world: dict[str, Any]
) -> None:
    server = links_page.link(links_page.names()[0]).url.rsplit("/", 1)[0]
    world["visitor"] = new_visitor()
    world["visitor"].open(f"{server}/zzzzzzzzzz")


@given("the visitor enters the chat")
@when("the visitor enters the chat")
def visitor_enters(world: dict[str, Any]) -> None:
    world["visitor"].enter_chat()


@when(parsers.parse('the visitor enters the password "{password}"'))
def visitor_password(world: dict[str, Any], password: str) -> None:
    world["visitor"].submit_password(password)


@then("the visitor can enter the chat")
def visitor_can_enter(world: dict[str, Any]) -> None:
    assert world["visitor"].is_entry_offered()


@then("the visitor must give a password")
def visitor_needs_password(world: dict[str, Any]) -> None:
    assert world["visitor"].is_password_required()


@then(parsers.parse('the visitor only sees "{text}"'))
def visitor_only_sees(world: dict[str, Any], text: str) -> None:
    assert world["visitor"].text() == text


@then(parsers.parse('the visitor sees "{text}"'))
def visitor_sees(world: dict[str, Any], text: str) -> None:
    assert text in world["visitor"].text()


@then(parsers.parse('the QR code window shows the address of the chat link "{name}"'))
def qr_address(links_page: ChatbyLinksPage, name: str) -> None:
    assert links_page.qr_link() == links_page.link(name).url
    assert links_page.is_qr_image_loaded()


@then("the QR code downloads as a PNG picture")
def qr_download(links_page: ChatbyLinksPage) -> None:
    file_name, content = links_page.download_qr_code()
    assert file_name.endswith(".png")
    assert content.startswith(b"\x89PNG\r\n\x1a\n")


@when("I close the QR code window")
def close_qr(links_page: ChatbyLinksPage) -> None:
    links_page.close_qr_code()


@when("the QR code picture cannot be loaded")
def break_qr(links_page: ChatbyLinksPage) -> None:
    links_page.break_qr_image()


@then("the QR code window shows an error")
def qr_error(links_page: ChatbyLinksPage) -> None:
    assert links_page.is_qr_error_shown()


@then("the QR code window shows no error")
def no_qr_error(links_page: ChatbyLinksPage) -> None:
    assert not links_page.is_qr_error_shown()


@when("I click the password switch for a new link")
def click_password_switch(links_page: ChatbyLinksPage) -> None:
    links_page.switch_password_protection()


@then("the password switch is on and the password box is shown")
def password_switch_on(links_page: ChatbyLinksPage) -> None:
    assert links_page.is_password_protection_on()
    assert links_page.is_password_box_shown()


@then("the password switch is off")
def password_switch_off(links_page: ChatbyLinksPage) -> None:
    assert not links_page.is_password_protection_on()


@when(parsers.parse('I type the new name "{new_name}" for the chat link "{name}" but cancel'))
def cancel_rename(links_page: ChatbyLinksPage, name: str, new_name: str) -> None:
    links_page.rename(name, new_name, save=False)


@when(parsers.parse('I rename the chat link "{name}" to "{new_name}"'))
def rename_link(links_page: ChatbyLinksPage, name: str, new_name: str) -> None:
    links_page.rename(name, new_name, save=True)


@then(parsers.parse('the open limit of the chat link "{name}" cannot be changed in the mode "{mode}"'))
def open_limit_locked(links_page: ChatbyLinksPage, name: str, mode: str) -> None:
    assert not links_page.is_open_limit_editable_for(name, mode)


@when(parsers.parse('I open the menu of the chat link "{name}"'))
def open_link_menu(links_page: ChatbyLinksPage, name: str) -> None:
    links_page.open_row_menu(name)


@given(parsers.parse('I note the address of the chat link "{name}"'))
def note_link_address(links_page: ChatbyLinksPage, world: dict[str, Any], name: str) -> None:
    world["link_address"] = links_page.link(name).url


@then(parsers.parse('the address of the chat link "{name}" is unchanged'))
def link_address_same(links_page: ChatbyLinksPage, world: dict[str, Any], name: str) -> None:
    links_page.open()
    assert links_page.link(name).url == world["link_address"]


@then(parsers.parse('the address of the chat link "{name}" is new'))
def link_address_new(links_page: ChatbyLinksPage, world: dict[str, Any], name: str) -> None:
    links_page.open()
    assert links_page.link(name).url != world["link_address"]
