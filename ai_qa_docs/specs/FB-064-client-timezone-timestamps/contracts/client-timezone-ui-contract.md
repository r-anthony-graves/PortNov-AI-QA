# Client Timezone UI Contract

## Scope

Applies to Portal Razor views, Portal realtime updates, ChatWebApp initial transcript and ChatWebApp realtime appends.

## Timestamp DOM contract

Every user-facing timestamp that is not explicitly UTC/audit/webhook data must expose an unambiguous UTC machine value and be formatted by the local time renderer.

Recommended markup:

```html
<time class="js-local-time"
      datetime="2026-07-08T19:30:00Z"
      data-utc="2026-07-08T19:30:00Z">
    2026-07-08T19:30:00Z
</time>
```

Allowed variants:

- `datetime` may hold the UTC value when `data-utc` is absent.
- Container elements appended by SignalR may pass the UTC value directly to the renderer before insertion.
- Explicit UTC/audit fields may remain rendered as UTC, but labels must say `UTC`.

## Display format

Canonical output:

```text
Jul 8, 2026, 12:30 PM PDT (UTC-07:00)
```

Rules:

- Use browser timezone by default.
- Include date, time, short timezone name and numeric UTC offset.
- Use locale-stable English month/day format unless existing page localization requires a different locale.
- If browser timezone or `Intl` formatting fails, show explicit UTC fallback, not a shifted local-looking value.

## JavaScript API

Portal planned module: `Portal/wwwroot/js/portal-local-time.js`

ChatWebApp planned module: `ChatWebApp/wwwroot/js/chat-client-local-time.js`

Expected functions:

- `formatUtcInstant(utcValue, options?)`: returns local display string.
- `formatUtcInstantForZone(utcValue, timeZoneId, options?)`: returns display string for business/calendar timezone when needed.
- `formatUtcOffset(utcValue, timeZoneId?)`: returns normalized `UTC±HH:MM`.
- `renderAll(root?)`: formats all timestamps under `root`.
- `getBrowserTimeContext()`: returns `{ timeZoneId, offsetMinutes }`.
- `fillTimeContextFields(root?)`: fills hidden fields in filter/export/chat forms.

Realtime append contract:

- After constructing a new row/message/attachment, call the formatter before appending or call `renderAll(newElement)` after appending.
- Realtime must not use `toISOString().slice(...)` for user-facing values.
- Realtime must not use time-only formatting for required timestamp fields.

## Browser timezone fields

Forms that require server-side conversion include hidden fields:

```html
<input type="hidden" name="BrowserTimeZoneId" value="">
<input type="hidden" name="BrowserOffsetMinutes" value="">
```

Rules:

- Values are filled from `Intl.DateTimeFormat().resolvedOptions().timeZone` and `new Date().getTimezoneOffset()`.
- Server treats these values as untrusted.
- Forms must still submit local date inputs normally.

## Labels

- Local display columns must not include `UTC` in the column label.
- Explicit UTC columns must include `UTC`.
- Appointment confirmation labels use `Business time` for primary and `Your time` for visitor time only when displayed.
