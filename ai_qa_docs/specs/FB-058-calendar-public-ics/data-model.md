# Data Model: Public ICS link for Calendars

## Existing Entity: Calendar

**Source**: `Portal.Models.Calendars.Calendar`, SQL table `dbo.Calendars`.

**New relationship**:
- `Calendar.PublicLink` or `Calendar.PublicLinks`: one current publication settings row per calendar.
- FK from `CalendarPublicLinks.CalendarId` to `Calendars.Id`, `ON DELETE NO ACTION`.

**Rules**:
- Public link management is allowed only when `Calendar.OwnerUserId` equals current user and calendar is not archived.
- Anonymous ICS export includes events only when the linked calendar is active.

## Existing Entity: CalendarEvent

**Source**: `Portal.Models.Calendars.CalendarEvent`, SQL table `dbo.CalendarEvents`.

**Feed projection fields**:
- `Id` -> VEVENT `UID`
- `Title` -> VEVENT `SUMMARY`
- `Notes` -> VEVENT `DESCRIPTION` only when `CalendarPublicLink.IncludeNotesInIcs = true`
- `StartUtc`, `EndUtc` -> `DTSTART`, `DTEND` in UTC
- `LocalDate`, `Calendar.TimeZoneId` -> sharing window calculation
- `Status` -> only `Active` events exported for MVP

**Rules**:
- Filter by `CalendarId`, `OwnerUserId`, `Status = Active`, and local date window.
- Never include other owners/calendars, archived calendars, canceled events, chat transcript, raw structured JSON or debug data.

## New Entity: CalendarPublicLink

**Appointment**: per-calendar publication settings and token verifier for anonymous read-only ICS feed.

**SQL table**: `dbo.CalendarPublicLinks`

| Field | Type | Required | Notes |
|-------|------|----------|-------|
| `Id` | `uniqueidentifier` | yes | PK, default `newid()` |
| `CalendarId` | `uniqueidentifier` | yes | FK to `dbo.Calendars` |
| `OwnerUserId` | `nvarchar(450)` | yes | FK to `dbo.AspNetUsers`; duplicated for owner-scoped uniqueness and query safety |
| `PublicName` | `nvarchar(160)` | yes | Owner-entered slug after trim/lowercase normalization |
| `PublicNameNormalized` | `nvarchar(160)` | yes | Lowercase canonical slug used for route matching |
| `SharingPeriodDays` | `int` | yes | Allowed values `30`, `60`, `90`; default `30` |
| `IncludeNotesInIcs` | `bit` | yes | Default `0` |
| `TokenLookupKey` | `nvarchar(80)` | nullable | Non-secret token lookup/verifier segment, regenerated with token |
| `TokenHash` | `nvarchar(128)` | nullable | Hash of secret token segment; plaintext token never persisted |
| `TokenHashAlgorithm` | `nvarchar(30)` | yes | Default `SHA256` or agreed current value |
| `IsActive` | `bit` | yes | True only when publication has valid token and is not disabled |
| `CreatedUtc` | `datetime2(7)` | yes | Default `sysutcdatetime()` |
| `UpdatedUtc` | `datetime2(7)` | yes | Updated on any setting/token lifecycle change |
| `TokenGeneratedUtc` | `datetime2(7)` | nullable | Set on generate/regenerate |
| `DisabledUtc` | `datetime2(7)` | nullable | Set when disabled; cleared when re-enabled by generate/regenerate |
| `RowVersion` | `rowversion` | yes | Optimistic concurrency |

**Indexes and constraints**:
- `PK_CalendarPublicLinks` on `Id`.
- `UX_CalendarPublicLinks_CalendarId` on `CalendarId` to keep one current publication settings row per calendar.
- `UX_CalendarPublicLinks_Owner_PublicNameNormalized_Active` on `(OwnerUserId, PublicNameNormalized)` filtered by `[IsActive] = 1`.
- `UX_CalendarPublicLinks_TokenLookupKey_Active` on `TokenLookupKey` filtered by `[IsActive] = 1 AND [TokenLookupKey] IS NOT NULL`.
- `IX_CalendarPublicLinks_Owner_Calendar` on `(OwnerUserId, CalendarId)`.
- `CK_CalendarPublicLinks_SharingPeriodDays` allows only `30`, `60`, `90`.
- `CK_CalendarPublicLinks_PublicName_NotBlank` ensures trimmed public name is not empty.
- `CK_CalendarPublicLinks_PublicNameNormalized_NotBlank` ensures normalized name is not empty.
- `CK_CalendarPublicLinks_ActiveRequiresToken` ensures active rows have both `TokenLookupKey` and `TokenHash`.

