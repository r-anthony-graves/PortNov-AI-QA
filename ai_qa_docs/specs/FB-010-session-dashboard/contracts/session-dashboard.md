# Contracts: Session Dashboard

## GET `/ChatSessions`

Purpose: show current user's session dashboard list.

Query parameters:

- `status`: optional combined UI-status filter: `active`, `completed`, `blocked`, `abandoned`, `needs-attention`
- `chatTemplateId`: optional Guid filter scoped to current user
- `dateFrom`: optional local date
- `dateTo`: optional local date
- `page`: optional positive integer
- `pageSize`: optional bounded integer

Behavior:

- Requires authenticated Portal user.
- Filters by current Identity user id on every query.
- Sorts by `LastActivityUtc` descending by default.
- Renders `Views/ChatSessions/Index.cshtml`.
- Shows default empty state when user has no sessions.
- Shows filtered empty state and "Clear filters" action when filters return no rows.
- Does not expose transcript body in list rows.
- Uses anonymous `Session #<short-id>` labels in list rows.
- Does not include state-changing forms.

UI contract:

- One `ibox` for filters and list content, or two visually light `ibox` blocks if existing page rhythm reads better.
- Filters remain visible but compact: status select, template select, date range, Apply, Clear.
- Row actions: one primary open/details action with Font Awesome icon and accessible text.
- No tabs, no advanced drawer, no bulk action toolbar.

## GET `/ChatSessions/{sessionId:guid}`

Purpose: show read-only details for one owned session.

Route parameters:

- `sessionId`: Guid

Behavior:

- Requires authenticated Portal user.
- Loads session only when `OwnerUserId` equals current Identity user id.
- Returns `NotFound` for missing or unowned session without revealing ownership.
- Renders `Views/ChatSessions/Details.cshtml`.
- Shows session summary, collected fields, transcript and attachment references.
- Transcript is read-only and ordered by `SequenceNumber` then `CreatedUtc`.
- Attachment download links reuse the existing owner-only `ChatSessionAttachmentsController` route.

UI contract:

- Header area: back to Sessions, status badge, template/link label, started/last activity.
- Main content: transcript as the largest reading area.
- Side/secondary content: collected fields and attachments as compact summaries.
- On mobile, sections stack vertically; controls must not overlap transcript text.
- No edit/delete/manual message/operator controls.

## Authorization Contract

- Anonymous users are challenged by ASP.NET Core Identity.
- Authenticated non-owner access returns `NotFound`.
- Admin cross-tenant dashboard is out of scope.

## Error And Notification Contract

- Recoverable load errors may use `TempData["ErrorMessage"]` or `window.Portal.notify({ type: "error" })` through the shared notification stack.
- Empty states are rendered in page content and are not notifications.
- Logs include user id/session id where safe, but never transcript body, raw collected field values with PII, passwords, tokens or attachment content.

## UI Test Contract

Feature-specific tests live in `Portal.UiTests/FB-010-session-dashboard.cs` and use `UiBrowserLauncher`.

Required scenarios:

- sidebar navigation renders `Sessions` and opens `/ChatSessions`
- list happy path renders seeded sessions for current user
- filters UI-status/template/date narrow results and survive refresh
- empty state for no sessions and filtered zero result
- detail view renders transcript, collected fields and attachment reference
- direct URL for another user's session does not reveal data
- desktop and mobile screenshots/checks have no obvious text/control overlap
