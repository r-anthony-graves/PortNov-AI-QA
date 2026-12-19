# Contract: navbar-minimalize

## Control

- Selector: `.navbar-minimalize`
- Icon selector: `.navbar-minimalize i.fa`

## Expanded sidebar

- `body` does not have `mini-navbar`.
- `.navbar-minimalize i` has `fa` and `fa-toggle-left`.
- Click action hides labels/collapses sidebar.
- After click, `localStorage["collapse_menu"]` is `on`.

## Collapsed sidebar

- `body` has `mini-navbar`.
- `.navbar-minimalize i` has `fa` and `fa-toggle-right`.
- Click action shows labels/expands sidebar.
- After click, `localStorage["collapse_menu"]` is `off`.

## Navigation persistence

When `localStorage["collapse_menu"]` is `on`, the next desktop Portal page load applies `body.mini-navbar` and renders `fa-toggle-right` before user interaction.

## Failure mode

If browser localStorage access throws or is unavailable, the click still toggles the current page menu and updates the icon from current `body.mini-navbar`; persistence is skipped.
