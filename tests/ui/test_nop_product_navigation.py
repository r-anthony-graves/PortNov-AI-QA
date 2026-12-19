from playwright.sync_api import Page, expect


def test_user_can_open_nikon_camera_from_electronics(page: Page) -> None:
    page.goto("https://nop-qa.portnov.com/")
    page.get_by_role("link", name="Electronics").first.click()
    page.get_by_role("link", name="Picture for category Camera").click()
    page.get_by_role("link", name="Nikon D5500 DSLR", exact=True).click()
    expect(page.get_by_role("heading", name="Nikon D5500 DSLR")).to_be_visible()
