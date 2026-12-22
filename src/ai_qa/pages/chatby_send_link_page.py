"""Component object for the Send Link window on the Links tab."""

from __future__ import annotations

from playwright.sync_api import Page


class ChatbySendLinkWindow:
    def __init__(self, page: Page) -> None:
        self._page = page
        self._window = page.locator(".modal.show:has([name=ContactPermissionAcknowledged])")
        self._form = self._window.locator("form")
        self._link = self._window.locator("input[readonly]").first
        self._transport = self._window.locator("[name=Transport]")
        self._recipient = self._window.locator("[name=Recipient]")
        self._permission = self._window.locator("[name=ContactPermissionAcknowledged][type=checkbox]")
        self._preview = self._window.locator(".send-link-preview")
        self._send = self._window.locator("button[type=submit]")
        self._cancel = self._window.get_by_role("button", name="Cancel", exact=True)

    def wait_until_open(self) -> None:
        self._window.wait_for()

    def link(self) -> str:
        return self._link.input_value()

    def text(self) -> str:
        return " ".join(self._window.inner_text().split())

    def transports(self) -> list[str]:
        return [text.strip() for text in self._transport.locator("option").all_inner_texts()]

    def fill_recipient(self, recipient: str) -> None:
        self._recipient.fill(recipient)

    def recipient(self) -> str:
        return self._recipient.input_value()

    def permission_label(self) -> str:
        return self._permission.evaluate("element => element.closest('label')?.innerText ?? element.labels[0].innerText").strip()

    def give_permission(self) -> None:
        self._permission.check()

    def has_permission(self) -> bool:
        return self._permission.is_checked()

    def can_send(self) -> bool:
        return self._send.is_enabled()

    def send(self) -> None:
        """Press Send and wait until the server has answered."""
        with self._page.expect_response(lambda response: response.request.method == "POST"):
            self._send.click()

    def cancel(self) -> None:
        self._cancel.click()
        self._window.wait_for(state="hidden")

    def preview(self) -> str:
        return " ".join(self._preview.inner_text().split())

    def preview_height(self) -> int:
        return round(self._preview.bounding_box()["height"])

    def is_preview_scrollable(self) -> bool:
        return self._preview.evaluate("element => element.scrollHeight > element.clientHeight")

    def send_without_permission(self, recipient: str) -> tuple[int, dict]:
        """Post the form as a forged request would: signed in, but without the permission tick."""
        response = self._form.evaluate(
            """async (form, recipient) => {
                const data = new FormData(form);
                data.set('Recipient', recipient);
                data.delete('ContactPermissionAcknowledged');
                const reply = await fetch(form.action, {
                    method: 'POST', body: data, headers: {'X-Requested-With': 'XMLHttpRequest'}});
                return [reply.status, await reply.json().catch(() => ({}))];
            }""",
            recipient,
        )
        return response[0], response[1]
