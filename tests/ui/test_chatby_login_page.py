from typing import Any, Callable

import pytest
from playwright.sync_api import Page

from ai_qa.config import ChatbyConfig, config
from ai_qa.pages.chatby_login_page import ChatbyLoginPage


@pytest.fixture()
def login_data(load_test_data: Callable[[str], dict[str, Any]]) -> dict[str, Any]:
    return load_test_data("chatby_login")


@pytest.fixture()
def registered_user() -> ChatbyConfig:
    if not (config.chatby.email and config.chatby.password):
        pytest.fail("Set CHATBY_EMAIL and CHATBY_PASSWORD in .env (see .env.example).", pytrace=False)
    return config.chatby


@pytest.fixture()
def login_page(page: Page, login_data: dict[str, Any]) -> ChatbyLoginPage:
    login_page = ChatbyLoginPage(page, login_data["url"])
    login_page.open()
    return login_page


def test_registered_user_reaches_dashboard(
    login_page: ChatbyLoginPage, registered_user: ChatbyConfig, login_data: dict[str, Any]
) -> None:
    login_page.login(registered_user)
    login_page.wait_for_portal()

    assert login_page.title() == login_data["dashboard_title"]


def test_unregistered_user_is_rejected(
    login_page: ChatbyLoginPage, login_data: dict[str, Any]
) -> None:
    login_page.login(ChatbyConfig(**login_data["unregistered_user"]))

    assert login_page.error_message() == login_data["invalid_login_error"]
    assert login_page.title() == login_data["login_title"]


def test_empty_login_form_is_not_submitted(
    login_page: ChatbyLoginPage, login_data: dict[str, Any]
) -> None:
    login_page.submit()

    assert login_page.missing_required_fields() == ["email", "password"]
    assert login_page.title() == login_data["login_title"]
