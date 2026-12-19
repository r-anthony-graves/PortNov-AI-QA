# Dialog Export Package Contract

## Scope

Applies to Dialog Export preview and downloaded CSV/XLSX/JSON/PDF packages.

## Request context

Download request includes request-scoped browser timezone fields:

```text
BrowserTimeZoneId
BrowserOffsetMinutes
```

The timezone is used only for the current export generation.

## Package metadata

Add local timezone metadata to export package model:

```json
{
  "generatedUtc": "2026-07-08T19:30:00Z",
  "localTimeZoneId": "America/New_York",
  "localColumnsEnabled": true
}
```

If timezone is unavailable/invalid:

```json
{
  "localTimeZoneId": null,
  "localColumnsEnabled": false
}
```

## Columns/properties

UTC fields remain unchanged:

- `StartedUtc`
- `LastActivityUtc`
- `CompletedUtc`
- `CreatedUtc`
- `UploadedUtc`
- `GeneratedUtc`

Add local fields next to UTC equivalents where applicable:

- `StartedLocal`
- `LastActivityLocal`
- `CompletedLocal`
- `CreatedLocal`
- `UploadedLocal`
- `GeneratedLocal`

Each local value uses the canonical format:

```text
Jul 8, 2026, 3:30 PM EDT (UTC-04:00)
```

CSV/XLSX:

- Add local columns next to UTC columns in `Sessions`, `Messages` and `Attachments`.
- Preserve formula neutralization for all string cells.

JSON:

- Add local properties without removing existing UTC properties.
- Keep UTC values as UTC instants.

PDF:

- Show generated UTC and generated local when local columns are enabled.
- For sessions/messages, show UTC and local values in a readable audit-friendly layout.

## Fallback behavior

- Export must not fail solely because browser timezone is missing.
- UTC columns remain populated.
- Local columns are empty or metadata marks `localColumnsEnabled=false`.
- A warning/fallback event is logged.

## Webhooks

Webhook payloads are out of scope for local export fields and remain UTC-only.