**Validation rules**:
- `PublicName` is trimmed, lowercased and must match `^[a-z0-9]+(?:-[a-z0-9]+)*$`.
- Spaces, underscores, uppercase-only variants and leading/trailing hyphens are rejected with field-level validation.
- `PublicNameNormalized` comparison is case-insensitive by normalization; same owner cannot have two active public links with the same normalized name.
- Same normalized name is allowed for different owners.
- `SharingPeriodDays` must be exactly one of `30`, `60`, `90`.
- `IncludeNotesInIcs` defaults false for new row.
- `Server__BaseUrl` is not stored here; it is runtime config used to compose one-time public URL.

**State transitions**:
- `NotConfigured`: no row exists for calendar.
- `ConfiguredWithoutToken`: row exists with valid public name/settings but no active token; no anonymous access.
- `Active`: row has valid token lookup/hash and `IsActive = true`; anonymous ICS can be read with matching slug+token.
- `Regenerated`: same row remains active; `TokenLookupKey`, `TokenHash`, `TokenGeneratedUtc`, `UpdatedUtc` change; old token fails immediately.
- `Disabled`: `IsActive = false`, `DisabledUtc` set; token lookup no longer authorizes feed. Row may remain for UI state and future re-enable.
- `ArchivedCalendar`: management blocks generate/save, and feed lookup rejects even if row remains active until implementation disables it.

## View Model: CalendarPublicLinkViewModel

**Placement**: property on `CalendarDetailsViewModel` or nested inside `CalendarSettingsViewModel`, hydrated by `CalendarSettingsService`.

| Field | Purpose |
|-------|---------|
| `CalendarId` | Form route binding |
| `PublicName` | Editable slug field |
| `SharingPeriodDays` | Select with `30`, `60`, `90` |
| `IncludeNotesInIcs` | Checkbox, default false |
| `IsActive` | Current publication state |
| `HasToken` | Drives masked state and regenerate label |
| `TokenGeneratedUtc` | Safe display "generated at" metadata |
| `DisabledUtc` | Safe disabled metadata |
| `GeneratedPublicUrl` | Transient one-time value only in generate/regenerate response |
| `CanGenerateLink` | False when calendar archived or `Server__BaseUrl` invalid |
| `ServerBaseUrlError` | Actionable configuration message without secrets |

**UI behavior**:
- `Save public link` stores slug/period/include-notes settings.
- `Generate token` on a new or inactive publication stores settings and returns `GeneratedPublicUrl` in the current response.
- `Regenerate token` stores settings, rotates token and returns new `GeneratedPublicUrl`; shared confirmation required.
- `Disable public link` marks inactive; shared confirmation required.
- After reload, `GeneratedPublicUrl` is empty; UI shows masked token/link state and regenerate action.

## Service Contracts

### CalendarPublicLinkService

Responsibilities:
- Normalize and validate public name.
- Validate and normalize `Server__BaseUrl`.
- Save publication settings with owner/calendar authorization.
- Generate/regenerate token with cryptographic randomness.
- Store only lookup/hash; verify token using constant-time comparison where practical.
- Build one-time public URL `[Server__BaseUrl]/calendars/[PublicNameNormalized]?token={token}`.
- Resolve anonymous feed request by route slug + token without leaking existence.
- Query active events within sharing period and serialize ICS.
- Log safe business events and reason-coded rejections without token/full URL/notes.

### CalendarIcsSerializer

Responsibilities:
- Emit valid `VCALENDAR`/`VEVENT` text with CRLF line endings.
- Escape `\`, `;`, `,`, newline in text fields.
- Fold long lines according to RFC5545 so generated feeds remain compatible with Microsoft Outlook, Apple Calendar/Mac Calendar and other standards-compliant calendar clients.
- Use UTC date-time values with `Z`.
- Include `DESCRIPTION` only when notes export is enabled.

## Data Migration / Backfill

- No backfill required.
- Existing calendars start with no `CalendarPublicLink`.
- Schema diff is additive: new table, constraints, indexes and EF mapping.
- No existing `Calendars`, `CalendarEvents`, `CalendarExcludedDates` data should be deleted or modified by schema change.
