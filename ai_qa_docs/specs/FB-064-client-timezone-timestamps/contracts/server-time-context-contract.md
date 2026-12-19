# Server Time Context Contract

## Scope

Applies to Portal date filters, Dialog Export download, ChatWebApp appointment interpretation and any controller/service that must convert browser local dates/times to UTC.

## Request fields

Common request-scoped fields:

```text
BrowserTimeZoneId=America/New_York
BrowserOffsetMinutes=240
```

Filter fields remain local date values:

```text
From=2026-07-08
To=2026-07-08
```

Server may accept optional client-calculated UTC bounds for diagnostics, but authoritative UTC bounds must be recomputed server-side.

## Validation

Server must:

- Treat timezone fields as untrusted input.
- Trim and validate `BrowserTimeZoneId`.
- Resolve timezone with `TimeZoneInfo.FindSystemTimeZoneById`.
- If direct resolution fails and runtime supports mapping, try IANA/Windows conversion.
- Reject or fallback safely when timezone cannot be resolved.
- Log invalid timezone id, page/action and sanitized user/session identifiers where already allowed.

Server must not:

- Persist browser timezone to DB/user profile/session.
- Trust submitted UTC bounds without recomputing.
- Use server `ToLocalTime()` to represent browser local time.

## Local date range conversion

For a filter `[FromLocalDate, ToLocalDate]` and valid browser timezone:

```text
FromUtcInclusive = ConvertLocalMidnightToUtc(FromLocalDate, BrowserTimeZoneId)
ToUtcExclusive = ConvertLocalMidnightToUtc(ToLocalDate + 1 day, BrowserTimeZoneId)
```

Rules:

- Compare `FromLocalDate` and `ToLocalDate` as local dates.
- Do not assume that `ToUtcExclusive - FromUtcInclusive` is a multiple of 24 hours.
- Query existing UTC columns with `[FromUtcInclusive, ToUtcExclusive)`.
- If timezone is invalid, keep UTC-safe behavior and surface a recoverable validation/fallback message.

## UTC DateTime normalization

When reading values from SQL `datetime2` UTC columns:

- If `DateTime.Kind == Unspecified`, normalize with `DateTime.SpecifyKind(value, DateTimeKind.Utc)` before serialization.
- If nullable, preserve null.
- Do not convert the instant during normalization.

## Service boundary

Planned helper services/types:

- `BrowserTimeContext`
- `BrowserTimeContextResolver`
- `UtcDateTimeNormalizer`
- `LocalDateRangeConverter`
- `LocalTimeFormatter` for server-generated export strings

These helpers should be small and testable; no global request middleware is required unless implementation finds broad duplication that justifies it.
