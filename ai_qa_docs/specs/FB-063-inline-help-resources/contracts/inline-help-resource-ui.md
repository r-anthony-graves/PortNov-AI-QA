# Contract: resource-backed inline help UI

## The Domain

The contract describes user behavior inline help buttons on `Chat Templates -> Create -> Template` and `Chat Templates -> Edit -> Template`.

## Resource value

For each clue:

1. Canonical `HelpKey` is used.
2. `TextResourceKey = HelpKey + ".HelpText"` is under construction.
3. `TextResourceKey` is permitted through `IStringLocalizer<InlineHelpResources>`.
4. The button is rendered only if the localized value is found and not empty.

## Canon keys

| UI target | Canonical `HelpKey` | Resource key |
|-----------|----------------------|--------------|
| Title | `ChatTemplate.Title` | `ChatTemplate.Title.HelpText` |
| Dialog initiator | `ChatTemplate.DialogInitiator` | `ChatTemplate.DialogInitiator.HelpText` |
| System Prompt | `ChatTemplate.SystemPrompt` | `ChatTemplate.SystemPrompt.HelpText` |
| System Templates | `ChatTemplate.SystemTemplates` | `ChatTemplate.SystemTemplates.HelpText` |
| User Templates | `ChatTemplate.UserTemplates` | `ChatTemplate.UserTemplates.HelpText` |

## Contract of markup

When help text is available, `_InlineHelpButton.cshtml` must render a button with the same behavioral contract:

```html
<button type="button"
        class="btn btn-primary btn-circle inline-help-button"
        aria-label="Help for {ElementLabel}"
        data-toggle="popover"
        data-placement="{Placement}"
        data-container="body"
        data-content="{LocalizedHelpText}"
        data-inline-help-button
        data-inline-help-key="{HelpKey}"
        data-inline-help-text="{LocalizedHelpText}">
    <i class="fa fa-question" aria-hidden="true"></i>
</button>
```

The order of attributes is not part of the contract.

## Behavior with missing resource

The button must not render if any condition is met:

- model/definition is equal to `null`.
- `HelpKey` is empty;
- Localized value equals `null`, empty or whitespace after trim.
- localizer informs `ResourceNotFound`;
- Localized value is equal to `TextResourceKey`.

In these cases:

- There is no empty placeholder in the label row.
- The resource key does not appear in visible text, `data-content`, `data-inline-help-text` or popover body.
- The other buttons with valid resources continue to render.

## Plain text and security

- Help text is plain text only.
- Razor should have encode attribute values.
- Bootstrap popover must retain `html: false`.
- HTML/Markdown-like resource values are displayed literally, without execution or markup rendering.

## Interaction behaviour

Existing JavaScript behavior is saved in `Portal/wwwroot/js/chat-template-editor.js`:

- Click opens popover;
- Opening one popover closes the rest of the inline help popovers
- Click outside closes open popovers.
- Escape is closing open popovers.
- Keyboard activation works like a normal button.
- placement by default `top`.

## UI parity

Migration should preserve:

- Location of buttons next to the same labels in Create and Edit flows
- `btn btn-primary btn-circle` and `fa fa-question`;
- `.inline-help-label-row`, `.inline-help-button`, `.inline-help-popover` styling;
- No overlap and horizontal overflow on desktop/mobile viewport.

## Expectations of tests

UI tests in `Portal.UiTests/FB-063-inline-help-resources.cs` should check:

- five help buttons on Create Template without seed `dbo.InlineHelpItems`
- five help buttons on Edit Template without seed `dbo.InlineHelpItems`
- exact default English popover texts from resources;
- Literal display for HTML-like text if it is covered by a backend or focused UI test
- Form values do not change after opening/closing popovers.
- Test does not create schema or upsert-it rows for `dbo.InlineHelpItems`.
