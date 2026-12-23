"""Steps for the ChatBy portal: sign-in, menu, profile and registration."""

from __future__ import annotations

from typing import Any, Callable, Generator

import pytest
from playwright.sync_api import Page
from pytest_bdd import given, parsers, then, when

from ai_qa.config import ChatbyConfig, config
from ai_qa.pages.chatby_login_page import ChatbyLoginPage
from ai_qa.pages.chatby_portal_page import ChatbyPortalPage
from ai_qa.pages.chatby_profile_page import ChatbyProfilePage
from ai_qa.pages.chatby_register_page import ChatbyRegisterPage


@pytest.fixture()
def portal_data(load_test_data: Callable[[str], dict[str, Any]]) -> dict[str, Any]:
    return load_test_data("chatby_portal") | {"login": load_test_data("chatby_login")}


@pytest.fixture()
def base_url(portal_data: dict[str, Any]) -> str:
    return portal_data["login"]["url"].rstrip("/")


@pytest.fixture()
def login_page(page: Page, base_url: str) -> ChatbyLoginPage:
    return ChatbyLoginPage(page, base_url)


@pytest.fixture()
def portal(page: Page, base_url: str) -> ChatbyPortalPage:
    return ChatbyPortalPage(page, base_url)


@pytest.fixture()
def sign_in(login_page: ChatbyLoginPage) -> Callable[[], None]:
    """Return an action that signs in on the login page that is already open."""
    if not (config.chatby.email and config.chatby.password):
        pytest.fail("Set CHATBY_EMAIL and CHATBY_PASSWORD in .env (see .env.example).", pytrace=False)

    def _sign_in() -> None:
        login_page.login(config.chatby)
        login_page.wait_for_portal()

    return _sign_in


@pytest.fixture()
def signed_in_portal(
    login_page: ChatbyLoginPage, portal: ChatbyPortalPage, sign_in: Callable[[], None]
) -> ChatbyPortalPage:
    login_page.open()
    sign_in()
    portal.wait_until_ready()
    return portal


@pytest.fixture()
def profile_page(
    page: Page, base_url: str, signed_in_portal: ChatbyPortalPage
) -> Generator[ChatbyProfilePage, None, None]:
    """Open the profile, and put the original details back after the scenario."""
    profile = ChatbyProfilePage(page, base_url)
    profile.open()
    values, same_as_mailing = profile.values(), profile.is_billing_same_as_mailing()
    yield profile
    profile.restore(values, same_as_mailing)


@pytest.fixture()
def register_page(page: Page, base_url: str) -> ChatbyRegisterPage:
    return ChatbyRegisterPage(page, base_url)


# Sign-in and navigation


@given("I am signed in to the Portal")
def signed_in(signed_in_portal: ChatbyPortalPage) -> None:
    pass


@given("I am signed out")
def signed_out(page: Page) -> None:
    page.context.clear_cookies()


@given(parsers.parse('I open the Portal page "{path}"'))
@when(parsers.parse('I open the Portal page "{path}"'))
def open_portal_page(portal: ChatbyPortalPage, path: str) -> None:
    portal.open_path(path)


@when("I sign in with my account")
def sign_in_with_account(sign_in: Callable[[], None]) -> None:
    sign_in()


@when("I submit the login form empty")
def submit_empty_login(login_page: ChatbyLoginPage) -> None:
    login_page.submit()


@when(parsers.parse('I try to sign in as "{user}" with a wrong password'))
def sign_in_wrongly(login_page: ChatbyLoginPage, portal_data: dict[str, Any], user: str) -> None:
    unknown = portal_data["login"]["unregistered_user"]
    emails = {"my account": config.chatby.email, "an unregistered user": unknown["email"]}
    login_page.login(ChatbyConfig(email=emails[user], password=unknown["password"]))


@then("the login error does not say whether the account exists")
def neutral_login_error(login_page: ChatbyLoginPage, portal_data: dict[str, Any]) -> None:
    assert login_page.error_message() == portal_data["login"]["invalid_login_error"]


@then(parsers.parse('the login form asks for "{fields}"'))
def login_form_asks_for(login_page: ChatbyLoginPage, fields: str) -> None:
    assert login_page.missing_required_fields() == fields.split(", ")


@then("I have to sign in")
def login_required(portal: ChatbyPortalPage) -> None:
    assert portal.is_login_required()


@then(parsers.parse('I am on the Portal page "{path}"'))
def on_portal_page(portal: ChatbyPortalPage, path: str) -> None:
    assert portal.path() == path


