# Tasks: Application of quotas to chat templates

**Input data**: Design documents from `specs/FB-022-chat-template-quotas/`
**Preconditions**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, `contracts/active-chat-quotas.md`, `quickstart.md`

**Tests**: Backend tests are required for quota branching/data access/concurrency and Playwright UI tests for modified `/Chats`, `/Chats/Create` and `/Usage`.

## Phase 1: Setup

**Appointment**: Confirm the feature context and prepare test points without changing behavior.

- [X] T001 Check that the current branch is `FB-022-chat-template-quotas` and `.specify/feature.json` indicates `specs/FB-022-chat-template-quotas`; no file changes
- [X] T002 Check no unresolved markers in `specs/FB-022-chat-template-quotas/spec.md`, `plan.md`, `research.md`, `data-model.md`, `contracts/active-chat-quotas.md`, `quickstart.md`; no file changes
- [X] T003 [P] Verify UI references `UILib/metrics.html`, `UILib/table_basic.html`, `UILib/form_basic.html`, `UILib/notifications.html`, `UILib/toast_notifications.html`, `UILib/tabs_panels.html` with `docs/Portal-UI-Conventions.md`; no file changes
- [X] T004 [P] View current entry points `Portal/Controllers/ChatsController.cs`, `Portal/Services/Usage/UsageLimitOverviewService.cs`, `Portal/Services/Usage/UsageLimitEligibilityService.cs`, `Database/dbo/PostDeployment/SeedSettings.sql`; no file changes

---

## Phase 2: Foundational

**Appointment**: A common basis for all user stories.

**Critical: You cannot start a user story work until this phase is complete.

- [X] T005 Create active chat quota read models `ActiveChatQuotaSnapshot` and `ActiveChatCreateGuardResult` in `Portal/Models/Chats/ActiveChatQuotaViewModels.cs`
- [X] T006 Create a `IActiveChatQuotaService` interface for snapshot/create guard in `Portal/Services/Chats/IActiveChatQuotaService.cs`
- [X] T007 Create skeleton `ActiveChatQuotaService` with constructor dependencies and safe result helpers in `Portal/Services/Chats/ActiveChatQuotaService.cs`
- [X] T008 Register `IActiveChatQuotaService` in the DI container in `Portal/Program.cs`
- [X] T009 [P] Create a backend test class for FB-022 service-level scenarios in `Portal.Tests/Chats/FB022_ActiveChatQuotaServiceTests.cs`
- [X] T010 [P] Create a Playwright test class shell for FB-022 via `UiBrowserLauncher` in `Portal.UiTests/FB-022-chat-template-quotas.cs`
- [X] T011 [P] Add schema/seed assertions for `ActiveChats` display metadata and no schema diff expectations in `Portal.Tests/Chats/FB022_ActiveChatQuotaSchemaTests.cs`
- [X] T012 Verify that new UI tests in `Portal.UiTests/FB-022-chat-template-quotas.cs` do not cause `playwright.Chromium.LaunchAsync(...)` directly; no file changes
- [X] T012a Check consistency in-scope runtime `MonthlyMessages` fallback between `spec.md`, `plan.md`, `contracts/active-chat-quotas.md` and `tasks.md`: nowording about a separate `FIX-XXX` for `QuotaExhausted`, scope limited to `MonthlyMessages`, owner-approved rationale saved; no filechange

**Checkpoint: service/model/test skeleton is ready, user stories can be implemented.

---

## Phase 3: User Story 1 - Creating a template within the limit (Priority: P1)

**Purpose**: A user with remaining `ActiveChats` can create a template, and active links do not increase usage.

**Independent verification**: A free user with 0 templates creates one template, creates one active link, and an active count remains 1.

### Testing/testing for US1

