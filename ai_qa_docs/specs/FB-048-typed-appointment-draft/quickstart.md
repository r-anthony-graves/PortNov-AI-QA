# Quickstart: FB-048 Typed appointment draft

## Scope reminder

FB-048 changes runtime appointment extraction/booking behavior and Database schema. It does not add Portal UI pages, navigation, tabs, forms, external calendar integrations or `.env` settings.

## Build

```powershell
dotnet build Portal.sln --no-restore
```

If solution build is blocked by local SSDT/Database tooling, run the project-level fallback and record the blocker:

```powershell
dotnet build Portal/Portal.csproj --no-restore
dotnet build ChatWebApp/ChatWebApp.csproj --no-restore
```

## Backend tests

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB048|FB047|FIX042|FIX041|FIX040|FIX039|FIX038|StructuredDataCollection"
```

Expected coverage:

- `ChatSessionAppointmentDrafts` SQL/EF mapping and constraints.
- `AppointmentDraftFieldDefinitions` SQL/EF mapping, built-in seed rows and active-field filtering.
- LLM extraction schema validation.
- Rejection of unsupported `extraFields` keys and `notes` as non-required by default.
- Merge policy and provenance.
- Required prompt fields from whole system prompt.
- Prompt guard preventing LLM-authored availability/booking claims without deterministic server result.
- Allowed service correction and unsupported service blocking.
- Suggested slot selection updates only date/time.
- Lifecycle statuses.
- Calendar rule failures and duplicate booking.
- Clean business JSON separation.

## UI regression tests

Check Portal readiness:

```powershell
Invoke-WebRequest http://localhost:64921/Chats -UseBasicParsing
```

If Portal is not running, start compose:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

Wait until `/Chats` responds, then run:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB048
```

If compose was started only for this test run:

```powershell
docker compose -f Util/docker-compose.yml down
```

UI test requirements:

- Test file: `Portal.UiTests/FB-048-typed-appointment-draft.cs`.
- Browser launch through `Portal.UiTests/UiBrowserLauncher.cs` only.
- No direct `playwright.Chromium.LaunchAsync(...)`.
- Verify ChatWebApp transcript behavior, not new layout.
- Verify a valid booking completes in under 6 client turns.
- Verify fallback provider turns do not claim availability or booking without deterministic coordinator result.

## Database checks

Required:

- Add `Database/dbo/Tables/ChatSessionAppointmentDrafts.sql`.
- Add `Database/dbo/Tables/AppointmentDraftFieldDefinitions.sql`.
- Add both table files to `Database/Database.sqlproj`.
- Update EF model and `ApplicationDbContext` mapping.
- Verify no EF migrations are added.
- Run Database project build/schema compare if local tooling is available.
- Review remote schema sync plan before applying.

Post-sync smoke:

1. Create or locate a test chat session.
2. Persist a draft row with `Status = Collecting`.
3. Confirm active built-in field definitions exist for `service`, `date`, `time`, `phone`, `name` and `email`.
4. Confirm `notes` is not an active required-field candidate by default.
5. Update draft to `ReadyForValidation`, `AwaitingConfirmation`, `Booked`, `Blocked` and `Failed` in controlled tests.
6. Confirm invalid status is rejected.
7. Confirm `BusinessDataJson` does not contain draft metadata or supported field catalog data.
8. Confirm AI booking creates a `CalendarEvent` only after coordinator validation and records `BookedEventId` when configured.

## Cleanup option

Owner clarified that full calendar cleanup is allowed if it simplifies the transition. This may include calendars, calendar settings, events, appointment state and related runtime/test records.

Before remote cleanup:

- Get explicit owner/operator approval for the target environment.
- Record backup or rollback note.
- Confirm unrelated users, chat transcripts/messages, tariffs, billing, quotas and non-calendar settings are not deleted.
- Do not wire destructive cleanup into automatic deployment unless that behavior is explicitly approved.

## `.env.example`

No update expected. FB-048 adds no external service, secret, token, connection string or bootstrap setting.

## Observability/security review

Confirm logs contain only:

- session/draft/calendar IDs,
- safe reason codes,
- extraction/merge/booking event names,
- safe error codes.

Confirm logs do not contain:

- raw transcript,
- phone numbers,
- names,
- emails,
- event notes,
- provider raw JSON response beyond redacted bounded preview.

## Feature Backlog closeout

After implementation and successful checks, update exactly the `FB-048` row in `docs/Feature-Backlog.md` from `[ ]` to `[x]` before final commit. If any blocker remains, keep the row open and report the blocker.

## Implementation progress notes

