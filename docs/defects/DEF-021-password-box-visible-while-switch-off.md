# DEF-021: The password box of a new link stays visible while password protection is off

| Field | Value |
|---|---|
| Status | New |
| Severity (proposed) | 3, Medium: a field is shown when it should be hidden (test plan section 8.4) |
| Priority (proposed) | 4, Low Priority. Final priority is set at bug triage |
| Component | Portal, chat links, new link form |
| Environment | `https://platform-test.chatby.link` (test), Free plan |
| Found | December 22, 2026 |
| Reproduced | Again on December 22, 2026, at about 17:45 PST |
| Tools | Playwright 1.56.0, Chromium 141, 1920x1080 |
| Test case | TC-79 (AIQO26-696) |
| Reporter | Ray Graves |

## Summary

In the form for a new chat link, the password box should appear only when **Password protected** is on. It is always visible.

## Steps to reproduce

Precondition: signed in to the Portal, with an existing chat template.

1. Edit the chat template and open the **Links** tab.
2. Make sure that the **Password protected** switch is off.
3. Look at the form.

## Expected result

The password box is hidden while the switch is off, and shown while it is on.

Source: TC-79, step 3. `FIX-061-chat-link-password-switch/spec.md`, FR-004, says that the visibility behaviour must keep working when the switch changes.

## Actual result

The password box is visible while the switch is off.

## Evidence

Found by an automated check that is no longer in the project. It is kept in Git history: commit `2cdf63d`, `tests/ui/bdd/features/chatby_links.feature`, scenario **TC-79 Hide the password box while the password switch is off**.

```text
assert not True
 +  where True = is_password_box_shown()
```

## Impact

- A user may type a password without turning protection on, and wrongly believe that the link is protected.

## Suggested fix

Hide the box when the page loads and whenever the switch is off.

## Notes and limits

- `FB-006-chat-links/contracts/chat-links-mvc-contract.md` says only that the switch "enables password fields". If the box is meant to be greyed out instead of hidden, TC-79 should be corrected.
- Saving a link with a typed password while the switch is off was not checked. If the link is then unprotected without a warning, raise the priority.