@then(parsers.parse('"{name}" comes right after "{before}" and before "{after}" in the menu'))
def menu_order(portal: ChatbyPortalPage, name: str, before: str, after: str) -> None:
    menu = portal.menu_items()
    position = menu.index(name)
    assert menu[position - 1 : position + 2] == [before, name, after]


@when("I open the user settings menu")
def open_user_settings(portal: ChatbyPortalPage) -> None:
    portal.open_user_settings()


@when(parsers.parse('I choose "{name}" in the user settings menu'))
def choose_user_setting(portal: ChatbyPortalPage, name: str) -> None:
    portal.choose_user_setting(name)


@when("I log out from the top bar")
def log_out_from_top_bar(portal: ChatbyPortalPage) -> None:
    portal.log_out_from_top_bar()


@then(parsers.parse('the user settings menu offers "{names}"'))
def user_settings_offer(portal: ChatbyPortalPage, names: str) -> None:
    assert set(names.split(", ")) <= set(portal.user_settings_items())


@then("the side menu shows my own email")
def own_email_shown(portal: ChatbyPortalPage) -> None:
    # Compared first, so a failed check does not print the email in the report.
    is_own_email = portal.signed_in_email().lower() == config.chatby.email.lower()
    assert is_own_email, "The side menu shows a different email"
    has_placeholder = "Username" in portal.header_text()
    assert not has_placeholder, "The side menu shows the placeholder Username"


@when("I use a phone-sized screen")
def use_phone_size(portal: ChatbyPortalPage) -> None:
    portal.use_phone_size()


@then("the page fits the screen width")
def page_fits(portal: ChatbyPortalPage) -> None:
    assert not portal.is_wider_than_screen()


@then(parsers.parse('I see the message "{message}"'))
def see_message(portal: ChatbyPortalPage, message: str) -> None:
    assert portal.notification() == message


@then(parsers.parse('I am asked to confirm "{message}"'))
def asked_to_confirm(portal: ChatbyPortalPage, message: str) -> None:
    assert portal.dialog_message() == message


@when("I confirm")
def confirm(portal: ChatbyPortalPage) -> None:
    portal.confirm_dialog()


@when("I confirm the change")
def confirm_change(portal: ChatbyPortalPage) -> None:
    portal.confirm_dialog_and_wait_for_page()


@when(parsers.parse('I close the question with "{how}"'))
def dismiss(portal: ChatbyPortalPage, how: str) -> None:
    portal.dismiss_dialog(how)


# Profile


@given("I open my profile")
@when("I open my profile")
def open_profile(profile_page: ChatbyProfilePage) -> None:
    profile_page.open()


@given(parsers.parse('I save the profile details of "{name}"'))
@when(parsers.parse('I save the profile details of "{name}"'))
def save_profile(profile_page: ChatbyProfilePage, portal_data: dict[str, Any], name: str) -> None:
    profile_page.fill(portal_data["profiles"][name])
    profile_page.save()


@when(parsers.parse('I save "{value}" as my "{field}"'))
def save_field(profile_page: ChatbyProfilePage, field: str, value: str) -> None:
    profile_page.fill({field: value})
    profile_page.save()


@when(parsers.parse('I save {length:d} characters as my "{field}"'))
def save_long_field(profile_page: ChatbyProfilePage, field: str, length: int) -> None:
    profile_page.fill_beyond_limit(field, "A" * length)
    profile_page.save()


@when("I save an empty profile")
def save_empty_profile(profile_page: ChatbyProfilePage) -> None:
    profile_page.set_billing_same_as_mailing(False)
    profile_page.fill(dict.fromkeys(profile_page.FIELDS, ""))
    profile_page.set_billing_same_as_mailing(True)
    profile_page.save()


@given("my billing address is different from my mailing address")
@when("I choose a separate billing address")
def separate_billing(profile_page: ChatbyProfilePage) -> None:
    profile_page.set_billing_same_as_mailing(False)


@given("my billing address is the same as my mailing address")
@when("I choose to use my mailing address for billing")
def same_billing(profile_page: ChatbyProfilePage) -> None:
    profile_page.set_billing_same_as_mailing(True)


@when("I save the profile without its security token")
def save_without_token(profile_page: ChatbyProfilePage, world: dict[str, Any]) -> None:
    profile_page.fill({"First Name": "Forged"})
    world["status"] = profile_page.save_without_security_token()


@then(parsers.parse("the request is rejected with status {status:d}"))
def request_rejected(world: dict[str, Any], status: int) -> None:
    assert world["status"] == status


