# Bugfix specification: FIX-038 Generic calendar service parser

**Feature Branch**: `FIX-038-generic-calendar-service-parser`
**Created.**: 2026-06-17
**Status**: Draft
**Input description**: “In a calendar entry, AI chat repeats a question about a service after a generic service like Tire replacement; implement option 2, check prompts and make them more generic.”

## Purpose and boundaries

- **Purpose of the user script**: The end customer may call any appointment service natural text, then the date/time, and the calendar record does not repeat the service question if the service was already given in the previous response.
- **Outside the region**: new UI, new calendar provider, change of database schema, external integrations, setup of the service list, staff/resource scheduling, expansion of all options of natural-language date parsing.
- **User roles affected**: The end client of ChatWebApp and the authorized owner of Portal who assigned the calendar to the chat template.
- **BRD compliance**: `docs/Product.Name-BRD.md`, an AI dialogue for collecting data and recording a client via chat link.
- **backlog correspondence**: bugfix is associated with `docs/Feature-Backlog.md` item `FB-047`.
- **Backlog closeout: not applicable to bugfix.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md` item `FIX-038`, status open to pre/post trace, backend/UI checks and final commit.
- **Git workflow**: Dedicated branch `FIX-038-generic-calendar-service-parser` is created prior to changing Bug Backlog/spec/tests/production- code; final commit is mandatory.
- **MVP/US market/out-of-scope check**: generic appointment services are mandatory for US SMB scripts; hardcoded dental-only behavior contradicts the reusable chat template model.

## Current defect

- **Observable behavior**: transcript: `Tire replacement` -> `Next Friday 1pm` -> agent responds again to `What service are you interested in?`.
- **Expected behaviour**: after the service question, the short response of the `Tire replacement` client is considered service; the following answer isdate/time should result in a booking validation, confirmation summary or alternatives, but not a repeatservice question.
- **Reproducibility**: Reproducted when the selected calendar is available, structured extraction does not retain service orTemplate prompt does not contain a suitable `requestedService` extraction shape, and service is not included in hardcoded dental keywords.
- **Influence on the user/business**: The client is stuck in the appointment flow and cannot sign up for generic service.
- **Probable area of failure**: `Portal/Services/Calendars/AppointmentRequestParser.cs` generic service inference and prompt copy in `Portal/Services/ChatAi/ChatPromptBuilder.cs` / `Portal/Services/Chats/ChatTemplateDefaults.cs`.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-038-generic-calendar-service-parser.cs`, filter `FullyQualifiedName~FIX_038_generic_calendar_service_parser`; expected pre-fix fail - ChatWebApp server-authored reply repeats `What service are you interested in?` after `Tire replacement` + `Next Friday 1pm`.

## UI, navigation and coordination

- **Pages affected**: ChatWebApp public chat runtime only; Portal editor UI does not change.
- **Shapes affected**: Nope.
- **Affected tables/lists**: Nope.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: Nope.
- **Selected and agreed decision**: fix server-side parsing/prompt behavior without new UI controls.
- **UILib reference examples**: not applicable, UI does not change.
- **Component style**: It doesn't change.
- **Portal UI Conventions: Not applicable.

## User scenarios and verification

### User history 1 - Generic appointment service booking (Priority: P1)

The client answers a question about the service with any short service name, then specifies the date and time; the system uses the already named service to record.

**Why is this a priority?**: This is a direct blocker for calendars outside the dental example.

**Independent verification**: seeded ChatWebApp session with active calendar, client sends `Next Friday 1pm` after prior `Tire replacement`, assistant does not ask service again and creates/validates appointment.

**Acceptance scenarios**:

1. **Dano.** active calendar assigned to chat template and transcript where assistant asked service and client answered`Tire replacement`, ** when** client sends `Next Friday 1pm`, **then** response uses existing service and does not contain `What service are you interested in?`.
2. **Dano.** the same transcript and available slot, ** when** booking coordinator handles request, ** then** appointment is booked or confirmation is requested according to calendar setting.

### Border cases

- Short off-topic replies such as `hi`, `yes`, `ok`, or pure date/time must not be treated as service.
- Structured JSON service remains preferred when present.
- Existing dental examples continue to work, but code/prompt must not be dental-only.
- No raw event notes, internal ids or business JSON should be exposed to client or logs.

## Requirements

### Functional requirements

- **FR-001**: Calendar appointment parser MUST infer a generic service from the latest or previous client answer when that answer directly follows an assistant service question.
- **FR-002**: Parser MUST keep structured `requestedService` / service-like JSON fields as the highest-priority service source.
- **FR-003**: Parser MUST ignore greetings, confirmations, cancellation words, and date/time-only replies as service candidates.
- **FR-004**: Calendar and chat prompts MUST use domain-neutral appointment wording and must not imply dental-only service examples.
- **FR-005**: Booking coordinator MUST no longer return `NeedsMoreInformation(service)` for `Tire replacement` followed by `Next Friday 1pm` when the slot is otherwise valid.

### Authorization and security

- **AUTH-001**: Existing ChatWebApp session token, calendar assignment and owner scoping remain unchanged.
- **AUTH-002**: No new POST actions or CSRF behavior.
- **AUTH-003**: No Identity API changes.

### Data and models

- **Substances**: no new entities.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: existing MS SQL data only.
- **Business settings/tariffs/limits**: Nope.
- **File configuration**: Nope.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: No need.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: It doesn't apply.
- **Checking plan after schema sync**: It doesn't apply.

## Observations and errors

- **Logated events**: existing calendar request/reject/create logs remain; no raw transcript/service notes in logs.
- **Runtime service debug panel**: not used.
- **User errors**: existing server-authored booking messages remain.
- **Developer/operational errors**: backend/UI tests cover regression; no additional diagnostics needed.

## Criteria for success

### Measurable results

- **SC-001**: Pre-fix UI test fails on repeated service question; post-fix same test passes.
- **SC-002**: Backend parser/coordinator tests pass for generic service `Tire replacement`.
- **SC-003**: Prompt scan confirms appointment prompts are domain-neutral and no new dental-only hints are introduced.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore`.
- **Backend checks**: `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX038"|FB047"`.
- **UI checks**: `Portal.UiTests/FIX-038-generic-calendar-service-parser.cs`; no UI layout change.
- **Pre-fix UI Verification for Bugfix**: run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_038_generic_calendar_service_parser` before production code fix; expected fail.
- **Post-fix UI Verification for Bugfix**: same command must pass after fix.
- **Git branch/commit for bugfix**: branch `FIX-038-generic-calendar-service-parser`; final commit `fix(FIX-038): generic-calendar-service-parser`.
- **Launching UI tests**: check `GET http://localhost:64921/Chats`; if needed run `docker compose -f Util/docker-compose.yml up --build -d`; stop compose if started only for this fix.
- **Testing `.env.example`**: It doesn't apply.
- **Database checks**: It doesn't apply.
- **Feature Backlog Closeout: Not applicable.

## Assumptions

- Calendar assignment exists and calendar is active in affected chats.
- The user-visible service question can be identified from recent assistant text such as `What service...` or `What would you like to book?`.
- A conservative heuristic is acceptable because structured JSON remains primary when available.