- T001: Branch check passed on `FB-048-typed-appointment-draft`.
- T002: Spec/plan confirm no Portal UI/navigation alternatives; UILib is not applicable because FB-048 changes ChatWebApp behavior and backend runtime only.
- T003: Constitution gates in `plan.md` are PASS/NOT APPLICABLE with no blocker before implementation.
- T004: `AGENTS.md` points to `specs/FB-048-typed-appointment-draft/plan.md`.
- T005: Baseline review confirms current `CalendarAppointmentCoordinator` still parses appointment request from transcript/business data, `ChatOrchestrationService` invokes calendar coordinator before and after structured collection, and `SimplePromptStructuredDataCollector` still contains calendar fallback extraction rules that must stop being coordinator source of truth.
- T006-T009: Added Database project schema coverage and additive SQL objects for `ChatSessionAppointmentDrafts` and `AppointmentDraftFieldDefinitions`; built-in active field seed is in `SeedSettings.sql` for `service`, `date`, `time`, `phone`, `name` and `email`, with no default `notes` required-field row.
- T010-T016: Added EF models, one-to-one `ChatSession.AppointmentDraft` navigation, DbContext mappings/DbSets, draft DTOs, safe draft log event names and DI registrations for draft service, validator, merge policy, prompt builder and DB-backed field catalog.
- T017: EF model and Database project are paired by `FB048_AppointmentDraftSchemaTests`; no EF migrations directory/files were added.
- T018: Full calendar cleanup remains an owner-approved manual option only. No automatic destructive cleanup was added; remote cleanup still requires explicit approval, backup/rollback note and exclusion of unrelated users, transcripts/messages, tariffs, billing, quotas and non-calendar data.
- T019-T032: Implemented US1 draft extraction prompt/validator/merge/service, orchestration hook before coordinator, clean `businessData` separation and safe logs. Local check `dotnet test Portal.Tests/Portal.Tests.csproj --filter FB048 --no-restore` passed 13/13 after US1.
- T033-T048: Implemented US2 coordinator refactor to typed `ChatSessionAppointmentDraft`, prompt-required fields, allowed services, calendar-rule validation, confirmation flow, `BookedEventId` persistence, typed summary/notes and sanitized validation logs. Local check `dotnet test Portal.Tests/Portal.Tests.csproj --filter FB048 --no-restore` passed 23/23 after US2.
- T049-T061: Implemented US3 suggested-slot merge for repeated slot text and first/second/third ordinal choices, latest allowed-service correction, stale date/time-as-service recovery to clarification and provider prompt guard coverage. Added `Portal.UiTests/FB-048-typed-appointment-draft.cs` using `UiBrowserLauncher`; no feature-specific direct Chromium launch exists.
- T063: `.env.example` reviewed; no FB-048 variables are required because no new external service, secret, token, connection string or bootstrap setting was introduced.
- T064: `rg --files | rg "(^|/)(Migrations|migrations)/|\.Designer\.cs$|ModelSnapshot\.cs$"` returned no EF migration files. Schema remains Database-project-only with SQL objects under `Database/dbo/Tables`.
- T065: `AppointmentDraftService` and `CalendarAppointmentCoordinator` log only event names, ids, counts, statuses and safe reason/error codes. They do not log raw transcript, phone/email/name values, notes, `extraFields` values or provider JSON; exception logs include response length only.
- T066: `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB048|FB047|FIX042|FIX041|FIX040|FIX039|FIX038|StructuredDataCollection" --no-restore` passed 90/90.
- T067: `dotnet build Portal.sln --no-restore` is blocked in this environment by `Database.sqlproj` SSDT import `Microsoft.Data.Tools.Schema.SqlTasks.targets` (MSB4278). Fallback builds passed: `Portal/Portal.csproj`, `ChatWebApp/ChatWebApp.csproj`, `Portal.Tests/Portal.Tests.csproj`, `Portal.UiTests/Portal.UiTests.csproj`.
- T068-T070: Initial `http://localhost:64921/Chats` readiness check failed because Portal was not running. `docker compose -f Util/docker-compose.yml up --build -d` was executed, both `http://localhost:64921/Chats` and `http://localhost:2515` became ready, and `docker compose -f Util/docker-compose.yml down` was executed after UI tests.
- T069: `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB048 --no-restore` passed 1/1 when run outside sandbox for Playwright process access. The first sandboxed attempt failed at `Playwright.CreateAsync()`, and the test was rerun with the same command outside sandbox.
- T071: `Portal.UiTests/FB-048-typed-appointment-draft.cs` calls `UiBrowserLauncher.LaunchAsync(playwright)` and contains no direct `playwright.Chromium.LaunchAsync(...)`.
- T072: Remote DB sync should apply additive diff for `[dbo].[ChatSessionAppointmentDrafts]`, `[dbo].[AppointmentDraftFieldDefinitions]`, their constraints/indexes and post-deploy seed rows for `service`, `date`, `time`, `phone`, `name`, `email`. No EF migrations are part of the sync.
- T073: Full calendar cleanup was not executed. It remains optional and requires explicit owner/operator approval, backup/rollback note and exclusion of unrelated users, transcripts/messages, tariffs, billing, quotas and non-calendar data before any remote cleanup.
- T074: Reviewed `ChatSessionDashboardQueryService`, `DialogExportQueryService` and `EventPayloadBuilder`; collected fields/export/event payloads continue to read from `ChatSessionStructuredDataState.BusinessDataJson` and do not include appointment draft status/provenance/catalog metadata.
- T075: Existing `FB047|FIX038|FIX039|FIX040|FIX041|FIX042|StructuredDataCollection` regressions were updated for the typed-draft source of truth and passed in the final backend filter.