@then(parsers.parse('my profile shows the details of "{name}"'))
def profile_shows(profile_page: ChatbyProfilePage, portal_data: dict[str, Any], name: str) -> None:
    expected = portal_data["profiles"][name]
    assert {field: profile_page.value(field) for field in expected} == expected


@then(parsers.parse('my "{field}" is "{value}"'))
def field_is(profile_page: ChatbyProfilePage, field: str, value: str) -> None:
    assert profile_page.value(field) == value


@then(parsers.parse('my "{field}" has {length:d} characters'))
def field_length(profile_page: ChatbyProfilePage, field: str, length: int) -> None:
    assert len(profile_page.value(field)) == length


@then(parsers.parse('my "{field}" is not "{value}"'))
def field_is_not(profile_page: ChatbyProfilePage, field: str, value: str) -> None:
    assert profile_page.value(field) != value


@then("every profile field is empty")
def profile_empty(profile_page: ChatbyProfilePage) -> None:
    # The country may show its default value.
    filled = {field: value for field, value in profile_page.values().items() if value}
    assert set(filled.values()) <= {"United States"}


@then("the billing address is hidden")
def billing_hidden(profile_page: ChatbyProfilePage) -> None:
    assert profile_page.is_billing_same_as_mailing()
    assert not profile_page.is_billing_address_shown()


@then("the billing address is shown")
def billing_shown(profile_page: ChatbyProfilePage) -> None:
    assert not profile_page.is_billing_same_as_mailing()
    assert profile_page.is_billing_address_shown()


@then(parsers.parse('the "{field}" error is "{message}"'))
def field_error(profile_page: ChatbyProfilePage, field: str, message: str) -> None:
    assert profile_page.field_error(field) == message


# Registration and Google sign-in


@given("I open the registration page")
@when("I open the registration page")
def open_registration(register_page: ChatbyRegisterPage) -> None:
    register_page.open()


@when(parsers.parse('I open the registration page from the campaign "{campaign}"'))
def open_registration_from_campaign(
    register_page: ChatbyRegisterPage, world: dict[str, Any], campaign: str
) -> None:
    world["earlier_campaign"] = register_page.remembered_campaign()
    register_page.open(campaign)


@then("no campaign is remembered")
def no_campaign(register_page: ChatbyRegisterPage) -> None:
    assert register_page.remembered_campaign() is None


@then("the registration page does not show the campaign")
def campaign_not_shown(register_page: ChatbyRegisterPage) -> None:
    assert register_page.extra_field_names() == []
    assert [word for word in ("utm", "gclid", "campaign") if word in register_page.text().lower()] == []


@then("the campaign is remembered where page scripts cannot read it")
def campaign_remembered(register_page: ChatbyRegisterPage) -> None:
    assert register_page.remembered_campaign()
    assert register_page.is_campaign_hidden_from_scripts()


@then("the remembered campaign is updated")
def campaign_updated(register_page: ChatbyRegisterPage, world: dict[str, Any]) -> None:
    assert register_page.remembered_campaign() not in (None, world["earlier_campaign"])


@then(parsers.parse('the registration form shows "{fields}"'))
def registration_shows(register_page: ChatbyRegisterPage, fields: str) -> None:
    assert register_page.visible_fields() == fields.split(", ")


@when(parsers.parse('I register with email "{email}", password "{password}" and confirmation "{confirmation}"'))
def register(register_page: ChatbyRegisterPage, email: str, password: str, confirmation: str) -> None:
    register_page.register(email, password, confirmation)


@when("I submit the registration form empty")
def submit_empty_registration(register_page: ChatbyRegisterPage) -> None:
    register_page.submit()


@then(parsers.parse('the registration form refuses "{fields}"'))
def registration_refuses(register_page: ChatbyRegisterPage, fields: str) -> None:
    assert register_page.rejected_fields() == fields.split(", ")


@then("I am still on the registration page")
def still_registering(register_page: ChatbyRegisterPage) -> None:
    assert register_page.path().startswith(register_page.PATH)


@then("the registration form explains the problem")
def registration_error(register_page: ChatbyRegisterPage) -> None:
    assert register_page.errors()


@then("I can continue with Google")
def google_offered(register_page: ChatbyRegisterPage) -> None:
    assert register_page.has_google_button()


@when("I continue with Google")
def continue_with_google(register_page: ChatbyRegisterPage) -> None:
    register_page.continue_with_google()


@then(parsers.parse('I am on the website "{host}"'))
def on_website(register_page: ChatbyRegisterPage, host: str) -> None:
    assert register_page.current_host() == host