- [X] T013 [P] [US1] Add backend tests for live-count `!IsArchived`, active link not counted and no ZZXPH1ZZ/ZZXPH2ZZ write in `Portal.Tests/Chats/FB022_ActiveChatQuotaServiceTests.cs`
- [X] T013a [P] [US1] Add backend tests for create/activate/deactivate/send chat link flows: operations with chat links are not checked, not checkedExpend and do not write counters/events for `QuotaKeys.ActiveChats`, and use only own link/message quotas in `Portal.Tests/ChatLinks/FB022_ChatLinkActiveChatsIsolationTests.cs`
- [X] T014 [P] [US1] Add controller/service test to successfully create within Free limit and default link templates only after quota allow in `Portal.Tests/Chats/FB022_ChatTemplateQuotaCreateTests.cs`
- [X] T015 [P] [US1] Add UI test for `/Chats/Create` under limit -> POST -> redirect `/Chats/Edit/{id}` to `Portal.UiTests/FB-022-chat-template-quotas.cs`
- [X] T015a [P] [US1] Update quota backend tests: ZZXPH0ZZ/ZZXPH1ZZ for `QuotaKeys.MonthlyMessages` without active assignmentvisible free fallback, create/read monthly counters/events and do not return `ConfigurationError` until the actual limit is exhausted.`Portal.Tests/Quotas/QuotaDecisionTests.cs` and `Portal.Tests/Quotas/QuotaConsumeTests.cs`
- [X] T015b [P] [US1] Add Chat AI acceptance test: owner without active assignment, Free `MonthlyMessages` configured, firstclient message and first assistant/initial question do not return `ChatSessionUserMessages.QuotaExhausted` and do not block the session in `Portal.Tests/ChatAi/FB022_ChatRuntimeFreeFallbackTests.cs`
- [X] T015c [P] [US1] Add UI acceptance trace for new/seeded user without active assignment: seed owner withoutactive assignment and with Free `MonthlyMessages`, create template within quota, create/open active chat link/session throughExisting helpers, send a first client message or run an initial assistant flow, make sure `The service usage limit has been exhausted` does notdisplayed and session not blocked in `Portal.UiTests/FB-022-chat-template-quotas.cs`

### Implementation of US1

- [X] T016 [US1] Implement effective plan resolution with default active free fallback and live active template count in `Portal/Services/Chats/ActiveChatQuotaService.cs`
- [X] T017 [US1] Implement let create snapshot for `ActiveChats` without reading / writing `QuotaUsageCounters` and `QuotaUsageEvents` in `Portal/Services/Chats/ActiveChatQuotaService.cs`
- [X] T017a [US1] Update runtime `QuotaService` effective plan resolution for `QuotaKeys.MonthlyMessages`: no active assignmentuse an active visible Free plan, save explicit assignment priority and missing/invalid Free plan or missing/negative`MonthlyMessages` limit configuration error to `Portal/Services/Quotas/QuotaService.cs`
- [X] T017b [US1] Make sure that runtime Free fallback does not create `UserPlanAssignment`, does not change billing lifecycle, and does not apply.`ActiveChats` monthly counter path; `ActiveChats` remains a separate state-based live-count service in `Portal/Services/Chats/ActiveChatQuotaService.cs`
- [X] T018 [US1] Integrate `IActiveChatQuotaService` into constructor `ChatsController` in `Portal/Controllers/ChatsController.cs`
- [X] T019 [US1] In `ChatsController.Create` POST after valid `ModelState` collect draft/create command and cause atomic quota create path without direct `_context.ChatTemplates.Add(template)` to guard in `Portal/Controllers/ChatsController.cs`
- [X] T020 [US1] Ensure that `_linkMessageTemplateService.EnsureDefaultTemplatesForChatAsync` is called only after successful quota-allowed atomic create result in `Portal/Controllers/ChatsController.cs`
- [X] T021 [US1] Add Serilog logging for allowed create, fallback Free applied and safe quota snapshot in `Portal/Services/Chats/ActiveChatQuotaService.cs`;Add sanitized runtime quota logs for successful Free fallback vs missing Free configuration to `Portal/Services/Quotas/QuotaService.cs`

**Checkpoint**: US1 operates and is validated independently.

---

## Phase 4: User History 2 - Block Creation Beyond the Limit (Priority: P1)

**Purpose**: The user cannot create an additional active template beyond the `ActiveChats` limit, including the crafted/stale POST and competitive requests.

