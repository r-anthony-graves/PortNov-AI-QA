"""Component object for the round question buttons that explain a field."""

from __future__ import annotations

from playwright.sync_api import Locator, Page
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError


class ChatbyInlineHelp:
    FADE_TIMEOUT_MS = 2_000

    def __init__(self, page: Page) -> None:
        self._page = page
        self._popovers = page.locator(".popover:visible")

    def _button(self, name: str) -> Locator:
        # Some fields, such as Display name, also exist in a closed window.
        return self._page.get_by_role("button", name=f"Help for {name}", exact=True).first

    def is_offered(self, name: str) -> bool:
        return self._button(name).is_visible()

    def open(self, name: str) -> None:
        self._button(name).click()
        self._popovers.filter(has_text=self._button(name).get_attribute("data-content")).wait_for()
        # The help text that was open before fades out, so give it time to disappear.
        try:
            self._popovers.nth(1).wait_for(state="hidden", timeout=self.FADE_TIMEOUT_MS)
        except PlaywrightTimeoutError:
            return

    def open_with_key(self, name: str, key: str) -> None:
        self._button(name).press(key)
        self._popovers.first.wait_for()

    def close(self, how: str) -> None:
        if how == "Esc key":
            self._page.keyboard.press("Escape")
        elif how == "click outside":
            self._page.locator("#page-wrapper .page-heading, #page-wrapper .wrapper-content").first.click(
                position={"x": 5, "y": 5}
            )
        else:
            raise ValueError(f"Unknown way to close help: {how}")
        self._popovers.first.wait_for(state="hidden")

    def texts(self) -> list[str]:
        return [text.strip() for text in self._popovers.all_inner_texts()]

    def is_inside_screen(self) -> bool:
        box = self._popovers.first.bounding_box()
        return box["x"] >= 0 and box["x"] + box["width"] <= self._page.viewport_size["width"]
