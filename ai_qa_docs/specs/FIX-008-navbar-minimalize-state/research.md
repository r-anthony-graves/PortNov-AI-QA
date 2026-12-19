# Research: Navbar-minimalize status

## Root cause

`Portal/wwwroot/js/script.js` already restores collapsed sidebar state from:

`localStorage.getItem("collapse_menu") == "on"`

However, the `.navbar-minimalize` click handler only toggles `body.mini-navbar` and calls `SmoothlyMenu()`. It does not write the new state back to `localStorage`. After a sidebar link causes a full page navigation, the next page sees no saved `collapse_menu=on` value and renders the expanded sidebar with labels again.

## Decision

Use the existing localStorage key and update it from the shared topbar click handler:

- after click, if `body` has `mini-navbar`, set `collapse_menu` to `on`;
- otherwise set `collapse_menu` to `off`;
- keep click behavior fail-soft if localStorage is unavailable;
- update the button icon after page load and after click.

## Icon behavior

The user requested Font Awesome icons:

- `fa fa-toggle-left` for the action that hides labels;
- `fa fa-toggle-right` for the action that shows labels.

Therefore, expanded sidebar renders `fa-toggle-left`, and collapsed sidebar renders `fa-toggle-right`.

## Alternatives considered

- Server-side user preference: rejected because existing INSPINIA theme already stores sidebar preference in localStorage and no backend user-setting scope is needed.
- New localStorage key: rejected because `skin.config.js` already uses `collapse_menu`.
- CSS-only icon: rejected because it would not expose stable classes for UI regression and would duplicate state handling in CSS.
