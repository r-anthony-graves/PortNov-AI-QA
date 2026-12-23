# DEF-016: A calendar accepts an appointment longer than its working day

| Field | Value |
|---|---|
| Status | New |
| Severity (proposed) | 3, Medium: a required check is missing; it can be corrected in Settings (test plan section 8.4) |
| Priority (proposed) | 3, Fix When Have Time. Final priority is set at bug triage |
| Component | Portal, Calendars |
| Environment | `https://platform-test.chatby.link` (test), Free plan |
| Found | December 22, 2026 |
| Reproduced | Again on December 22, 2026, at about 17:45 PST |
| Tools | Playwright 1.56.0, Chromium 141, 1920x1080 |
| Test case | TC-52 (AIQO26-734) |
| Reporter | Ray Graves |

## Summary

A calendar open from 09:00 to 17:00 (8 hours) can be saved with an appointment duration of 600 minutes (10 hours).

## Steps to reproduce

Precondition: signed in to the Portal.

1. Open **Calendars** and create a calendar.
2. Enter a name and keep the hours 09:00 to 17:00.
3. Set **Duration** to `600`.
4. Save the calendar.

## Expected result

An error says that the duration does not fit in the working hours. The calendar is not saved.

Source: `FB-047-calendar-chat-booking/contracts/calendar-ui.md`, Validation: "appointment duration must fit inside interval". TC-52, step 3.

## Actual result

The calendar is created with no error.

## Evidence

Found by an automated check that is no longer in the project. It is kept in Git history: commit `2cdf63d`, `tests/ui/bdd/features/chatby_calendars.feature`, scenario **TC-52 Refuse an appointment that is longer than the working day**.

```text
AssertionError: assert 'QA BDD too long' not in ['QA BDD too long']
```

## Impact

- No appointment of that length fits in the working day, so the calendar should have no bookable times. The owner gets no warning.

## Suggested fix

On save, compare the duration with the time between start and end.

## Notes and limits

- Booking in such a calendar was not tried.
- Only 600 minutes was checked, not the exact limit of 480 and 481 minutes.
- The test archives the calendar afterwards.
