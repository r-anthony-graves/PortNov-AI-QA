"""Page object for the ChatBy chat template editor, including saved prompts."""

from __future__ import annotations

from playwright.sync_api import Locator, Page

from ai_qa.pages.chatby_portal_page import ChatbyPortalPage


class ChatbyTemplateEditorPage(ChatbyPortalPage):
    def __init__(self, page: Page, base_url: str, edit_path: str) -> None:
        super().__init__(page, base_url)
        self._edit_path = edit_path
        self._fields = {
            "Title": page.locator("#Title"),
            "Opening message": page.locator("#OpeningMessage"),
            "Completion message": page.locator("#CompletionMessage"),
        }
        self._initiator = page.locator("#DialogInitiator")
        self._prompt = page.locator("#SystemPrompt")
        self._preview = page.locator(".md-preview")
        self._toolbar_buttons = page.locator(".md-header button")
        self._view_edit = page.get_by_role("button", name="View/Edit")
        self._save = page.locator("[data-chat-template-save]")
        self._cancel = page.locator("[data-chat-template-cancel]")
        self._delete = page.locator("[data-confirm-form=delete-chat-template-form]")
        self._errors = page.locator("#chat-template-editor-form .text-danger")
        self._tabs = page.locator(".nav-tabs a")
        self._branding = page.locator("#branding-tab")
        self._system_templates = page.locator("#SystemPromptTemplateSelector")
        self._save_prompt = page.locator("[data-save-current-prompt]")
        self._load_prompt = page.locator("[data-load-user-prompt-template]")
        self._name_modal = page.locator("#save-user-prompt-template-modal")
        self._name = page.locator("#UserPromptTemplateName")
        self._name_submit = page.locator("[data-save-user-prompt-template-submit]")
        self._name_error = page.locator("[data-user-prompt-template-validation]")
        self._saved_prompts = page.locator("[data-user-prompt-template-row]")

    # Template settings

    def open(self, query: str = "") -> int:
        return self.open_path(f"{self._edit_path}{query}")

    def fill(self, name: str, value: str) -> None:
        self._fields[name].fill(value)

    def fill_title_beyond_limit(self, value: str) -> None:
        self._fields["Title"].evaluate("element => element.removeAttribute('maxlength')")
        self._fields["Title"].fill(value)

    def value(self, name: str) -> str:
        return self._fields[name].input_value()

    def choose_initiator(self, name: str) -> None:
        self._initiator.select_option(label=name)

    def initiator(self) -> str:
        return self._initiator.locator("option:checked").inner_text().strip()

    def save(self) -> None:
        self._save.click()
        self._page.wait_for_load_state("networkidle")

    def cancel(self) -> None:
        self._cancel.click()
        self._page.wait_for_load_state("networkidle")

    def delete(self) -> None:
        self._delete.click()

    def errors(self) -> list[str]:
        return self._visible_texts(self._errors)

    def tabs(self) -> list[str]:
        return [text.strip() for text in self._tabs.all_inner_texts()]

    def is_template_tab_open(self) -> bool:
        return self._fields["Title"].is_visible()

    def snapshot(self) -> dict[str, str]:
        return {name: self.value(name) for name in self._fields} | {
            "initiator": self.initiator(),
            "prompt": self.prompt(),
        }

    def restore(self, saved: dict[str, str]) -> None:
        self.open()
        if self.snapshot() == saved:
            return
        for name in self._fields:
            self.fill(name, saved[name])
        self.choose_initiator(saved["initiator"])
        self.write_prompt(saved["prompt"])
        self.save()

    # Branding

    def open_branding(self) -> None:
        self._tabs.filter(has_text="Branding").click()
        self._branding.wait_for()

    def branding_text(self) -> str:
        return " ".join(self._branding.inner_text().split())

    def enabled_branding_controls(self) -> int:
        return self._branding.locator("input:not([type=hidden]):enabled, button:enabled").count()

    # System prompt editor

    def prompt(self) -> str:
        return self._prompt.input_value()

    def is_prompt_editable(self) -> bool:
        return self._prompt.is_visible()

    def switch_view_edit(self) -> None:
        self._view_edit.click()

    def write_prompt(self, text: str) -> None:
        if not self.is_prompt_editable():
            self.switch_view_edit()
        self._prompt.fill(text)

    def editor_height(self) -> int:
        return round(self._preview.bounding_box()["height"])

    def toolbar(self) -> list[str]:
        buttons = self._toolbar_buttons.all()
        return [button.get_attribute("title") or "" for button in buttons if button.is_visible()]

    def preview_heading(self) -> str:
        return self._preview.locator("h1").inner_text().strip()

    def active_content_in_preview(self) -> list[str]:
        """Return tags and attributes in the preview that could run code."""
        return self._preview.evaluate(
            """root => [...root.querySelectorAll('*')].flatMap(element => [
                ...(['SCRIPT', 'IFRAME', 'OBJECT', 'EMBED'].includes(element.tagName) ? [element.tagName] : []),
                ...[...element.attributes]
                    .filter(a => a.name.startsWith('on') || /^\\s*javascript:/i.test(a.value))
                    .map(a => `${element.tagName} ${a.name}`)])"""
        )

    # System templates

    def system_templates(self) -> list[str]:
        return [text.strip() for text in self._system_templates.locator("option").all_inner_texts()]

    def choose_system_template(self, label: str) -> None:
        self._system_templates.select_option(label=label)

    # Saved prompts

    def _saved_prompt(self, name: str) -> Locator:
        return self._saved_prompts.filter(has=self._page.get_by_text(name, exact=True))

    def saved_prompts(self) -> list[str]:
        return [row.locator(".user-prompt-template-name").inner_text() for row in self._saved_prompts.all()]

    def is_load_enabled(self) -> bool:
        return self._load_prompt.is_enabled()

    def save_over_selected_prompt(self) -> None:
        """Click Save while a saved prompt is selected. The site then asks to replace it."""
        self._save_prompt.click()

    def start_saving_prompt(self) -> None:
        # The site ignores a close request while the window is still opening, so wait for its "shown" event.
        self._name_modal.evaluate(
            """modal => {
                window.nameFormShown = false;
                jQuery(modal).one('shown.bs.modal', () => { window.nameFormShown = true; });
            }"""
        )
        self._save_prompt.click()
        self._page.wait_for_function("window.nameFormShown")

    def submit_prompt_name(self, name: str) -> None:
        self._name.evaluate("element => element.removeAttribute('maxlength')")
        self._name.fill(name)
        self._name_submit.click()

    def prompt_name_error(self) -> str:
        self._name_error.filter(has_text=".").wait_for()
        return self._name_error.inner_text().strip()

    def wait_for_name_form_to_close(self) -> None:
        self._name_modal.wait_for(state="hidden")

    def load_saved_prompt(self, name: str) -> None:
        self._saved_prompt(name).locator(".user-prompt-template-name").click()
        self._load_prompt.click()

    def delete_saved_prompt(self, name: str) -> None:
        self._saved_prompt(name).locator("[data-delete-user-prompt-template]").click()

    def wait_until_prompt_is_deleted(self, name: str) -> None:
        self._saved_prompt(name).wait_for(state="detached")
