# Tasks: FB-065 Branding client chat

**Input data**: Design documents from `specs/FB-065-chat-branding/`
**Preconditions**: [plan.md](plan.md), [spec.md](spec.md), [research.md](research.md), [data-model.md](data-model.md), [contracts/chat-branding-contract.md](contracts/chat-branding-contract.md), [quickstart.md](quickstart.md)

**Tests**: mandatory because the feature changes schema, EF/data access, authorization/capability, file validation/storage, ChatWebApp runtimerendering and portal UI. Backend tests go to `Portal.Tests`; Playwright UI tests go to `Portal.UiTests/FB-065-chat-branding.cs` and must use `Portal.UiTests/UiBrowserLauncher.cs`.

## Format: '[ID] [P?] [Story] Description'

- **[P]**: You can run in parallel if the files are different and there is no dependency.
- **[Story]**: user story label (`US1`, `US2`, `US3`, `US4`) is indicated only in user stories phases.
- Each task contains an exact path to the file or explicitly states that the files do not change.

## Phase 1: Setup (General Training)

**Appointment**: Confirm context and record local reference points without changing behavior.

- [x] T001 Verify the feature/spec/planZ context for `FB-065-chat-branding` in `specs/FB-065-chat-branding/spec.md`, `specs/FB-065-chat-branding/plan.md` and `AGENTS.md` without changing files
- [x] T002 [P] Verify Portal tab/notification/confirmation conventions in `docs/Portal-UI-Conventions.md`, `UILib/tabs.html`, `UILib/form_basic.html` and `UILib/buttons.html` without copying demo dependencies
- [x] T003 [P] Compare existing Webhooks disabled entitlement pattern in `Portal/Views/Chats/_WebhooksTab.cshtml`, `Portal/Services/EventNotifications/EventWebhookSettingsService.cs` and `Portal/Controllers/ChatsController.cs`
- [x] T004 [P] Compare current ChatWebApp logo/CSS runtime points in `ChatWebApp/Pages/Link.cshtml`, `ChatWebApp/Pages/Link.cshtml.cs` and `ChatWebApp/wwwroot/css/chat.css`
- [x] T005 [P] Verify existing storage registration/configuration for app-managed files in `Portal/Services/Attachments/FileSystemAttachmentStorage.cs`, `Portal/Program.cs` and `ChatWebApp/Program.cs`

---

## Phase 2: Foundational (Blocking Preconditions)

**Appointment**: add a common DB/EF/service framework that all user stories need.

**Critical: You cannot start a user story work until this phase is complete.

- [x] T006 Create SQL table object `dbo.ChatTemplateBrandingSettings` with FK/index/constraints in `Database/dbo/Tables/ChatTemplateBrandingSettings.sql`
- [x] T007 Add `dbo/Tables/ChatTemplateBrandingSettings.sql` as Build Include in `Database/Database.sqlproj` without SQL users/logins/role memberships
- [x] T008 [P] Add schema tests for branding table constraints and sqlproj include in ZZXPH0Z
- [x] T009 Create EF entity `ChatTemplateBrandingSetting` and navigation property on `ChatTemplate` in `Portal/Models/Chats/ChatTemplateModels.cs`
- [x] T010 Sync EF mapping/DbSet for `ChatTemplateBrandingSettings` in `Portal/Data/ApplicationDbContext.cs`
- [x] T011 [P] Create shared result/contracts for branding operations in `Portal/Services/Chats/IChatTemplateBrandingServices.cs`
- [x] T012 Create `ChatTemplateBrandingCapabilityService` using existing `PlanCapabilities.ChatBranding` in `Portal/Services/Chats/ChatTemplateBrandingCapabilityService.cs`
- [x] T013 [P] Create branding logo metadata/storage abstraction over existing app-managed storage root in `Portal/Services/Chats/ChatTemplateBrandingLogoStorage.cs`
- [x] T014 [P] Image dimension reader skeleton for PNG/JPEG/GIF in `Portal/Services/Chats/ChatTemplateBrandingImageMetadataReader.cs`
- [x] T015 Create color/readability helper skeleton for ChatWebApp CSS variables in `Portal/Services/Chats/ChatTemplateBrandingPresentationService.cs`
- [x] T016 Branding services in DI for Portal and ChatWebApp in `Portal/Program.cs` and `ChatWebApp/Program.cs`
- [x] T017 [P] Add reusable FB065 backend test data helpers in `Portal.Tests/Chats/FB065_ChatTemplateBrandingTestData.cs`
- [x] T018 Add reusable FB065 UI test seed/cleanup helpers in `Portal.UiTests/FB-065-chat-branding.cs`