**Independent verification**: A free user with 3 active templates cannot create a fourth; in parallel attempts, the final count does not exceed the limit.

### Testing/testing for US2

- [X] T022 [P] [US2] Add backend tests for over-limit block, missing Free fallback, missing/negative `ActiveChats` limit and zero limit to `Portal.Tests/Chats/FB022_ActiveChatQuotaServiceTests.cs`
- [X] T023 [P] [US2] Add concurrency test for 10 parallel create attempts at last slot in `Portal.Tests/Chats/FB022_ChatTemplateQuotaConcurrencyTests.cs`
- [X] T024 [P] [US2] Add UI test for direct `/Chats/Create` over limit blocked state and crafted/stale POST no-create behavior in `Portal.UiTests/FB-022-chat-template-quotas.cs`

### Implementation of US2

- [X] T025 [P] [US2] Add backend/controller security tests for `/Chats/Create`: authenticated-only access, missing/invalid anti-forgery on POST,and crafted other-owner request does not use or reveal another owner's count/limit in `Portal.Tests/Chats/FB022_ChatTemplateQuotaSecurityTests.cs`
- [X] T026 [US2] Implement atomic create guard that re-reads active count + effective limit and inserts `ChatTemplate(IsArchived=false)` inside one transaction/critical section in `Portal/Services/Chats/ActiveChatQuotaService.cs`
- [X] T027 [US2] Update `ChatsController.Create` GET for blocked state instead of editable create flow for over-limit/configuration error in `Portal/Controllers/ChatsController.cs`
- [X] T028 [US2] Update `ChatsController.Create` POST for safe blocked result/model-level error at over-limit/configuration error in `Portal/Controllers/ChatsController.cs`
- [X] T029 [US2] Save authenticated Identity owner scope, `[ValidateAntiForgeryToken]` on POST and order `ModelState` -> atomic quota create guard -> created result for `ChatsController.Create` in `Portal/Controllers/ChatsController.cs`
- [X] T030 [US2] Add a blocked state fields/messages to `ChatTemplateEditorViewModel` or separate create page view model to `Portal/Models/Chats/ChatTemplateViewModels.cs`
- [X] T031 [US2] Implement blocked UI without editable primary form in `Portal/Views/Chats/Create.cshtml`
- [X] T032 [US2] Add Serilog logging for quota blocked, missing Free plan, missing/negative limit and concurrency conflict in `Portal/Services/Chats/ActiveChatQuotaService.cs`

**Checkpoint**: US2 operates and is validated independently.

---

## Phase 5: User History 3 - Clear blocked state on `/Chats` (Priority: P1)

**Purpose**: The user sees the current usage/remaining on `/Chats`, disabled `New template` at the limit and can free the slot by archiving.

**Independent verification**: user over limit opens `/Chats`, sees the warning, existing templates remain available, archive one template re-enables create.

### Testing/testing for US3

- [X] T033 [P] [US3] Add backend/controller tests for `/Chats` quota summary under-limit, at-limit and over-limit legacy state in `Portal.Tests/Chats/FB022_ChatTemplateQuotaIndexTests.cs`
- [X] T034 [P] [US3] Add backend/controller test for archive decreases live count and unblocks create in `Portal.Tests/Chats/FB022_ChatTemplateQuotaCreateTests.cs`
- [X] T035 [P] [US3] Add UI tests for `/Chats` quota alert, disabled `New template`, existing templates editable and archive unblock in `Portal.UiTests/FB-022-chat-template-quotas.cs`
- [X] T036 [P] [US3] Add backend/controller security tests for `/Chats/Delete/{id}`: authenticated-only access, missing/invalid anti-forgery on POST, and other-owner template cannot be archived or counted in ZZXPH1Z

### Implementation of US3

