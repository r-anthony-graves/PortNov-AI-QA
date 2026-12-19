# Contract: Inline Help UI

> **DEPRECATED / superseded**: The visual pattern of circle question button/popover remains a useful historical reference, but the DB-backed text source below is outdated.
> Current contract: resource-backed `_InlineHelpButton.cshtml` via `IStringLocalizer<InlineHelpResources>`.
> Use `specs/inline-help.md` and `specs/FB-063-inline-help-resources/contracts/inline-help-resource-ui.md`.

## Scope

First FB-061 target:

- Page: `Chat Templates -> Template`
- Section: `Template settings`
- Element: `Title`
- Help key: `ChatTemplate.Title`

## Rendering Contract

Render the help button only when the active DB-backed help item is available.

Required button semantics:

```html
<button
  type="button"
  class="btn btn-primary btn-circle inline-help-button"
  aria-label="Help for Title"
  data-toggle="popover"
  data-placement="top"
  data-inline-help-key="ChatTemplate.Title"
  data-inline-help-text="...encoded plain text...">
  <i class="fa fa-question" aria-hidden="true"></i>
</button>
```

Implementation may adapt data attributes to the Bootstrap version already used by Portal, but must preserve the behavior and accessibility contract.

## Visual Contract

- Base reference: `UILib/buttons.html` -> `.btn-circle`.
- Size: 70% of the standard `.btn-circle` width and height.
- Shape: circular.
- Color: primary.
- Icon: Font Awesome question mark.
- No visible text label inside the button.
- Placement in the `Title` form group must not cause label/input/validation overlap on desktop or mobile.

## Popover Contract

- Trigger: click and keyboard activation with Enter/Space.
- Placement: top, matching `UILib/notifications.html` -> `Popover on top`.
- Styling: body visually matches `alert alert-info` from `UILib/notifications.html`.
- Text source: database `HelpText`.
- Text rendering: plain text only; HTML/Markdown-like content is encoded/displayed literally.
- Close behavior: repeated click, outside click or supported keyboard dismissal closes the popover without changing form values.
- Future multiple buttons: opening a help popover should not leave unreadable overlapping popovers.

## Failure Contract

- Missing inactive or unavailable catalog item: do not render the help button for that element.
- Popover JavaScript initialization failure: the form remains usable; no blocking modal/banner is shown.
- Database text changes should update the rendered popover after normal page reload without Razor/JS copy changes.
