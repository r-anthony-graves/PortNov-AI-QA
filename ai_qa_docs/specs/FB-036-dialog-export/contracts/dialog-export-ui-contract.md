# UI Contract: Dialog Export

## Routes

### `GET /DialogExport`

Renders the export page with filters and preview rows.

Query parameters:

| Name | Type | Required | Rules |
|------|------|----------|-------|
| `chatTemplateId` | GUID | No | Must belong to current user when provided |
| `status` | string | No | Existing dashboard UI status key/label mapping |
| `periodType` | string | No | `LastActivity` or `Completed`; default `LastActivity` |
| `from` | date | No | UTC calendar date, inclusive |
| `to` | date | No | UTC calendar date, inclusive whole day |
| `search` | string | No | Matches session label/id and transcript message text |
| `format` | string | No | `json`, `csv`, `xlsx`, `pdf`; default `json` |

Response states:

- `200 OK` with preview page for authenticated users.
- `Challenge` for anonymous users via `[Authorize]`.
- Empty state when no sessions match.
- Disabled/upgrade state when `DialogExport` capability is disabled.
- Inline validation and notification stack message for invalid date range or unsupported format.

## Download Action

### `POST /DialogExport/Download`

Generates a direct file download for all sessions matching current filters.

Form fields mirror `GET /DialogExport` filters and include antiforgery token.

Validation:

- current user must be authenticated;
- `DialogExport` capability must be enabled;
- filters must be valid;
- result set must not be empty;
- result set must be at most `DialogExport.MaxSessions` (100);
- all sessions must be owner-scoped to current user.

Responses:

- `FileResult` with correct content type and safe filename on success.
- Redirect back to `Index` with `TempData["WarningMessage"]` or `TempData["ErrorMessage"]` on validation, entitlement, empty, limit or generation failure.
- No raw transcript, collected JSON, search text or exception details appear in TempData.

## Page Layout

- Uses shared `_Layout`, `_Navigation`, `_TopNavbar`, `wrapper wrapper-content`, `ibox`, Bootstrap form/table classes and Font Awesome icons.
- Sidebar item label: `Dialog Export`.
- Sidebar placement: top-level next to `Conversations`/`Sessions`.
- No tabs.
- No native `alert`/`confirm`.
- Export action is a read-only download and does not require confirmation dialog.
- Notifications use shared Portal notification stack.

## Preview List

Columns:

- Session label
- Chat template
- Status
- Started UTC
- Last activity UTC
- Completed UTC
- Message count
- Collected data indicator/count
- Attachment count

Manual checkbox selection is not present in MVP.

## Accessibility/Layout Checks

- Desktop and mobile layouts must not overlap controls/text.
- Long template names/session labels/search values wrap safely.
- Keyboard users can focus filters, format selection and export action.
- Disabled entitlement state must be visually clear and not rely only on color.
