# Contract: Calendar Public Link Management

## Owner Context

All management endpoints are authenticated and owner-scoped. Every action must verify:

- current Identity user id equals `Calendar.OwnerUserId`;
- route `id` is the calendar id;
- calendar exists and is not archived for changes that create/update active publication;
- POST actions use antiforgery validation.

## View Placement

Existing page:

```http
GET /Calendars/{id}?tab=settings
```

The Settings tab renders a `Public Link` `ibox` in `Portal/Views/Calendars/_CalendarSettingsTab.cshtml`.

## Form Fields

| Field | Type | Required | Rules |
|-------|------|----------|-------|
| `PublicName` | text | yes for publication | max 160, lowercase URL-safe letters/digits/hyphen, no spaces |
| `SharingPeriodDays` | select | yes | values `30`, `60`, `90`, default `30` |
| `IncludeNotesInIcs` | checkbox | no | default false |

Read-only display:
- current state: not configured / configured without token / active / disabled;
- safe token metadata: generated timestamp and masked token state;
- `GeneratedPublicUrl` only immediately after generate/regenerate.

## Actions

### Save Public Link Settings

```http
POST /Calendars/{id}/PublicLink
```

Behavior:
- validates owner/calendar and form fields;
- creates or updates `CalendarPublicLink` row;
- does not generate a new token;
- redirects to `/Calendars/{id}?tab=settings`;
- uses shared notification stack for success/error.

Failure examples:
- invalid slug -> field-level validation and error notification;
- duplicate active slug for same owner -> validation error;
- archived calendar -> error notification;
- invalid `Server__BaseUrl` does not block saving metadata, but UI must show that link generation/copy is unavailable until config is fixed.

### Generate Token

```http
POST /Calendars/{id}/PublicLink/Generate
```

Behavior:
- validates owner/calendar, public name, sharing period, notes flag and `Server__BaseUrl`;
- creates or updates settings;
- generates a new token and stores only lookup/hash;
- sets `IsActive = true`, `TokenGeneratedUtc`, clears `DisabledUtc`;
- returns the Settings view response with transient `GeneratedPublicUrl`;
- does not store full URL/token in TempData, DB, logs or browser storage.

For a publication that already has a token, UI labels the same action as `Regenerate token` and must use shared confirmation dialog because existing external subscriptions break.

### Disable Public Link

```http
POST /Calendars/{id}/PublicLink/Disable
```

Behavior:
- validates owner/calendar;
- sets `IsActive = false` and `DisabledUtc`;
- old public URL stops returning ICS;
- redirects to `/Calendars/{id}?tab=settings`;
- uses shared confirmation dialog and notification stack.

### Copy Link

Client-side only. The copy button is enabled only when `GeneratedPublicUrl` is present in the current response. After reload the copyable URL is not available; owner must regenerate token to get a new copyable URL.

## UI States

- **No settings**: empty public name, `SharingPeriodDays = 30`, `IncludeNotesInIcs = false`, no token.
- **Configured without token**: settings saved, no anonymous access, generate button available if `Server__BaseUrl` valid.
- **Active after generate/regenerate**: full URL visible and copyable only in current response; state metadata shows generated timestamp.
- **Active after reload**: public name/period/notes visible, token/link masked, regenerate available.
- **Disabled**: settings may remain visible, no anonymous access, generate available to create a new token.
- **Configuration error**: missing/invalid `Server__BaseUrl` shows actionable error; generate/copy unavailable.

## Notifications and Confirmation

- Success/error messages use `TempData["StatusMessage"]` / `TempData["ErrorMessage"]` or equivalent existing notification stack behavior.
- `Regenerate token` confirmation:
  - title: `Regenerate public link`
  - message: external subscriptions using the previous link will stop working.
- `Disable public link` confirmation:
  - title: `Disable public link`
  - message: external applications will no longer be able to read this calendar.

Native `alert`/`confirm` must not be used.
