"""Reusable steps for the ChatBy.Link API. Everything a scenario creates is deleted afterwards."""

from __future__ import annotations

from typing import Generator
from uuid import uuid4

import pytest
from pytest_bdd import given, then, when

from bdd.steps.api_steps import ApiSession

TEMPLATES = "/api/v1/chat-templates"
TEMPLATE = TEMPLATES + "/{{templateId}}"
LINKS = TEMPLATE + "/links"
LINK = LINKS + "/{{linkId}}"


@pytest.fixture()
def chatby_cleanup(api_session: ApiSession) -> Generator[None, None, None]:
    yield
    if "linkId" in api_session.saved:
        api_session.send("DELETE", LINK)
    if "templateId" in api_session.saved:
        api_session.send("DELETE", TEMPLATE)


@given("I have a unique name for test data")
def unique_name(api_session: ApiSession):
    api_session.saved["unique"] = f"QA BDD {uuid4().hex[:8]}"


@given("I have created a chat template")
@when("I create a chat template")
def create_template(api_session: ApiSession, chatby_cleanup: None):
    unique_name(api_session)
    body = (
        '{"title": "{{unique}}", "dialogInitiator": "Client", '
        '"systemPrompt": "You are a test assistant created by an automated QA run.", '
        '"completionMessage": "Thank you, the test conversation is complete."}'
    )
    _save_id(api_session, TEMPLATES, body, "templateId")


@given("I have created a chat link")
@when("I create a chat link")
def create_link(api_session: ApiSession):
    body = (
        '{"identifierType": "Random", "usageMode": "Reusable", '
        '"displayName": "QA BDD link", "passwordProtected": false}'
    )
    _save_id(api_session, LINKS, body, "linkId")


@given("I have created a chat link with a password and an open limit of 5")
def create_protected_link(api_session: ApiSession):
    body = (
        '{"identifierType": "Random", "usageMode": "Reusable", "displayName": "QA BDD protected", '
        '"openLimit": 5, "passwordProtected": true, "password": "Qa!1234567890abcdef"}'
    )
    _save_id(api_session, LINKS, body, "linkId")


@given("the account has a chat session")
def account_has_session(api_session: ApiSession):
    response = api_session.send("GET", "/api/v1/chat-sessions?Page=1&PageSize=20")
    assert response.status == 200, response.text()[:300]
    sessions = response.json()["items"]
    if not sessions:
        pytest.skip("The account has no chat session yet")
    api_session.saved["sessionId"] = sessions[0]["id"]


@then("deleting the chat link and the chat template succeeds")
def delete_created_data(api_session: ApiSession):
    for path, name in ((LINK, "linkId"), (TEMPLATE, "templateId")):
        response = api_session.send("DELETE", path)
        assert response.ok, f"DELETE {name}: {response.status}"
        del api_session.saved[name]


def _save_id(api_session: ApiSession, path: str, body: str, name: str) -> None:
    response = api_session.send("POST", path, body=body)
    assert response.ok, f"Got {response.status}: {response.text()[:300]}"
    api_session.saved[name] = response.json()["id"]
