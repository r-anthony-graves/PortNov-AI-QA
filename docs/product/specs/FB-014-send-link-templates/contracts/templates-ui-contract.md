# UI Contract: Templates Page

## Navigation

- Sidebar item: `Templates`.
- Controller: `LinkMessageTemplatesController`.
- Authorized only; unauthenticated users redirect through Identity login.
- Breadcrumb: `Templates`.

## Routes

| Method | Route | Purpose |
|---|---|---|
| GET | `/Templates` | List current user's email and SMS templates plus system fallback defaults |
| GET | `/Templates/Create?transport=Email|Sms` | Create form for selected transport |
| POST | `/Templates/Create` | Save new template |
| GET | `/Templates/Edit/{id:guid}` | Edit owned user template |
| POST | `/Templates/Edit/{id:guid}` | Save owned user template |
| POST | `/Templates/{id:guid}/SetDefault` | Set owned template as default for its transport |
| POST | `/Templates/{id:guid}/Delete` | Delete owned non-default template |

All POST routes require antiforgery validation and owner check.

## List UI

Use `wrapper wrapper-content`, `ibox`, Bootstrap `table table-striped table-responsive`, Font Awesome action icons.

Columns:

- Name.
- Transport.
- Default badge.
- Updated timestamp.
- Actions: edit, set default, delete.

System fallback templates are visible as fallback/default context but not editable by regular users.

## Form Fields

Shared fields:

- `Transport`: hidden or read-only segmented/tabs-style selector on create; not changed after create.
- `Name`: required text input, max 160.
- `IsDefault`: checkbox or action button, only for user templates.

Email fields:

- `Subject`: required text input, max 200.
- `Body`: required textarea for HTML, contains `{{link_url}}`.

SMS fields:

- `Body`: required textarea for plain text, contains `{{link_url}}`.
- No subject field.

## Validation

- Missing required fields show inline errors.
- Missing `{{link_url}}` blocks save.
- Email body is sanitized on save; saved value and later preview use sanitized HTML.
- SMS body rejects HTML-only assumptions and is plain text.
- User cannot edit/delete templates owned by another user.

## Default/Delete Behavior

- `SetDefault` atomically clears previous user default for the same `(OwnerUserId, Transport)` and marks selected template default.
- Deleting current user default is blocked until another user default for the same transport is assigned.
- If user has no user default, send modal uses system fallback default.

## Notifications and Confirmation

- Successful create/edit/default/delete uses standard notification stack.
- Delete uses shared Portal confirmation dialog, not native confirm.
- Blocked default delete shows user-facing warning/error notification and keeps user on Templates page.
