# DEF-015: A calendar without any weekday is saved as Monday to Friday

| Field | Value |
|---|---|
| Status | New |
| Severity (proposed) | 3, Medium: the user's input is replaced without a message; it can be corrected in Settings (test plan section 8.4) |
| Priority (proposed) | 2, Should Fix. Final priority is set at bug triage |
| Component | Portal, Calendars |
| Environment | `https://platform-test.chatby.link` (test), Free plan |
| Found | December 22, 2026 |
| Reproduced | Again on December 22, 2026, at about 17:45 PST |
| Tools | Playwright 1.56.0, Chromium 141, 1920x1080 |
| Test case | TC-52 (AIQO26-734) |
| Reporter | Ray Graves |

## Summary

When no weekday is ticked, the Portal should show an error. It creates the calendar and sets Monday to Friday without telling the user.

## Steps to reproduce

Precondition: signed in to the Portal.

1. Open **Calendars** and create a calendar.
2. Enter a name and clear all weekdays.
3. Save the calendar.
4. Open its **Settings** tab.

## Expected result

An error says that at least one weekday is needed. The calendar is not saved, and the entered values are kept.

Source: `FB-047-calendar-chat-booking/contracts/calendar-ui.md`, Validation: "at least one weekday selected". TC-52, step 3.

## Actual result

The calendar is created. Its settings show Monday to Friday. The form data was checked, and no weekday was sent.

## Evidence

Found by an automated check that is no longer in the project. It is kept in Git history: commit `2cdf63d`, `tests/ui/bdd/features/chatby_calendars.feature`, scenario **TC-52 Refuse a calendar without any weekday**.

```text
AssertionError: assert 'QA BDD no weekdays' not in ['QA BDD no weekdays']
```

## Impact

- Clients can book days that the owner never chose.

## Suggested fix

Do not replace an empty weekday list with the default on save. Return a validation error.

## Notes and limits

- Checked for a new calendar only. Clearing the weekdays of an existing calendar was not checked.
- The test archives the calendar afterwards.
