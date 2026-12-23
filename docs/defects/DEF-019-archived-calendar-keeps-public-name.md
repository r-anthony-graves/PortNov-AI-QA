# DEF-019: The public name of an archived calendar cannot be used again

| Field | Value |
|---|---|
| Status | New |
| Severity (proposed) | 3, Medium: incorrect behaviour; another name can be chosen (test plan section 8.4) |
| Priority (proposed) | 3, Fix When Have Time. Final priority is set at bug triage |
| Component | Portal, Calendars, Sync tab (public link) |
| Environment | `https://platform-test.chatby.link` (test), Free plan |
| Found | December 22, 2026 |
| Reproduced | Again on December 22, 2026, at about 17:45 PST |
| Tools | Playwright 1.56.0, Chromium 141, 1920x1080 |
| Test case | TC-54 (AIQO26-736) |
| Reporter | Ray Graves |

## Summary

After a shared calendar is archived, its public name stays taken. A new calendar of the same owner cannot use it.

## Steps to reproduce

Precondition: signed in to the Portal.

1. Create a calendar and share it with a public name, for example `qa-reuse`.
2. Archive the calendar.
3. Create a second calendar.
4. Open its **Sync** tab and save the same public name.

## Expected result

The name is accepted: "Public link settings saved."

Source: `FB-058-calendar-public-ics/spec.md`, FR-003a: the name is unique "among active public links", and the edge case that an archived calendar's public link "is disabled or no longer returns events".

## Actual result

The name is refused: "This public calendar name is already used by another active public link."

## Evidence

Found by an automated check that is no longer in the project. It is kept in Git history: commit `2cdf63d`, `tests/ui/bdd/features/chatby_calendars.feature`, scenario **TC-54 Use the public name of an archived calendar again**.

```text
AssertionError: assert 'This public ... public link.' == 'Public link settings saved.'
  - Public link settings saved.
  + This public calendar name is already used by another active public link.
```

## Impact

- An owner who replaces a calendar must give clients a new address.
- The message is confusing, because no active calendar with that name is in the list.

## Suggested fix

Switch off the public link when its calendar is archived, or leave archived calendars out of the uniqueness check.

## Notes and limits

- The requirements do not say directly that archiving frees the name. The expected result is read from the two rules above, so the team should confirm it.
- The link of the archived calendar was not opened, so it is not known whether it still returns events.
