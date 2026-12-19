import pytest
import re
from playwright.sync_api import Page, expect


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args, playwright):
    return {"viewport": {"width": 1440, "height": 1000}}


def test_example(page: Page) -> None:
    page.goto("https://nop-qa.portnov.com/")
    page.get_by_role("link", name="Electronics").first.click()
    page.get_by_role("link", name="Picture for category Camera").click()
    page.get_by_role("link", name="Nikon D5500 DSLR", exact=True).click()
    expect(page.get_by_role("heading", name="Nikon D5500 DSLR")).to_be_visible()