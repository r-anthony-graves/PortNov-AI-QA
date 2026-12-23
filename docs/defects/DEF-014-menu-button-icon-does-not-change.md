# DEF-014: The menu button icon does not show whether the side menu is open

| Field | Value |
|---|---|
| Status | New |
| Severity (proposed) | 4, Minor: cosmetic; the button itself works (test plan section 8.4) |
| Priority (proposed) | 4, Low Priority. Final priority is set at bug triage |
| Component | Portal, top bar |
| Environment | `https://platform-test.chatby.link` (test), Free plan |
| Found | December 22, 2026 |
| Reproduced | Again on December 22, 2026, at about 17:45 PST |
| Tools | Playwright 1.56.0, Chromium 141, 1920x1080 |
| Test case | TC-42 (AIQO26-721) |
| Reporter | Ray Graves |

## Summary

The button that folds the side menu always has the same icon (`fa-bars`). It should change between a "hide" and a "show" icon.

## Steps to reproduce

Precondition: signed in to the Portal, on a desktop screen, with the side menu open.

1. Look at the icon of the menu button in the top bar.
2. Click the button, so that the menu folds.
3. Look at the icon again.

## Expected result

`fa-toggle-left` while the menu is open, and `fa-toggle-right` while it is folded.

Source: `FIX-008-navbar-minimalize-state/spec.md`, FR-004. TC-42, steps 5 and 6.

## Actual result

The icon is `fa-bars` in both states.

## Evidence

Found by an automated check that is no longer in the project. It is kept in Git history: commit `2cdf63d`, `tests/ui/bdd/features/chatby_layout.feature`, scenario **TC-42 Show on the menu button what it will do**.

```text
AssertionError: assert 'fa-toggle-left' in ['fa', 'fa-bars']
```

## Impact

- The button gives no hint about what it will do.

## Suggested fix

Restore the icon change described in FIX-008.

## Notes and limits

- If a later redesign chose `fa-bars` on purpose, update FIX-008 and TC-42 instead.
- The plan describes severity 4 as documentation errors or accepted cosmetic issues. Raise it to 3 if the team does not accept this as cosmetic.
