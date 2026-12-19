# Tasks: Permission checkbox for Send Link

**Input data**: Design documents from `/specs/FB-069-send-link-permission/`
**Preconditions**: plan.md, spec.md, research.md, data-model.md, contracts/send-link-permission-contract.md, quickstart.md

**Tests**: The feature changes backend validation/data persistence and UI behavior. Add focused `Portal.Tests` and feature-specific Playwright tests in `Portal.UiTests/FB-069-send-link-permission.cs`.

*Observability**: required sanitized serilog coverage for missing acknowledgement, accepted acknowledgement andDB/audit failures; raw recipient, raw IP/User-Agent, full Portal email, full rendered body and provider secrets do not log.

## Format: '[ID] [P?] [Story] Description'

- **[P]**: can be executed in parallel if the files are different and there is no dependency
- **[Story]**: user story to which the task relates (`US1`, `US2`)
- The description indicates the exact path to the file or documentation

## Phase 1: Setup (Common Infrastructure)

**Appointment**: confirm the context of the feature and the existing FB-014 vertical slice before the changes.

- [X] T001 Check active feature context and `specs/FB-069-send-link-permission` path in `.specify/feature.json`
- [X] T002 Check the agreed UI/DB/security decisions in `specs/FB-069-send-link-permission/spec.md` and `specs/FB-069-send-link-permission/plan.md`
- [X] T003 [P] Compare UI reference pages `UILib/form_basic.html`, `UILib/modal_window.html`, `UILib/validation.html`, `UILib/buttons.html` with `docs/Portal-UI-Conventions.md`Z
- [X] T004 [P] View existing send-link vertical slice in `Portal/Views/Chats/_SendLinkModal.cshtml`, `Portal/wwwroot/js/link-message-send.js`, `Portal/Controllers/ChatsController.cs`, `Portal/Services/LinkMessages/LinkMessageDeliveryService.cs`
- [X] T005 [P] View existing send attempt schema/mapping/tests in `Database/dbo/Tables/LinkSendAttempts.sql`, `Portal/Models/LinkMessages/LinkMessageTemplateModels.cs`, `Portal/Data/ApplicationDbContext.cs`, `Portal.Tests/LinkMessages/FB014_LinkMessageSchemaTests.cs`

---

## Phase 2: Foundational (Blocking Preconditions)

**Appointment**: add a Database/EF audit foundation so that US1 can maintain acknowledgement provably and without EF migrations.

**CRITICAL**: US1 implementation cannot be started until this phase is complete.

- [X] T006 Add nullable audit columns `ContactPermissionConfirmedUtc`, `ContactPermissionText`, `ContactPermissionVersion`, `ContactPermissionUserEmail`, `ContactPermissionIpAddress`, `ContactPermissionUserAgent` in `Database/dbo/Tables/LinkSendAttempts.sql`
- [X] T007 Add matching audit properties to entity `LinkSendAttempt` in `Portal/Models/LinkMessages/LinkMessageTemplateModels.cs`
- [X] T008 Add EF Core max-length/nullability mapping for permission audit fields in `Portal/Data/ApplicationDbContext.cs`
- [X] T009 Update schema alignment tests for new audit columns and max lengths in ZZXPH0Z
- [X] T010 Verify that `Database/Database.sqlproj` already includes only `dbo\Tables\LinkSendAttempts.sql` and does not receive SQL users/logins/security bindings in `Database/Database.sqlproj`

**Checkpoint**: Database project, EF entity and schema tests agree on audit fields.

---

## Phase 3: User History 1 - Confirm permission before sending (Priority: P1)

**Purpose**: The user can send a link only after an explicit checkbox acknowledgement, and the server-side audit records the confirmation at the time of each attempt to send.

**Independent verification**: POST without acknowledgement returns validation failure without provider/quota/attempt/recipient PII; POST with acknowledgement creates send attempt with audit fields; modal always opens unchecked and requires a fresh check.

### Tests / Verification for User History 1

