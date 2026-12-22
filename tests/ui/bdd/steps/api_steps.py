"""Reusable steps for any HTTP API: choose the API, send a request, check the response."""

from __future__ import annotations

import json
import re
import time
from dataclasses import dataclass, field
from typing import Any, Callable, Generator

import pytest
from playwright.sync_api import APIRequestContext, APIResponse, Playwright
from playwright.sync_api import Error as PlaywrightError
from pytest_bdd import given, parsers, then, when

from ai_qa.config import config

TIMEOUT_MS = 60_000
JSON_TYPE = "application/json"
PLACEHOLDER = re.compile(r"\{\{(.+?)\}\}")


@dataclass(frozen=True)
class Api:
    base_url: str
    key_setting: str
    key_header: str
    key_prefix: str = ""
    key: str = field(default="", repr=False)

    def auth(self, key: str) -> dict[str, str]:
        return {self.key_header: f"{self.key_prefix}{key}"}


APIS = {
    "image AI": Api(
        base_url=config.image_ai.base_url,
        key_setting="IMAGE_AI_API_KEY",
        key_header="X-API-Key",
        key=config.image_ai.api_key,
    ),
    "ChatBy.Link": Api(
        base_url=config.chatby_api.base_url,
        key_setting="CHATBY_API_KEY",
        key_header="Authorization",
        key_prefix="Bearer ",
        key=config.chatby_api.api_key,
    ),
}


class ApiSession:
    """One scenario's connection: headers, saved values and every response, in order."""

    def __init__(self, new_context: Callable[..., APIRequestContext]) -> None:
        self._new_context = new_context
        self._request: APIRequestContext | None = None
        self.api: Api | None = None
        self.headers: dict[str, str] = {}
        self.saved: dict[str, str] = {}
        self.resolvers: dict[str, Callable[[str], str]] = {}
        self.responses: list[APIResponse] = []
        self.seconds: list[float] = []

    def open(self, api: Api, headers: dict[str, str]) -> None:
        self.api = api
        self.headers = headers
        self._request = self._new_context(base_url=api.base_url)

    @property
    def last(self) -> APIResponse:
        assert self.responses, "Send a request first"
        return self.responses[-1]

    def fill_in(self, text: str) -> str:
        """Replace {{name}} with a saved value and {{kind:value}} with what its resolver returns."""

        def _value(match: re.Match[str]) -> str:
            kind, separator, value = match[1].partition(":")
            if separator:
                return self.resolvers[kind](value)
            return self.saved[kind]

        return PLACEHOLDER.sub(_value, text)

    def send(
        self,
        method: str,
        path: str,
        *,
        body: str | None = None,
        content_type: str = JSON_TYPE,
        multipart: dict[str, Any] | None = None,
    ) -> APIResponse:
        assert self._request, "Choose an API first"
        options: dict[str, Any] = {"headers": dict(self.headers)}
        if multipart:
            options["multipart"] = multipart
        elif body is not None:
            options["headers"]["Content-Type"] = content_type
            options["data"] = self.fill_in(body)
        started = time.perf_counter()
        try:
            response = self._request.fetch(
                self.fill_in(path), method=method, timeout=TIMEOUT_MS, **options
            )
        except PlaywrightError as error:
            # The full error lists request headers, which would put the API key in reports.
            reason = error.message.splitlines()[0]
        else:
            self.seconds.append(time.perf_counter() - started)
            self.responses.append(response)
            return response
        raise ConnectionError(f"{method} {path} failed: {reason}")


def _field(body: Any, path: str) -> Any:
    for part in path.split("."):
        body = body[int(part)] if isinstance(body, list) else body[part]
    return body


@pytest.fixture()
def api_session(playwright: Playwright) -> Generator[ApiSession, None, None]:
    contexts: list[APIRequestContext] = []

    def _new_context(**options: Any) -> APIRequestContext:
        contexts.append(playwright.request.new_context(**options))
        return contexts[-1]

    yield ApiSession(_new_context)
    for context in contexts:
        context.dispose()


# Choose the API and the key


@given(parsers.parse('I use the "{name}" API with a valid key'))
def use_api_with_key(api_session: ApiSession, name: str):
    api = APIS[name]
    if not api.key:
        pytest.skip(f"{api.key_setting} is not set in .env")
    api_session.open(api, api.auth(api.key))


@given(parsers.parse('I use the "{name}" API without a key'))
def use_api_without_key(api_session: ApiSession, name: str):
    api_session.open(APIS[name], {})


@given(parsers.parse('I use the "{name}" API with the key "{key}"'))
def use_api_with_given_key(api_session: ApiSession, name: str, key: str):
    api_session.open(APIS[name], APIS[name].auth(key))


@when("I change the last character of the key")
def change_last_key_character(api_session: ApiSession):
    api = api_session.api
    api_session.headers = api.auth(api.key[:-1] + ("a" if api.key[-1] != "a" else "b"))


@when("I add a space after the key")
def add_space_after_key(api_session: ApiSession):
    api_session.headers = api_session.api.auth(api_session.api.key + " ")


@when("I empty the key header")
def empty_key_header(api_session: ApiSession):
    api_session.headers = api_session.api.auth("")


