# Data Model: FB-047 Calendars and recording via AI chat

## Calendar

Owner-oriented calendar setting.

| Field. | Type | Rules |
|------|-----|---------|
| `Id` | `uniqueidentifier` | PK, default `NEWID()` |
| `OwnerUserId` | `nvarchar(450)` | FK `AspNetUsers.Id`, required |
| `Name` | `nvarchar(160)` | required, trimmed |
| `TimeZoneId` | `nvarchar(100)` | required, default from the profile/server when creating |
| `AllowedStartTime` | `time` | required, less than `AllowedEndTime` |
| `AllowedEndTime` | `time` | required |
| `AppointmentDurationMinutes` | `int` | required, > 0 |
| `MinimumIntervalMinutes` | `int` | required, >= 0 |
| `MaxEventsPerSlot` | `int` | required, default 1, > 0 |
| `BookingHorizonDays` | `int` | required, default 30, > 0 |
| `AllowedWeekdaysMask` | `int` | bitmask Mon-Sun, at least one day |
| `RequireConfirmationBeforeAdd` | `bit` | default 0 |
| `Status` | `nvarchar(30)` | `Active`, `Archived` |
| `CreatedUtc` | `datetime2` | required |
| `UpdatedUtc` | `datetime2` | required |
| `ArchivedUtc` | `datetime2 null` | set on archive |
| `RowVersion` | `rowversion` | optimistic concurrency for settings |

Indexes:

- `IX_Calendars_OwnerUserId_Status_Name`
- `IX_Calendars_Status`

Rules:

- Archived calendar remains readable for history but cannot be assigned to new chat templates or accept new events.
- Archive is soft only; no hard delete in MVP.

## CalendarExcludedDate

Date not available for selection in the calendar.

| Field. | Type | Rules |
|------|-----|---------|
| `Id` | `uniqueidentifier` | PK |
| `CalendarId` | `uniqueidentifier` | FK `Calendars.Id` with `ON DELETE NO ACTION` / EF `DeleteBehavior.Restrict`; calendar is soft-archived and not hard-deleted |
| `Date` | `date` | local calendar date |
| `Label` | `nvarchar(200) null` | holiday/reason |
| `CreatedUtc` | `datetime2` | required |

Indexes/constraints:

- Unique `UX_CalendarExcludedDates_CalendarId_Date`
- `IX_CalendarExcludedDates_CalendarId_Date`

Rules:

- Excluded date blocks all slots on that local date.
- Excluded dates remain with archived calendars.

## CalendarEvent

Appointment/manual event in a calendar.

| Field. | Type | Rules |
|------|-----|---------|
| `Id` | `uniqueidentifier` | PK |
| `CalendarId` | `uniqueidentifier` | FK `Calendars.Id` |
| `OwnerUserId` | `nvarchar(450)` | denormalized owner for scoping/indexing |
| `ChatTemplateId` | `uniqueidentifier null` | set for AI-created events |
| `ChatSessionId` | `uniqueidentifier null` | set for AI-created events |
| `Title` | `nvarchar(160)` | required; for AI events comes from Chat Template Calendars tab setting |
| `Notes` | `nvarchar(max) null` | user request summary; not logged |
| `StartUtc` | `datetime2` | required |
| `EndUtc` | `datetime2` | required, `EndUtc > StartUtc` |
| `LocalDate` | `date` | snapshot for filtering/display |
| `LocalStartTime` | `time` | snapshot for capacity checks/display |
| `TimeZoneId` | `nvarchar(100)` | snapshot from calendar at create/update |
| `Source` | `nvarchar(30)` | `Manual`, `AiChat` |
| `Status` | `nvarchar(30)` | `Active`, `Canceled` |
| `CreatedUtc` | `datetime2` | required |
| `UpdatedUtc` | `datetime2` | required |
| `CanceledUtc` | `datetime2 null` | set on cancel |
| `CancelReason` | `nvarchar(300) null` | optional owner/system reason |
| `RowVersion` | `rowversion` | optimistic concurrency for edit/cancel |

Indexes:

- `IX_CalendarEvents_CalendarId_Status_StartUtc`
- `IX_CalendarEvents_OwnerUserId_StartUtc`
- `IX_CalendarEvents_ChatSessionId_Status`
- `IX_CalendarEvents_CalendarId_LocalDate_LocalStartTime_Status`

Rules:

- Active events count toward capacity and interval conflicts.
- Canceled events remain visible in history and do not count toward availability.
- Edit revalidates calendar ownership, active calendar status, horizon/rules/capacity.
- Cancel sets `Status = Canceled`; no hard delete.
- A chat session may have at most one active AI-created event per calendar to avoid duplicate booking.

## ChatTemplateCalendarSetting

Assignment of one active calendar to a chat template.

| Field. | Type | Rules |
|------|-----|---------|
| `Id` | `uniqueidentifier` | PK |
| `ChatTemplateId` | `uniqueidentifier` | FK `ChatTemplates.Id`, unique |
| `OwnerUserId` | `nvarchar(450)` | required, matches template owner |
| `CalendarId` | `uniqueidentifier null` | FK `Calendars.Id`; null/row absent means no calendar |
| `EventTitle` | `nvarchar(160) null` | required when `CalendarId` is set |
| `CreatedUtc` | `datetime2` | required |
| `UpdatedUtc` | `datetime2` | required |
| `RowVersion` | `rowversion` | optimistic concurrency |

Indexes/constraints:

- Unique `UX_ChatTemplateCalendarSettings_ChatTemplateId`
- `IX_ChatTemplateCalendarSettings_OwnerUserId_CalendarId`

Rules:

- Only one calendar can be selected for a template.
- Calendar must belong to the same owner and have `Status = Active`.
- Archived calendars are not shown as selectable and cannot be saved for new assignments.
- If an already assigned calendar is archived, runtime booking is disabled and UI should show assignment warning/history-safe state.

## Runtime DTOs

`CalendarAvailabilityRequest`

- `CalendarId`
- `OwnerUserId`
- `FromLocalDate`
- `ToLocalDate`
- optional requested local date/time

`CalendarSlotDto`

- `LocalDate`
- `LocalStartTime`
- `LocalEndTime`
- `StartUtc`
- `EndUtc`
- `RemainingCapacity`
- `ReasonIfUnavailable`

`AppointmentBookingRequest`

- `ChatSessionId`
- `ChatTemplateId`
- `OwnerUserId`
- requested local date/time
- collected request summary
- confirmation state

`AppointmentBookingResult`

- `Status`: `Booked`, `NeedsMoreInformation`, `NeedsConfirmation`, `OutsideBookingHorizon`, `Unavailable`, `InvalidCalendar`, `DuplicateBooking`
- `BookedEventId`
- `UserSafeMessage`
- `AppointmentSummary`
- `SuggestedSlots`

## State Transitions

Calendar:

```text
Active -> Archived
Archived -> Active is not required for MVP unless owner explicitly reactivates in a later feature.
```

Event:

```text
Active -> Canceled
Active -> Active after edit with successful revalidation
Canceled is terminal for MVP.
```

Appointment chat booking:

```text
CollectingInfo -> SlotValidation
SlotValidation -> NeedsConfirmation when calendar requires confirmation
SlotValidation -> Booked when confirmation is not required and slot is available
NeedsConfirmation -> Booked when user confirms and slot is still available
NeedsConfirmation -> CollectingInfo when user changes requested time/service
SlotValidation -> Unavailable/OutsideBookingHorizon with alternatives or safe refusal
Booked -> DuplicateBooking for repeated booking attempt in same session/calendar
```