- [X] T037 [US3] Replace Index model with page view model with templates + quota summary in `Portal/Models/Chats/ChatTemplateViewModels.cs`
- [X] T038 [US3] Update `ChatsController.Index` to build quota snapshot together with the list of non-archive templates in `Portal/Controllers/ChatsController.cs`
- [X] T039 [US3] Update `Portal/Views/Chats/Index.cshtml` to summary/alert quota on `UILib/metrics.html` and disabled `New template` at `UsedQuantity >= LimitValue`
- [X] T040 [US3] Save existing archive/delete confirmation dialog behavior in `Portal/Views/Chats/_Editor.cshtml`
- [X] T041 [ZUS3] Verify that `ChatsController.Delete` does not write `ActiveChats` counters/events and leaves existing non-deleted behavior in `Portal/Controllers/ChatsController.cs`Z
- [X] T042 [US3] Save authenticated Identity owner scope, `[ValidateAntiForgeryToken]` on archive/delete POST and safe not-found/forbidden behavior without disclosing other quota/template data to `Portal/Controllers/ChatsController.cs`
- [X] T043 [US3] Add safe user-facing messages for over-limit/configuration states through TempData/notification stack to `Portal/Controllers/ChatsController.cs`

**Checkpoint**: US3 operates and is validated independently.

---

## Phase 6: User History 4 - Correct `ActiveChats` bar on `/Usage` (Priority: P2)

**Purpose**: `/Usage` shows the same live active template count as enforcement and does not offer threshold subscriptions for `ActiveChats`.

**Independent verification**: user with 2 active and 1 archived template sees consumed 2 on `/Usage`; new UTC month does not reset count; `ActiveChats` is not in threshold options.

### Testing/testing for US4

- [X] T044 [P] [US4] Add tests for `UsageLimitOverviewService` ActiveChats live row, month boundary, hidden visibility and no counters/events dependency to `Portal.Tests/Usage/FB022_UsageActiveChatsTests.cs`
- [X] T045 [P] [US4] Add tests for `UsageLimitEligibilityService` and subscription validation rejecting `ActiveChats` in `Portal.Tests/Usage/FB022_UsageActiveChatsTests.cs`
- [X] T046 [P] [US4] Add UI tests for `/Usage` ActiveChats consumed/limit/remaining and no threshold option in `Portal.UiTests/FB-022-chat-template-quotas.cs`
- [X] T047 [P] [US4] Add seed/display metadata test for `UsageLimitDisplaySettings.ActiveChats` with `SupportsThresholdNotifications = 0` in `Portal.Tests/Chats/FB022_ActiveChatQuotaSchemaTests.cs`

### Implementation of US4

- [X] T048 [US4] `UsageLimitOverviewService` to inject/use `IActiveChatQuotaService` for `QuotaKeys.ActiveChats` limit rows in `Portal/Services/Usage/UsageLimitOverviewService.cs`
- [X] T049 [US4] Update `UsageLimitOverviewService` so `ActiveChats` row is visible when not hidden, uses live count, and has `IsThresholdEligible = false` in `Portal/Services/Usage/UsageLimitOverviewService.cs`
- [X] T050 [ZUS4] `UsageLimitEligibilityService` to exclude `QuotaKeys.ActiveChats` from eligible threshold limits in `Portal/Services/Usage/UsageLimitEligibilityService.cs`
- [X] T051 [US4] Update subscription validation path to reject crafted `ActiveChats` threshold requests in ZZXPH1Z
- [X] T052 [US4] Display seed row for `ActiveChats` with visible true and threshold false
- [X] T053 [ZUS4] `UsageLimitViewModels` do not need to persist schema changes and still render `ActiveChats` as quantitative limit row in `Portal/Models/Usage/UsageLimitViewModels.cs`

**Checkpoint**: US4 operates and is validated independently.

---

## Main article: Polish & Cross-Cutting Concerns

**Appointment**: Final check, documentation and closeout.