@when(parsers.parse('I move the key to the header "{header}"'))
def move_key_to_header(api_session: ApiSession, header: str):
    api_session.headers = {header: api_session.api.key}


@when(parsers.parse('I move the key to the query parameter "{name}"'))
def move_key_to_query(api_session: ApiSession, name: str):
    api_session.headers = {}
    api_session.saved["query"] = f"?{name}={api_session.api.key}"


# Send requests


@when(parsers.re(r'I send (?P<method>GET|POST|PUT|DELETE) "(?P<path>[^"]+)"$'))
def send_request(api_session: ApiSession, method: str, path: str):
    api_session.send(method, path)


@when(parsers.re(r'I send (?P<method>POST|PUT) "(?P<path>[^"]+)" with the body:$'))
def send_request_with_body(api_session: ApiSession, method: str, path: str, docstring: str):
    api_session.send(method, path, body=docstring)


@when(parsers.re(r'I send POST "(?P<path>[^"]+)" as "(?P<content_type>[^"]+)" with the body:$'))
def send_request_as_type(api_session: ApiSession, path: str, content_type: str, docstring: str):
    api_session.send("POST", path, body=docstring, content_type=content_type)


@when(parsers.parse('I send POST "{path}" {count:d} times with the body:'))
def send_request_many_times(api_session: ApiSession, path: str, count: int, docstring: str):
    for _ in range(count):
        api_session.send("POST", path, body=docstring)


@when(parsers.parse('I save the response field "{path}" as "{name}"'))
def save_response_field(api_session: ApiSession, path: str, name: str):
    api_session.saved[name] = str(_field(api_session.last.json(), path))


# Check responses


@then(parsers.parse("the response status is {status:d}"))
def response_status_is(api_session: ApiSession, status: int):
    actual = api_session.last
    assert actual.status == status, f"Got {actual.status}: {_preview(actual)}"


@then(parsers.re(r"the response status is one of (?P<statuses>[\d, ]+)$"))
def response_status_is_one_of(api_session: ApiSession, statuses: str):
    actual = api_session.last
    assert actual.status in json.loads(f"[{statuses}]"), f"Got {actual.status}: {_preview(actual)}"


@then(parsers.parse("every response status is {status:d}"))
def every_response_status_is(api_session: ApiSession, status: int):
    assert [response.status for response in api_session.responses] == [status] * len(
        api_session.responses
    )


@then(parsers.parse('the response text contains "{text}"'))
def response_text_contains(api_session: ApiSession, text: str):
    assert text.lower() in api_session.last.text().lower(), _preview(api_session.last)


@then(parsers.parse('the response text contains the words "{words}"'))
def response_text_contains_words(api_session: ApiSession, words: str):
    text = api_session.last.text().lower()
    missing = [word for word in words.split(", ") if word.lower() not in text]
    assert not missing, f"Missing words {missing} in: {_preview(api_session.last)}"


@then("the response does not reveal internal details")
def response_hides_internals(api_session: ApiSession):
    text = api_session.last.text()
    found = [clue for clue in ("   at ", "Exception", "arn:aws", ":\\", "/src/") if clue in text]
    assert not found, f"Found {found} in: {_preview(api_session.last)}"


@then(parsers.parse('the response type is "{content_type}"'))
def response_type_is(api_session: ApiSession, content_type: str):
    assert api_session.last.headers.get("content-type", "").startswith(content_type)


@then(parsers.parse('the response header "{name}" starts with "{text}"'))
def response_header_starts_with(api_session: ApiSession, name: str, text: str):
    value = api_session.last.headers.get(name.lower(), "")
    assert value.startswith(text), f"{name} is {value!r}"


@then(parsers.parse('the response field "{path}" is {expected}'))
def response_field_is(api_session: ApiSession, path: str, expected: str):
    actual = _field(api_session.last.json(), path)
    assert actual == json.loads(expected), f"{path} is {actual!r}"


@then(parsers.parse("the response list has {count:d} items"))
def response_list_has_items(api_session: ApiSession, count: int):
    items = api_session.last.json()
    assert len(items) == count, f"Got {len(items)}: {_preview(api_session.last)}"


@then(parsers.parse("the response list has at most {count:d} items"))
def response_list_has_at_most(api_session: ApiSession, count: int):
    assert len(api_session.last.json()) <= count


@then(parsers.parse('every item has "{name}" from {low:g} to {high:g}'))
def every_item_is_in_range(api_session: ApiSession, name: str, low: float, high: float):
    values = [_field(item, name) for item in api_session.last.json()]
    assert values and all(low <= value <= high for value in values), values


@then(parsers.parse('one item has "{name}" equal to "{value}"'))
def one_item_has_value(api_session: ApiSession, name: str, value: str):
    assert value in [item[name] for item in api_session.last.json()]


@then(parsers.parse("every response arrives within {limit:g} seconds"))
def every_response_is_fast(api_session: ApiSession, limit: float):
    times = [round(seconds, 2) for seconds in api_session.seconds]
    assert max(times) < limit, f"Seconds: {times}"


def _preview(response: APIResponse) -> str:
    return response.body()[:300].decode("utf-8", errors="replace")
