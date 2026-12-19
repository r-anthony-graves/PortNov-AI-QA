# Bugfix specification: FIX-086 Empty Create System Prompt

**Feature Branch**: `FIX-086-empty-create-system-prompt`
**Created.**: 2026-07-26
**Status**: Draft
**Input description**: Remove the default system prompt so that the new chat template field is empty.

## Purpose and boundaries

- **Purpose of the user script**: A user creating a new chat template sees an empty `System Prompt` field and chooses whether to type manually or load a saved/system template.
- **Outside the region**: System Templates catalog seed, user template CRUD, Edit page persistence, savevalidation, runtime AI orchestration, inline help, onboarding copy, tabs, Database schema, env configuration, new UIframework/pipeline.Z
- **User roles affected**: Authorized user of Portal.
- **BRD compliance**: `docs/Product.Name-BRD.md`, set up AI chat and prompt-based intake for MVP.
- **backlog correspondence**: `docs/Feature-Backlog.md` items `FB-005`, `FB-059`, `FB-060`; bugfix tracked as `FIX-086`.
- **Backlog closeout**: not applicable to backlog feature
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md` item `FIX-086`, status open until pre/post UI trace and checks complete.
- **Git workflow**: dedicated branch `FIX-086-empty-create-system-prompt` created before backlog/spec/tests/production changes; final commit `fix(FIX-086): empty create system prompt` is required.
- **MVP/US market/out-of-scope check**: in-scope MVP prompt setup polish; no market-specific regulated behavior change.

## Current defect

- **Observable behavior**: `ChatsController.Create` initializes `SystemPrompt` from `ChatTemplateDefaults.SystemPrompt`, so `/Chats/Create` displays a prefilled `General - Contact request` prompt after `FIX-085`.
- **Expected behaviour**: `/Chats/Create` renders `SystemPrompt` as an empty textarea; required validation remains responsible for preventing save without a prompt.
- **Reproducibility**: always on the create page when the user is allowed to create a chat template.
- **Influence on the user/business**: users may accidentally start from a generic prompt instead of consciously choosing a prompt or writing one.
- **Probable area of failure**: `Portal/Controllers/ChatsController.cs` GET Create model initialization and regression tests that asserted the old default.
- **Pre-fix UI evidence**: add `Portal.UiTests/FIX-086-empty-create-system-prompt.cs`; filter `FullyQualifiedName~FIX_086_empty_create_system_prompt`; expected fail because create page still contains the `General - Contact request` text.

## UI, navigation and coordination

- **Pages affected**: `Chat Templates -> Create`.
- **Shapes affected**: Chat Template editor form, `System Prompt` field default value only.
- **Affected tables/lists**: Nope.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: No; owner requested empty field.
- **Selected and agreed decision**: remove create-page System Prompt prefill while keeping catalog selectors available.
- **UILib reference examples**: no new UI pattern; existing editor pattern from `UILib/form_markdown.html` remains unchanged.
- **Component style**: existing Razor/Bootstrap Markdown editor and INSPINIA layout are reused without visual changes.
- **Portal UI Conventions**: no tabs/confirmation/notification changes.

## User scenarios and verification

### User Story 1 - Empty create prompt (Priority: P1)

Chat template and sees an empty System Prompt field.

**Why is this a priority?**: This is the only requested behavior change.

**Independent verification**: open `/Chats/Create` as a user allowed to create templates and assert `textarea[name='SystemPrompt']` is empty.

**Acceptance scenarios**:

1. **Dano.** Authorized Portal user has created quota, ** when** user opens `/Chats/Create`, ** Then ** System Prompt is empty.
2. **Dano.** create page opens with empty System Prompt, ** when** user submits without entering prompt, **then** existing required validation prevents save.
3. **Dano.** user manually enters or loads a prompt before saving, ** when ** template is saved, ** then ** Portal persists the final prompt string.

### Border cases

- Create page quota-blocked state must remain unchanged.
- System Templates/User Templates catalog lookup failures must not write fallback text into System Prompt.
- Existing `General - Contact request` system template remains available in the selector.
- Existing edit page must continue to render the saved prompt for existing templates.

## Requirements

### Functional requirements

- **FR-001**: Portal MUST render empty `SystemPrompt` for `GET /Chats/Create`.
- **FR-002**: Portal MUST keep `SystemPrompt` required on POST create/edit.
- **FR-003**: Create/Edit POST flows MUST continue to persist the final user-edited prompt string.
- **FR-004**: System Templates catalog seed, selector ordering and user template behavior MUST remain unchanged.
- **FR-005**: Obsolete UI regression from `FIX-085` MUST be updated or replaced so the current suite reflects the new owner decision.

### Authorization and security

- **AUTH-001**: no new roles/policies; create page remains authenticated and owner-scoped through existing controller flow.
- **AUTH-002**: no new POST/state-changing action.
- **AUTH-003**: no Identity API changes.

### Data and models

- **Substances**: existing `ChatTemplate` and `SystemPromptTemplate`.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: no new data source; create page no longer consumes default prompt constant.
- **Business settings/tariffs/limits**: no quota behavior change.
- **File configuration**: Nope.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **SQL security bindings: not applicable.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: No need.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: It doesn't apply.
- **Checking plan after schema sync**: It doesn't apply.

## Observations and errors

- **Logated events**: existing create/update logs remain sufficient; prompt body is not added to logs.
- **Runtime service debug panel**: not used.
- **User errors**: existing required-field validation remains the user-facing error when saving without System Prompt.
- **Developer/operational errors**: focused tests verify empty create default and catalog availability.

## Criteria for success

- **SC-001**: Create page System Prompt textarea is empty before user action.
- **SC-002**: Focused UI test fails pre-fix and passes post-fix.
- **SC-003**: Focused backend tests and Portal build pass; no Database schema/env changes are introduced.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore`.
- **Backend checks**: `Portal.Tests` focused tests for create GET empty default and create POST persistence/validation.
- **UI checks**: `Portal.UiTests/FIX-086-empty-create-system-prompt.cs`, desktop viewport via `UiBrowserLauncher`.
- **Pre-fix UI Verification for Bugfix**: run focused FIX-086 UI test before production code changes; expected fail on non-empty System Prompt.
- **Post-fix UI Verification for Bugfix**: rerun same focused UI test after fix and record pass in `quickstart.md`.
- **Git branch/commit for bugfix**: branch `FIX-086-empty-create-system-prompt`; final commit `fix(FIX-086): empty create system prompt`.
- **Launching UI tests**: check `http://localhost:64921/Chats`; if needed run `docker compose -f Util/docker-compose.yml up --build -d`; then `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_086_empty_create_system_prompt`.
- **Testing `.env.example`**: It doesn't apply.
- **Database checks**: no schema change; diff scan only.
- **Feature Backlog Closeout: Not applicable.

## Assumptions

- The owner's request applies only to the create-page field default, not to deleting system template catalog records.
- The existing required validation message/behavior is acceptable when saving an empty System Prompt.