- [X] T011 [P] [US1] Add backend tests for missing acknowledgement: no provider call, no quota check/consume, no `LinkSendAttempt`, no recipient PII in `Portal.Tests/LinkMessages/FB069_LinkMessagePermissionTests.cs`
- [X] T012 [US1] Add backend tests for valid acknowledgement audit persistence and server-stamped text/version/email/IP/User-Agent in `Portal.Tests/LinkMessages/FB069_LinkMessagePermissionTests.cs`
- [X] T013 [P] [US1] Add controller/security tests for route model binding, antiforgery presence and server-derived audit context in `Portal.Tests/LinkMessages/FB069_LinkMessageControllerPermissionTests.cs`
- [X] T014 [P] [US1] Add Playwright UI tests for unchecked default, disabled/enabled Send, reopen unchecked, failed-submit unchecked retry state in `Portal.UiTests/FB-069-send-link-permission.cs`

### Implementation of user history 1

- [X] T015 [US1] Add `ContactPermissionAcknowledged` and server audit context fields to `Portal/Models/LinkMessages/LinkMessageViewModels.cs`
- [X] T016 [US1] Add server-side audit context population from authenticated user email, IP and User-Agent to ZZXPH0Z
- [X] T017 [US1] Add server-stamped permission text/version constants and validation result handling in `Portal/Services/LinkMessages/LinkMessageDeliveryService.cs`
- [X] T018 [US1] Change validation order in `Portal/Services/LinkMessages/LinkMessageDeliveryService.cs` so that missing acknowledgement is blocked to recipient normalization, provider call, quota check/consume and `LinkSendAttempt` persistence
- [X] T019 [US1] `CreateAttemptAsync` and duplicate/provider/quota paths to persist permission audit fields for every attempt created after acknowledgement in `Portal/Services/LinkMessages/LinkMessageDeliveryService.cs`
- [X] T020 [US1] Add sanitized log event constants for missing/accepted permission acknowledgement in `Portal/Services/LinkMessages/LinkMessageLogEvents.cs`
- [X] T021 [US1] Add checkbox markup, validation message placeholder and left-aligned lower action area in ZZXPH0Z
- [X] T022 [US1] Client modal behavior for disabled Send, unchecked on modal load, unchecked after failed submit, no field-dependent state tracking in `Portal/wwwroot/js/link-message-send.js`
- [X] T023 [US1] Update existing FB-014 UI send test to check the permission checkbox before successful send to `Portal.UiTests/FB-014-send-link-templates.cs`

**Checkpoint**: US1 operates independently: without a checkbox sending no, with a checkbox sending attempt creating an audit trail.

---

## Phase 4: User Story 2 - Read a long preview without stretching modal (Priority: P1)

**Purpose**: rendered template preview in the `Send Link` modal does not stretch the modal above a convenient size; a long preview scrolls inside the max 250px region.

**Independent verification**: Template preview above 250px has an internal vertical scroll, checkbox/buttons is visible on desktop/mobile, horizontal overflow is absent.

### Tests / Verification for User History 2

- [X] T024 [P] [US2] Add Playwright UI test for long rendered preview max-height 250px, internal scroll, visible checkbox/buttons and no horizontal overflow in `Portal.UiTests/FB-069-send-link-permission.cs`
- [X] T025 [P] [US2] Add/update manual UI verification notes for desktop/mobile/keyboard/error states in `specs/FB-069-send-link-permission/quickstart.md`

### Implementation of user history 2

- [X] T026 [US2] Add reusable send-link preview CSS for max-height 250px, vertical overflow and long-line containment to `Portal/wwwroot/css/style.css`
- [X] T027 [US2] Update preview markup/classes if needed for scroll container semantics in `Portal/Views/Chats/_SendLinkModal.cshtml`
- [X] T028 [US2] AJAX refresh keeps existing scroll container and does not inject layout-breaking wrappers in `Portal/wwwroot/js/link-message-send.js`

**Checkpoint: US2 works independently: long preview scrollable, controls remain reachable.

---

## Final Phase: Polish and Cross-cutting Concerns

**Appointment**: schema workflow, UI verification and backlog closeout.