**Checkpoint: DB/EF/service skeleton is ready, user stories can be implemented.

---

## Phase 3: User Story 1 - Set up Chat Branding (Priority: P1)

**Purpose**: A user with available `ChatBranding` capability saves the square logo and optional colors, sees the saved state in Portal, and an active ChatWebApp shows custom branding.

**Independent verification**: seed user with Business plan saves valid square PNG/JPEG/GIF and colors via `Branding`, then active chat state shows custom logo 50x50 px and selected backgrounds; partial fields use defaults.

### Tests / Verification for User History 1

- [x] T019 [P] [US1] Add backend tests for enabled save, partial customization, individual clear and persistent tab model in `Portal.Tests/Chats/FB065_ChatTemplateBrandingSettingsTests.cs`
- [x] T020 [P] [US1] Backend tests for ChatWebApp active-state branding presentation and defaults for missing fields in `Portal.Tests/Chats/FB065_ChatTemplateBrandingRuntimeTests.cs`
- [x] T021 [P] [US1] Add Playwright enabled branding workflow test in `Portal.UiTests/FB-065-chat-branding.cs`
- [x] T022 [US1] Prepare manual desktop/mobile/no-overlap verification notes for enabled branding flow in `specs/FB-065-chat-branding/quickstart.md`

### Implementation of user history 1

- [x] T023 [P] [US1] Add Portal branding tab/input/view models in `Portal/Models/Chats/ChatTemplateViewModels.cs`
- [x] T024 Implement `ChatTemplateBrandingSettingsService.BuildTabAsync`, `BuildUnsavedTabAsync`, `SaveAsync` and `ClearFieldAsync` for enabled owner templates in `Portal/Services/Chats/ChatTemplateBrandingSettingsService.cs`
- [x] T025 [US1] Approved-logo storage read/write with safe object keys and no user-facing object key exposure in `Portal/Services/Chats/ChatTemplateBrandingLogoStorage.cs`
- [x] T026 [US1] Readable foreground/border derivation for custom backgrounds in ZZXPH0Z
- [x] T027 [US1] Add branding service dependency, hydration and disabled fallback stubs to `Portal/Controllers/ChatsController.cs`
- [x] T028 [US1] Add `SaveBranding` and `ClearBrandingField` POST actions with antiforgery/owner redirect to `tab=branding` in `Portal/Controllers/ChatsController.cs`
- [x] T029 [US1] Add `Branding` tab header and pane partial include in `Portal/Views/Chats/_EditorTabs.cshtml`
- [x] T030 [US1] Add `tab=branding` URL synchronization and save-button form switching where needed in `Portal/Views/Chats/_EditorScripts.cshtml`
- [x] T031 [US1] Create enabled-state branding form/preview/individual clear controls in `Portal/Views/Chats/_BrandingTab.cshtml`
- [x] T032 [US1] Add branding runtime contract fields to `Portal/Models/ChatSessions/ChatSessionContracts.cs`
- [x] T033 [US1] Resolve active chat branding only for `State == "chat"` in `ChatWebApp/Services/ChatSessions/ChatSessionService.cs`
- [x] T034 [US1] Map branding runtime model into page model in `ChatWebApp/Models/ChatPageViewModels.cs` and `ChatWebApp/Pages/Link.cshtml.cs`
- [x] T035 [US1] Render custom logo/CSS variables only for active custom branding in `ChatWebApp/Pages/Link.cshtml`
- [x] T036 [US1] Adjust ChatWebApp CSS variables/header logo fit/no-overlap rules in `ChatWebApp/wwwroot/css/chat.css`
- [x] T037 [US1] Add sanitized Serilog events for branding save/clear/runtime fallback in `Portal/Services/Chats/ChatTemplateBrandingSettingsService.cs` and `ChatWebApp/Services/ChatSessions/ChatSessionService.cs`

