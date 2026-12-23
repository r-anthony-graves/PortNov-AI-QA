# DEF-018: The public calendar link starts with `http://localhost:64921`

| Field | Value |
|---|---|
| Status | New |
| Severity (proposed) | 2, High: the shared link cannot work for anyone else (test plan section 8.4) |
| Priority (proposed) | 2, Should Fix. Final priority is set at bug triage |
| Component | Portal, Calendars, Sync tab (public link) |
| Environment | `https://platform-test.chatby.link` (test), Free plan |
| Found | December 22, 2026 |
| Reproduced | Again on December 22, 2026, at about 17:45 PST |
| Tools | Playwright 1.56.0, Chromium 141, 1920x1080 |
| Test case | TC-54 (AIQO26-736) |
| Reporter | Ray Graves |

## Summary

The public link that the Portal creates for a calendar points to `localhost`. That address always means the reader's own computer, so the link does not work for other people.

## Steps to reproduce

Precondition: signed in to the Portal, with an active calendar.

1. Open the calendar's **Sync** tab.
2. Enter a public name, save it and generate the link.
3. Read the start of the link.

## Expected result

The link starts with the public address of the Portal: `https://platform-test.chatby.link/calendars/<name>?token=...`

Source: `FB-058-calendar-public-ics/spec.md`, FR-006: the link uses the configured `Server__BaseUrl`. TC-54, step 9.

## Actual result

The link starts with `http://localhost:64921/calendars/`.

## Evidence

Found by an automated check that is no longer in the project. It is kept in Git history: commit `2cdf63d`, `tests/ui/bdd/features/chatby_calendars.feature`, scenario **TC-54 Give a public link that works outside the server**.

```text
AssertionError: assert 'http://localhost:64921' == 'https://platform-test.chatby.link'
```

## Impact

- Sharing a calendar does not work with the link as given.
- The full link is shown only once, so users must notice the problem at that moment.

## Suggested fix

Set `Server__BaseUrl` to the public HTTPS address on the test site, and check the value for production. Consider refusing to create links while it is `localhost`.

## Notes and limits

- Workaround: the feed opens signed out when the start of the link is replaced with the Portal's address. A normal user is unlikely to know this.
- DEF-009 may have a related cause, because it depends on the same setting name in the chat site.
- Whether production has the same setting is not known.
- The access token is left out of this report on purpose.