- [X] T054 Update `specs/FB-022-chat-template-quotas/quickstart.md` with actual commands/filters and inspection results
- [X] T055 [P] Check the absence of new EF migrations and schema objects for FB-022 in ZZXPH0Z
- [X] T056 [P] Check that `.env.example` does not require changes for FB-022; no file changes
- [X] T057 [P] Check the absence of secrets, connection strings, prompt text, transcripts, link tokens and excess PII in new logs/messages; no file changes
- [X] T058 Run backend tests `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB022"|ActiveChat|UsageLimit|ChatTemplate|QuotaDecision|QuotaConsume|ChatRuntimeFreeFallback" -p:StaticWebAssetsEnabled=false`; no file changes
- [X] T059 Run build `dotnet build Portal.sln`; if `Database.sqlproj` tooling is not available, lock fallback `dotnet build Portal/Portal.csproj --no-restore -v minimal`; no file changes
- [X] T060 Check readiness `GET http://localhost:64921/Chats`; if Portal is not running, pick up `docker compose -f Util/docker-compose.yml up --build -d`; no file changes
- [X] T061 Run UI tests `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FB_022_chat_template_quotas`; no file changes
- [X] T062 If the compose stack was raised only for UI tests, stop `docker compose -f Util/docker-compose.yml down`; no file changes
- [X] T063 Check UI manually: desktop/mobile `/Chats`, `/Chats/Create`, `/Usage`, empty/error states, no overlaps, keyboard access for primary actions; no file changes
- [X] T064 UILib references without copied demo dependencies; no file changes
- [X] T065 Database seed/sync plan: `ActiveChats` 3/10/50 and display metadata threshold disabled in `Database/dbo/PostDeployment/SeedSettings.sql`
- [X] T066 After successful checks, update exactly the `FB-022` string from `[ ]` to `[x]` in `docs/Feature-Backlog.md`
- [X] T067 Check that `docs/Feature-Backlog.md` no longer contains the open string `FB-022`; no file changes
- [X] T068 Check `git status --short` and prepare the final commit only with FB-022 files; no file changes

---

## Dependencies and implementation

- Phase 1 Setup -> Phase 2 Foundation -> user stories.
- US1 is MVP and must complete before US2 because it introduces the quota service and allowed create path.
- US2 depends on US1 service integration and adds block/concurrency behavior.
- US3 depends on US1/US2 snapshot behavior and adds `/Chats` summary/unblock UX.
- US4 depends on the shared quota service from US1 and can run after Foundation + US1; it does not depend on US2/US3 UI except for final integration.
- Final phase runs after selected user stories; full FB-022 closeout requires US1-US4.

## Parallel Execution Examples

### Setup/Foundation

```text
T003 and T004 can run in parallel.
T009, T010 and T011 can be created in parallel after T005-T007 define names/contracts.
```

### US1

```text
T013, T014 and T015 can be written in parallel before implementation.
T018 can start after T006 and before T016 if constructor signatures are stable.
```

### US2

```text
T022, T023, T024 and T025 can be written in parallel.
T027 and T031 can be worked together after T030 defines blocked state fields.
```

### US3

```text
T033, T034, T035 and T036 can be written in parallel.
T039 can proceed after T037 defines the page model and T038 supplies snapshot data.
```

### US4

```text
T044, T045, T046 and T047 can be written in parallel.
T048 and T050 touch different services and can proceed in parallel after T016.
```

## Implementation Strategy

### MVP first

1. Complete Phase 1 and Phase 2.
2. Complete US1 to enforce allowed create behavior and prove live-count semantics.
3. Run US1 backend/UI checks before adding block UX.

### Incremental delivery

1. Add US2 to guarantee over-limit and concurrency safety.
2. Add US3 to make blocked state understandable on `/Chats`.
3. Add US4 to align `/Usage` and threshold rules.
4. Run final build/backend/UI/database/observability checks.
5. Close `FB-022` in `docs/Feature-Backlog.md` only after all checks pass.

## Notes

- Do not add EF migrations or Code First schema workflow.
- Do not add a new `ChatTemplate.Status` or dedicated active chat counter table.
- Do not write `QuotaUsageCounters` or `QuotaUsageEvents` for `QuotaKeys.ActiveChats`.
- Runtime `QuotaService` Free fallback for `MonthlyMessages` is required for the new-user end-to-end path; do not implement it by hardcoding limits, creating static config, or silently assigning paid/default plans during registration.
- Do not add a new sidebar/topbar item.
- Do not add new UI framework, icon pack or frontend build pipeline.
- Keep Playwright browser launch centralized in `Portal.UiTests/UiBrowserLauncher.cs`.