**Checkpoint**: US1 is functional and verifiable independently for an enabled Business user.

---

## Phase 4: User History 2 - Restrict branding tariff (Priority: P1)

**Purpose**: A user without `ChatBranding` sees the tab and understandable blue banner, but cannot change settings via UI or direct POST; ChatWebApp uses defaults if capability is disabled.

**Independent verification**: seed user with Free/Pro opens `Branding`; tab visible, controls disabled, banner shown; direct POST rejected and saved settings are not applied in active ChatWebApp.

### Tests / Verification for User History 2

- [x] T038 [P] [US2] Backend tests for capability disabled direct POST rejection and no data mutation in `Portal.Tests/Chats/FB065_ChatTemplateBrandingCapabilityTests.cs`
- [x] T039 [P] [US2] Backend tests for runtime default branding when existing settings remain but capability disabled in `Portal.Tests/Chats/FB065_ChatTemplateBrandingRuntimeTests.cs`
- [x] T040 [US2] Playwright disabled banner/controls test for Free/Pro plan in `Portal.UiTests/FB-065-chat-branding.cs`

### Implementation of user history 2

- [x] T041 [US2] Enforce `ChatBranding` capability in all branding save/clear/reset service paths in `Portal/Services/Chats/ChatTemplateBrandingSettingsService.cs`
- [x] T042 [US2] Populate `CapabilityEnabled`, `CanEditBranding` and Webhooks-style disabled reason in `Portal/Services/Chats/ChatTemplateBrandingSettingsService.cs`
- [x] T043 [US2] Render `alert alert-info` disabled banner and disable all state-changing controls in `Portal/Views/Chats/_BrandingTab.cshtml`
- [x] T044 [US2] Ensure direct POST rejection uses safe TempData/redirect behavior in `Portal/Controllers/ChatsController.cs`
- [x] T045 [US2] Enforce capability-aware runtime default fallback in `ChatWebApp/Services/ChatSessions/ChatSessionService.cs`
- [x] T046 [US2] Add sanitized entitlement-blocked logging without file contents in `Portal/Services/Chats/ChatTemplateBrandingSettingsService.cs`

**Checkpoint**: US2 independently proves entitlement UI, POST and runtime enforcement.

---

## Phase 5: User history 3 - Validate the logo (Priority: P2)

**Purpose**: unsupported, empty, over-1-MB, corrupted or non-square logo uploads are rejected with safe user errors and no persisted invalid branding.

**Independent verification**: backend and UI tests submit valid and invalid PNG/JPEG/GIF files; invalid files are rejected, valid square animated GIF container dimensions are accepted.

### Tests / Verification for User History 3

- [x] T047 [P] [US3] Add unit tests for PNG/JPEG/GIF signature and dimensions reader in `Portal.Tests/Chats/FB065_ChatTemplateBrandingImageMetadataReaderTests.cs`
- [x] T048 [P] [US3] service/controller validation tests for invalid logo cases and no persistence in `Portal.Tests/Chats/FB065_ChatTemplateBrandingValidationTests.cs`
- [x] T049 [US3] Playwright invalid logo upload error test in `Portal.UiTests/FB-065-chat-branding.cs`

### Implementation of user history 3

- [x] T050 [US3] Implement PNG IHDR, GIF logical screen descriptor and JPEG SOF dimension parsing in `Portal/Services/Chats/ChatTemplateBrandingImageMetadataReader.cs`
- [x] T051 [US3] Implement file type, empty file, 1 MB size and corruption validation in `Portal/Services/Chats/ChatTemplateBrandingSettingsService.cs`
- [x] T052 [US3] Enforce square dimensions and accept square animated GIF container dimensions in `Portal/Services/Chats/ChatTemplateBrandingSettingsService.cs`
- [x] T053 [US3] Return safe ModelState/TempData validation messages without storage details in `Portal/Controllers/ChatsController.cs`
- [x] T054 [US3] Ensure invalid logo uploads never write binary metadata/object key in `Portal/Services/Chats/ChatTemplateBrandingLogoStorage.cs`
- [x] T055 [US3] Add sanitized validation-rejected logging with reason category/content type/byte size/dimensions in `Portal/Services/Chats/ChatTemplateBrandingSettingsService.cs`

