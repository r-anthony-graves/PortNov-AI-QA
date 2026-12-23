"""Parts shared by every signed-in ChatBy portal page: menu, header, messages and dialogs."""

from __future__ import annotations

from playwright.sync_api import Locator, Page


class ChatbyPortalPage:
    def __init__(self, page: Page, base_url: str) -> None:
        self._page = page
        self._base_url = base_url.rstrip("/")
        self._menu_links = page.locator("#side-menu > li:not(.nav-header) > a")
        self._header = page.locator("#side-menu .profile-element")
        self._header_email = self._header.locator(".font-bold")
        self._settings_items = self._header.locator(".dropdown-item")
        self._top_bar_logout = page.locator("form[action$='/Logout'] button", has_text="Log out")
        self._notification = page.locator(".portal-notification-message")
        self._dialog = page.locator("#portal-confirmation-modal")
        self._row_menu_items = page.locator(".actions-menu-button-item:visible")
        self._body = page.locator("body")
        self._menu_toggle = page.locator(".navbar-minimalize")
        self._page_area = page.locator("#page-wrapper")
        self._page_content = page.locator("#page-wrapper .wrapper-content").first
        self._full_width_bars = page.locator("#page-wrapper .navbar-static-top, #page-wrapper .footer")
        self._tour_tip = page.locator(".portal-onboarding-tour-popover")
        self._tap_areas = page.locator("#side-menu .profile-element > a, #side-menu .logo-element")

    def open_path(self, path: str) -> int:
        """Open a portal address and return its HTTP status."""
        response = self._page.goto(f"{self._base_url}{path}", wait_until="networkidle")
        return response.status if response else 0

    def path(self) -> str:
        return self._page.url.removeprefix(self._base_url)

    def is_login_required(self) -> bool:
        return "/Identity/Account/Login" in self._page.url

    def wait_until_ready(self) -> None:
        """Wait for the page scripts, because menus do not open before they are loaded."""
        self._page.wait_for_load_state("networkidle")

    def close_tour_tips_when_shown(self) -> None:
        """Press OK on each guided tour tip, because an open tip blocks the page. The tour itself stays on."""
        self._page.add_locator_handler(
            self._tour_tip, lambda tip: tip.locator("[data-role=ok]").click(), no_wait_after=True
        )

    def menu_items(self) -> list[str]:
        return [text.strip() for text in self._menu_links.all_inner_texts()]

    def open_menu_item(self, name: str) -> None:
        self._menu_links.filter(has_text=name).click()
        self._page.wait_for_load_state("load")

    def toggle_menu(self) -> None:
        was_collapsed = self.is_menu_collapsed()
        self._menu_toggle.click()
        self._page.wait_for_function(
            "wasCollapsed => document.body.classList.contains('mini-navbar') !== wasCollapsed", arg=was_collapsed
        )

    def is_menu_collapsed(self) -> bool:
        return "mini-navbar" in (self._body.get_attribute("class") or "")

    def tap_highlights(self) -> set[tuple[str, str]]:
        """Return the tap colour and text selection of the logo and the user settings."""
        styles = self._tap_areas.evaluate_all(
            """elements => elements.map(element => {
                const style = getComputedStyle(element);
                return [style.webkitTapHighlightColor, style.userSelect];
            })"""
        )
        return {tuple(style) for style in styles}

    def row_menu(self) -> list[tuple[str, str]]:
        """Return the name and the icon of each action in the open row menu."""
        self._row_menu_items.first.wait_for()
        return [
            (item.inner_text().strip(), (item.locator("i").get_attribute("class") or "").removeprefix("fa "))
            for item in self._row_menu_items.all()
        ]

    def is_row_menu_inside_table(self) -> bool:
        return self._row_menu_items.first.evaluate("item => item.closest('.table-responsive') !== null")

    def signed_in_email(self) -> str:
        return self._header_email.inner_text().strip()

    def header_text(self) -> str:
        return self._header.inner_text()

    def open_user_settings(self) -> None:
        self._header.locator("[data-toggle=dropdown]").click()
        self._settings_items.first.wait_for()

    def user_settings_items(self) -> list[str]:
        return [text.strip() for text in self._settings_items.all_inner_texts()]

    def choose_user_setting(self, name: str) -> None:
        self.open_user_settings()
        self._settings_items.filter(has_text=name).click()
        self._page.wait_for_load_state("networkidle")

    def log_out_from_top_bar(self) -> None:
        self._top_bar_logout.click()
        self._page.wait_for_load_state("networkidle")

    def notification(self) -> str:
        self._notification.first.wait_for()
        return self._notification.first.inner_text().strip()

    def dialog_message(self) -> str:
        self._dialog.wait_for()
        return self._dialog.locator(".modal-body").inner_text().strip()

    def confirm_dialog(self) -> None:
        self._dialog.locator("#portal-confirmation-ok").click()
        self._dialog.wait_for(state="hidden")

    def confirm_dialog_and_wait_for_page(self) -> None:
        """Confirm a question whose answer sends a form and loads the page again."""
        with self._page.expect_navigation(wait_until="networkidle"):
            self._dialog.locator("#portal-confirmation-ok").click()

    def dismiss_dialog(self, how: str) -> None:
        self._dialog.wait_for()
        if how == "Cancel":
            self._dialog.locator("#portal-confirmation-cancel").click()
        elif how == "close button":
            self._dialog.locator(".close").click()
        elif how == "Esc key":
            self._page.keyboard.press("Escape")
        elif how == "click outside":
            self._dialog.click(position={"x": 5, "y": 5})
        else:
            raise ValueError(f"Unknown way to dismiss a dialog: {how}")
        self._dialog.wait_for(state="hidden")

    def use_phone_size(self) -> None:
        self._page.set_viewport_size({"width": 375, "height": 800})

    def use_screen_width(self, width: int) -> None:
        self._page.set_viewport_size({"width": width, "height": 900})

    def content_width_and_gaps(self) -> tuple[float, float, float]:
        """Return the width of the page content and the free space left and right of it."""
        self._wait_until_content_stops_moving()
        area, content = self._page_area.bounding_box(), self._page_content.bounding_box()
        left = content["x"] - area["x"]
        return content["width"], left, area["width"] - content["width"] - left

    def _wait_until_content_stops_moving(self) -> None:
        """The page slides in when it opens and when the menu changes, so wait for half a second of rest."""
        self._page_content.evaluate(
            """element => new Promise(resolve => {
                let last = '', since = performance.now();
                const check = now => {
                    const box = element.getBoundingClientRect(), current = `${box.left} ${box.width}`;
                    if (current !== last) { last = current; since = now; }
                    if (now - since > 500) { resolve(); } else { requestAnimationFrame(check); }
                };
                requestAnimationFrame(check);
            })"""
        )

    def are_bars_full_width(self) -> bool:
        area = self._page_area.bounding_box()["width"]
        return all(abs(bar.bounding_box()["width"] - area) <= 1 for bar in self._full_width_bars.all())

    def open_without_https(self, path: str) -> str:
        """Open an address with http:// and return the address the browser ends on."""
        self._page.goto(f"{self._base_url.replace('https://', 'http://')}{path}")
        return self._page.url

    def is_wider_than_screen(self) -> bool:
        return self._page.evaluate("document.documentElement.scrollWidth > window.innerWidth")

    @staticmethod
    def _visible_texts(messages: Locator) -> list[str]:
        return [m.inner_text().strip() for m in messages.all() if m.is_visible() and m.inner_text().strip()]
