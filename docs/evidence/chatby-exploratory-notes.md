# ChatBy.Link exploratory testing notes

| Field | Value |
|---|---|
| Date | December 22, 2026 |
| Site | `https://platform-test.chatby.link` (test) |
| Account | One registered user on the Free plan |
| Browser | Chromium 141 through Playwright, 1366x850 and 390x844 (phone size) |
| Charter | Open every menu page as a new user would. Look for errors, confusing text, access problems and phone layout problems. |
| Limits | View only. Apart from signing in, no form was submitted and nothing was created, changed or deleted. |

## Summary

- All 11 menu pages opened with status 200, in 0.1 to 0.5 seconds.
- All 10 private pages checked while signed out redirected to the login page.
- No page was wider than the screen at phone size (5 pages checked).
- 8 observations need follow-up. None blocked viewing the site.

## Pages visited

| Area | Page | What was seen |
|---|---|---|
| Dashboard | `/` | Filters and analytics cards. Empty periods show a clear message. |
| Profile (FA-02) | `/Profile/Main` | Contact and mailing address fields, with a "same as mailing address" checkbox. The user's email is shown in the side menu. |
| Quick Setup (FA-03) | `/QuickSetup` | Intro message, 12 system templates and a message box. |
| Chat Templates (FA-04) | `/Chats` | 3 of 3 templates used. "New template" is disabled and a message explains why. |
| Chat Sessions | `/ChatSessions` | Filters and one old session. |
| Dialog Export | `/DialogExport` | All four export buttons are disabled on the Free plan, with a reason shown. |
| Contacts, Calendars | `/Contacts`, `/Calendars` | Clear empty-state messages. |
| Subscription | `/Billing/Plans` | Free, Pro and Business plans with limits. |
| Usage & Limits | `/Usage` | Limits match the Free plan on the Subscription page. |
| API Access | `/ApiAccess` | Existing keys are masked. |
| Public pages | Terms, Privacy, Register, Forgot password | All opened. |

The prompt editor (FA-05) and chat links (FA-06) were not explored. They are inside a template.

## Observations

Severity is a suggestion.

| # | Observation | Where | Severity |
|---|---|---|---|
| 1 | An unknown address returns 404 with a completely blank page: no message and no link home. | `/this-page-does-not-exist` | Low |
| 2 | Redirects to the login page use an `http://` address although the site is on HTTPS. Looks related to DEF-005. | All 10 private pages, signed out | Medium |
| 3 | The security headers `Strict-Transport-Security`, `Content-Security-Policy`, `X-Frame-Options` and `X-Content-Type-Options` were not in the response. | `/`, signed in | Medium |
| 4 | Email and password boxes have only placeholder text, with no label for screen readers. Pages set no language, and logos have no alternative text. | Login, Register, Forgot password; language and logos on every signed-in page | Medium |
| 5 | The live-update WebSocket connects and drops at once with a console error. The page then falls back to another method (SSE), which connects. | `/ChatSessions`, 3 of 3 visits | Low |
| 6 | Register and Forgot password say "By selecting Sign In, you agree...", but those pages have no Sign In button. | Register, Forgot password | Low |
| 7 | Awkward wording: "3 count", "1 threads", "1 dialogs match", "Monthly Sms Messages", and the internal-looking label "Free fallback". | Usage, Subscription, Dialog Export, Chat Templates | Low |
| 8 | On a phone, the round chat button covers part of the template list. | `/Chats` at 390x844 | Low |

## Questions for the team

1. The monthly period shows as "Nov 30, 4:00 PM - Dec 31, 3:59 PM" for a Los Angeles user. That is midnight UTC. Should it be shown as December 1 to 31?
2. Dialog Export has a PDF button, but the plans list only CSV, JSON and XLSX. Is PDF included?
3. Two API keys with the same name were created in the same minute. Should duplicate names be allowed?

## Ideas for the next session

1. Open a template and explore the prompt editor and chat links (FA-05, FA-06).
2. Try Quick Setup while the template limit is reached.
3. Save the profile with long names, wrong ZIP codes and empty fields.
4. Open a public chat link as a client, on a phone.
5. Use the keyboard only on the login page.