**Checkpoint**: US3 independently proves logo validation and safe failure behavior.

---

## Phase 6: User Story 4 - Reset branding (Priority: P2)

**Purpose**: owner can reset all branding to defaults through a shared confirmation dialog; cancel keeps settings unchanged.

**Independent verification**: after saving custom logo/colors, `Reset all` + OK clears branding and active ChatWebApp returns default logo/colors; cancel/close/Escape/backdrop leaves settings unchanged.

### Tests / Verification for User History 4

- [x] T056 [P] [US4] Add backend reset tests for clearing only branding data and preserving template/link/session/event/webhook/billing data in `Portal.Tests/Chats/FB065_ChatTemplateBrandingResetTests.cs`
- [x] T057 [US4] Playwright reset confirmation OK/cancel/Escape/backdrop test in `Portal.UiTests/FB-065-chat-branding.cs`

### Implementation of user history 4

- [x] T058 [US4] Implement `ResetAsync` clearing logo and colors in `Portal/Services/Chats/ChatTemplateBrandingSettingsService.cs`
- [x] T059 [US4] Add `ResetBranding` POST action with antiforgery and `tab=branding` redirect in `Portal/Controllers/ChatsController.cs`
- [x] T060 [US4] Add `Reset all` form/button using shared `data-confirm-form` confirmation dialog in `Portal/Views/Chats/_BrandingTab.cshtml`
- [x] T061 [US4] Ensure reset/default runtime fallback in active ChatWebApp rendering in `ChatWebApp/Services/ChatSessions/ChatSessionService.cs`
- [x] T062 [US4] Implement safe best-effort orphan logo cleanup/retention handling for replaced/reset logos in `Portal/Services/Chats/ChatTemplateBrandingLogoStorage.cs`

**Checkpoint**: US4 independently proves reset behavior and confirmation cancel safety.

---

## Final Phase: Polish and Cross-cutting Concerns

**Appointment**: Final check, documentation of results and closeout.

