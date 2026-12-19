# Research: Public ICS link for Calendars

## Solution: Store only token lookup/verifier and hash

**Decision**: full token is generated as a cryptographically random opaque value and is returned to the owner only in theresponse generate/regenerate. `CalendarPublicLinks` stores non-secret lookup/verifier and hash secret part; plaintext token and full URL are not storedDB, TempData, Serilog, debug output or analytics.

**Rationale**: A public ICS link gives anonymous read access, so the token is secret-equivalent. One-timedisplay saves UX "copy immediately" and reduces the risk of leakage through persistent storage.

**Alternatives considered**:
- Persist plaintext token: Rejected due to risk of disclosure of DB/log backup.
- Store full URL in TempData after redirect: Rejected because TempData can become a persistent transport for secret-equivalent value.
- Require user to copy token manually from DB/admin: Rejected as poor UX and owner self-service flow violation.

## Solution: owner-scoped active uniqueness for public name

**Decision**: `PublicNameNormalized` is stored in a lowercase URL-safe format; active unique constraint applies to `(OwnerUserId, PublicNameNormalized)`. Different.Owners may have the same slug because the token is tied to a particular publication.

Rationale: Owner sees their calendars as a personal namespace, and global uniqueness would create unnecessary conflicts.Because of simple names like `appointments`. Public endpoint always checks the token-bound publication and slug match.Cross-owner leakage is not required for routing.

**Alternatives considered**:
- Global unique slug: Rejected as an excessive restriction for multi-owner portal.
- CalendarId in URL: Rejected because the requirement requires `[calendar_name]` and GUID impairs usability.
- Allow duplicate active names for the same owner: Rejected because the owner cannot predictably understand/manage the URL.

## Solution: Public Link block inside existing Settings tab

**Decision: Add a third `ibox` block `Public Link` to `Portal/Views/Calendars/_CalendarSettingsTab.cshtml`, without a new tab, page or sidebar navigation.Bootstrap form controls, Font Awesome buttons, shared confirmation dialog and notification stack.

**Rationale**: the owner has explicitly specified the placement `Calendars -> Calendar -> Settings`; the local UI is already built as the `Settings` sequence and`Excluded dates` blocks. `UILib/form_basic.html` confirms form/ibox pattern, `UILib/buttons.html` action buttons, ZZXPH5ZZ/ZZXPH6ZZ save tab pattern,`UILib/notifications.html` result feedback.

**Alternatives considered**:
- New tab `Public Link`: Rejected because the user requested block in Settings and feature is a small configuration.
- Separate page: Rejected due to unnecessary navigation and deteriorating discoverability.
- Modal-only editor: Rejected because settings need persistent visible state and field validation.

## Lightweight ICS serializer in project

**Decision**: implement minimum serializer for ZZXPH0ZZ/ZZXPH1ZZ in `Portal/Services/Calendars`, with CRLF line endings, RFC5545 text escaping,RFC5545 line folding, UTC ZZXPH3ZZ/ZZXPH4ZZ, stable `UID`, `SUMMARY`, optional `DESCRIPTION`, `DTSTAMP`, `PRODID`, `VERSION`,`CALSCALE`, `METHOD:PUBLISH` and compatibility smoke for Microsoft Outlook and Apple Calendar/Mac Calendar.

**Rationale**: scope limited read-only export of existing single events without recurrence, alarms, attendees orprovider-specific sync. The new dependency is unnecessary and will complicate the supply/runtime surface. Tests should cover escaping, linefolding, period filtering, notes toggle, content type and common client compatibility.

**Alternatives considered**:
- Add Ical.Net or similar package: Rejected for this feature as extra dependency; can be revised at recurrence/attendees/timezone VTIMEZONE scope.
- Plain CSV/JSON feed: Rejected because the requirement requires ICS.
- Provider-specific Google Calendar API: clearly outside scope.

## Solution: `Server__BaseUrl` as required non-secret runtime config for link generation

**Decision**: add `Server__BaseUrl` to `Portal/.env.example` and `Util/.env.portal.example`. Service normalizes trailing slash and validates absoluteZZXPH3ZZ/missing/invalid. If the value of missing/invalid, Public Link block shows configuration error and generation/copy is disabled.

**Rationale**: external calendar needs stable public URL that may differ from request host behind proxy/compose. Config isnon-secret bootstrap value; it belongs in env examples. Don't fallback silently to current request, because it'sYou can create a localhost/private URL.

**Alternatives considered**:
- Use `Request.Scheme/Host`: Rejected due to reverse proxy/local URL risk.
- Store base URL per calendar in DB: rejected as business redundancy; server base URL is deployment config.
- Fail whole application startup when missing: rejected because feature can show actionable block error while rest of Portal remains usable.

## Solution: anonymous endpoint returns generic rejection

**Decision**: `GET /calendars/{calendar_name}?token=...` returns `text/calendar` only for valid active publication, matching slug, active calendar and valid token. Missing/invalid/stale/disabled token, archived calendar or slug mismatch returns generic `404 Not Found` without owner/calendar/event details.

**Rationale**: public endpoint must not reveal whether a slug, owner or calendar exists. Generic 404 fits route/resource semantics and avoids token oracle behavior.

**Alternatives considered**:
- `401/403`: rejected because it signals a protected resource exists.
- Detailed validation errors: rejected for anonymous caller.
- Redirect to login: rejected because valid ICS access intentionally does not require Portal login.

## Solution: notes export controlled by owner checkbox, default off

**Decision**: `IncludeNotesInIcs` defaults false. When true, `DESCRIPTION` may include owner-visible `CalendarEvent.Notes`; when false, notes are omitted or replaced with minimal non-PII text.

**Rationale**: notes can include client PII. Owner explicitly asked to fix Question 3 as option C; default off reduces accidental exposure.

**Alternatives considered**:
- Always include notes: rejected by privacy risk.
- Never include notes: Rejected because owner may need operational details in an external calendar.
- Include chat transcript/structured data: explicitly forbidden.

## Database project is the source of truth

**Decision**: add `Database/dbo/Tables/CalendarPublicLinks.sql` and include it in `Database.sqlproj`; update EF model and `ApplicationDbContext` in same feature; do not create EF migrations.

**Rationale**: constitution requires Database project/schema compare workflow for schema changes. The diff is additive, no backfill required.

**Alternatives considered**:
- EF Code First migration: prohibited by project constitution.
- Store settings in JSON/config file: violates business settings in DB rule.
- Add columns directly to `Calendars`: rejected because token/publication lifecycle is separate and may need dedicated indexes/constraints.