- [X] T029 Check absence of secrets/excessive PII in new logs and code paths in `Portal/Services/LinkMessages/LinkMessageDeliveryService.cs` and `Portal/Services/LinkMessages/LinkMessageLogEvents.cs`
- [X] T030 [P] Check UILib/Portal UI conformance for checkbox/action area/preview scroll in `Portal/Views/Chats/_SendLinkModal.cshtml` and `Portal/wwwroot/css/style.css`
- [X] T031 App build `dotnet build Portal/Portal.csproj --no-restore` and record result in `specs/FB-069-send-link-permission/quickstart.md`
- [X] T032 Perform backend tests `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~FB069"|FullyQualifiedName~FB014_LinkMessageSchemaTests|FullyQualifiedName~FB014 LinkMessageDeliveryServiceTests" and record result in `Zspecs/ZZXPH0ZZ/quickstart.md"
- [X] T033 Perform Database/full-solution check via Visual Studio MSBuild with SSDT `MSBuild.exe Portal.sln /restore:false`; do not use `dotnet build Portal.sln` as full `.sqlproj` validation, record result in `specs/FB-069-send-link-permission/quickstart.md`
- [X] T034 Check UI readiness `GET http://localhost:64921/Chats`; if needed to use `docker compose -f Util/docker-compose.yml up --build -d`, record readiness in `specs/FB-069-send-link-permission/quickstart.md`
- [X] T035 Perform UI tests `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB069` and record result in `specs/FB-069-send-link-permission/quickstart.md`
- [X] T036 If compose stack was started for UI tests, stop it with `docker compose -f Util/docker-compose.yml down` and record cleanup
- [X] T037 Playwright browser launch contract and absence of direct `playwright.Chromium.LaunchAsync(...)` outside `Portal.UiTests/UiBrowserLauncher.cs`
- [X] T038 Check Database schema compare/sync plan for remote development/test DB, additive nullable columns, no data loss, no SQL users/logins/security bindings in `specs/FB-069-send-link-permission/quickstart.md`
- [X] T039 Post-sync smoke SELECT for permission audit columns and legacy NULL compatibility, record result in `specs/FB-069-send-link-permission/quickstart.md`
- [X] T040 After successful checks, update only `FB-069` from `[ ]` to `[x]`
- [X] T041 GIT diff/status and ensure changed files belong to `FB-069-send-link-permission` in `specs/FB-069-send-link-permission/quickstart.md`

---

## Dependencies and implementation

- **Phase 1 Setup: no dependencies.
- **Phase 2 Foundational**: depends on Phase 1; blocks US1 due to Database/EF audit fields.
- **US1 Permission acknowledgement**: Depends on Phase 2; can be implemented and verified without US2.
- **US2 Preview scroll**: depends on Phase 1 and existing modal; can run parallel to US1 after taking into account shared `_SendLinkModal.cshtml` edit conflicts.
- **Final phase.**: After the selected amount of user stories.

## Parallel opportunities

### Phase 1

- T003, T004, T005 can run in parallel because they inspect different reference/code areas.

### US1

- T011 and T013 can be authored in parallel in different test files.
- T014 can be authored in parallel with backend tests after expected selectors/contract are known.
- T016 and T020 can be done in parallel because they touch controller vs log event constants.

### US2

- T024 and T025 can be prepared in parallel.
- T026 can be done in parallel with US1 service/controller work, but coordinate with T021/T027 because `_SendLinkModal.cshtml` is shared.

## Implementation strategy

### MVP first

1. Complete Phase 1.
2. Complete Phase 2 schema/EF foundation.
3. Implement US1 fully: backend validation/audit + checkbox UI + tests.
4. Check US1 independently before continuing.

### Incremental delivery

1. After US1 add US2 preview scroll behavior.
2. Start focused backend tests after US1.
3. Run feature UI tests after US1+US2.
4. Database/MSBuild/schema sync checks before backlog closeout.

## Independent Test Criteria

- **US1**: POST without acknowledgement creates no attempt and no PII persistence; POST with acknowledgement persists audit fields; UI requires a fresh checkbox before each send attempt.
- **US2**: Long preview scrolls inside a 250px area and does not hide checkbox/buttons or create horizontal overflow.

## Notes

- Do not add EF migrations or Code First schema workflow.
- Do not add SQL Server users/logins/role memberships to `Database.sqlproj` Build/DACPAC/schema sync.
- Do not add new UI framework, icon pack, demo UILib dependencies, iCheck/slimScroll dependency, or frontend build pipeline.
- Preview endpoint does not require permission acknowledgement because preview is not delivery.
- Client posts only `ContactPermissionAcknowledged`; server stamps text/version/email/IP/User-Agent.
- `dotnet build Portal.sln` is not sufficient for `.sqlproj`; use Visual Studio MSBuild with SSDT for full solution/Database validation.