- [x] T063 [P] Check not to direct Playwright launch outside `Portal.UiTests/UiBrowserLauncher.cs` with `rg "Chromium.LaunchAsync" Portal.UiTests` without changing files
- [x] T064 [P] Check no secrets/storage roots/object keys in user-facing UI and logs by reviewing `Portal/Views/Chats/_BrandingTab.cshtml`, `Portal/Controllers/ChatsController.cs`, `Portal/Services/Chats/ChatTemplateBrandingSettingsService.cs`, `Portal/Services/Chats/ChatTemplateBrandingLogoStorage.cs` and `Portal/Services/Chats/ChatTemplateBrandingPresentationService.cs`
- [x] T065 `.env.example` remains unchanged unless a new storage env var was actually introduced in `.env.example`
T066 Perform backend tests `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB065"|ChatTemplateBranding|ChatBranding"` and record result in `specs/FB-065-chat-branding/quickstart.md`
- [x] T067 App-only builds `dotnet build Portal/Portal.csproj --no-restore` and `dotnet build ChatWebApp/ChatWebApp.csproj --no-restore`; do not use `dotnet build Portal.sln` as full-solution validation because `Database.sqlproj` requires SSDT
- [x] T068 `MSBuild.exe Portal.sln /restore:false` with Visual Studio MSBuild/SSDT for Database/full solution validation and record result in `specs/FB-065-chat-branding/quickstart.md`
- [x] T069 Check readiness `http://localhost:64921/Chats`; if needed start `docker compose -f Util/docker-compose.yml up --build -d` and record whether compose was started in `specs/FB-065-chat-branding/quickstart.md`
- [x] T070 UI tests `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FB_065_chat_branding` and record result in `specs/FB-065-chat-branding/quickstart.md`
- [x] T071 If the compose stack was raised for tests only, stop `docker compose -f Util/docker-compose.yml down` and record cleanup result in `specs/FB-065-chat-branding/quickstart.md`
- [x] T072 Perform manual UI verification for desktop/mobile, empty/default/error states, no overlap, keyboard access and readable colors in `specs/FB-065-chat-branding/quickstart.md`
- [x] T073 Portal UI conventions and UILib conformance for tabs/forms/buttons/confirmation/notifications in `docs/Portal-UI-Conventions.md`, `UILib/tabs.html`, `UILib/form_basic.html`, `UILib/buttons.html` and implementation files without changing UILib
- [x] T074 Database schema compare/sync plan for remote target DB, expected table/FK/index/constraints and absence of SQL security bindings in `Database/Database.sqlproj` and `Database/dbo/Tables/ChatTemplateBrandingSettings.sql`
- [x] T075 accepted/rejected/reset/entitlement/storage fallback events are logged and logs omit raw bytes/secrets/physical paths in `Portal/Services/Chats/ChatTemplateBrandingSettingsService.cs` and `ChatWebApp/Services/ChatSessions/ChatSessionService.cs`
- [x] T076 After successful checks update exactly `FB-065` from `[ ]` to `[x]` in `docs/Feature-Backlog.md`; if blocked, leave `[ ]` and record blocker in `specs/FB-065-chat-branding/quickstart.md`
- [x] T077 Check final git diff/status includes only feature-related files in `.specify/feature.json`, `AGENTS.md`, `docs/Feature-Backlog.md`, `specs/FB-065-chat-branding/`, `Database/`, `Portal/`, `ChatWebApp/`, `Portal.Tests/` and ZZXPH8Z without changing files

---

## Dependencies and implementation

- **Phase 1 Setup: no dependencies.
- **Phase 2 Foundational**: depends on Phase 1 and blocks all user stories.
- **US1 (Phase 3)**: dependent on Foundation; delivers enabled Business branding path and core runtime rendering.
- **US2 (Phase 4)**: depends on Foundation and shares Portal tab/service files with US1; can be validated independently with disabled plan after tab skeleton exists.
- **US3 (Phase 5)**: depends on Foundation and logo save path; extends validation/error behavior.
- **US4 (Phase 6)**: depends on Foundation and persisted branding path; can be tested independently after custom settings exist.
- **Final Phase**: after selected user story scope and before final commit/closeout.

## Parallel Execution Examples

### US1

```text
T019 [US1] backend settings tests
T020 [US1] runtime tests
T021 [US1] UI test skeleton
T023 [US1] Portal view models
```

### US2

```text
T038 [US2] capability direct POST tests
T039 [US2] runtime fallback tests
```

### US3

```text
T047 [US3] image metadata reader tests
T048 [US3] service/controller validation tests
```

### US4

```text
T056 [US4] reset backend tests
```

## Implementation strategy

### MVP first

1. Complete Phase 1.
2. Complete Phase 2.
3. Complete US1 and US2 together, because both are P1 and entitlement enforcement is required for safe release.
4. Run backend/UI checks for US1/US2 before moving to P2.

### Incremental delivery

1. Foundation ready: schema/EF/service contracts compile.
2. US1: enabled save/display/partial/clear path.
3. US2: disabled tariff enforcement in UI/POST/runtime.
4. US3: harden logo validation and safe errors.
5. US4: reset all and confirmation safety.
6. Final phase: full checks, schema sync review, UI verification, Feature Backlog closeout.

## Notes

- Do not add EF migrations or Code First schema workflow.
- Do not add SQL Server users/logins/role memberships to `Database.sqlproj` Build/DACPAC/schema sync.
- Do not add a new UI framework, icon pack or frontend build pipeline.
- Do not store uploaded logo binaries in tracked `wwwroot`.
- `LogoStoredObjectKey`, physical storage path or raw exception details to Portal or ChatWebApp users.
- If a new storage env var becomes necessary, update `.env.example` with safe placeholder in the same implementation.
