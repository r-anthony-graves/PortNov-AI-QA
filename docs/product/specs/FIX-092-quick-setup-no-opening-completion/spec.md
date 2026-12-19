# Bugfix specification: FIX-092 Quick Setup no opening/completion messages

**Feature Branch**: `FIX-092-quick-setup-no-opening-completion`  
**Created.**: 2026-08-14  
**Status**: Draft  
**Input description**: “Quick Setup for chat that Bot initiates creates opening and completion message; remove this autocomplete”

## Purpose and boundaries

- **Purpose of the user script**: authorized Portal user creates a Bot-initiated Chat Template through Quick Setup without the wizard inventing opening/completion message copy.
- **Outside the region**: changing normal `Chat Templates` editor behavior, ChatWebApp runtime behavior for templates that already have opening/completion messages, default link creation, email/SMS link notification templates, Database schema, env configuration or navigation.
- **User roles affected**: Authorized user of Portal.
- **BRD compliance**: `docs/Product.Name-BRD.md`, MVP template setup and public link creation flow.
- **backlog correspondence**: `docs/Feature-Backlog.md` item `FB-071: Quick Setup agent`; bugfix tracked as `FIX-092`.
- **Backlog closeout**: not applicable to backlog feature
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md` item `FIX-092`, open until pre/post UI trace, focused backend tests, builds and final commit complete.
- **Git workflow**: dedicated branch `FIX-092-quick-setup-no-opening-completion` created before backlog/spec/tests/production changes; final commit `fix(FIX-092): quick setup no opening completion` is required.
- **MVP/US market/out-of-scope check**: in-scope MVP Quick Setup data-quality correction; no market-specific regulated behavior change.

## Current defect

- **Observable behavior**: selected-template Quick Setup creates a Bot-initiated `ChatTemplate` with generated `OpeningMessage` and `CompletionMessage`; custom LLM draft can also return these fields for `DialogInitiator=Bot`.
- **Expected behaviour**: all Quick Setup-created templates with `DialogInitiator=Bot` persist empty `OpeningMessage` and `CompletionMessage`; the user can still edit them later in `Chat Templates` if needed.
- **Reproducibility**: consistently in selected System Template flow after choosing a template, entering a chat title, confirming setup and inspecting the created template.
- **Influence on the user/business**: wizard-generated copy can change the first/last client-facing chat experience without explicit user intent and makes generated templates less predictable.
- **Probable area of failure**: `QuickSetupAgentOrchestrator.BuildSelectedTemplateDraft`, `QuickSetupAgentResponseParser` and `QuickSetupArtifactFinalizer`.
- **Pre-fix UI evidence**: add `Portal.UiTests/FIX-092-quick-setup-no-opening-completion.cs`; filter `FullyQualifiedName~FIX_092_quick_setup_no_opening_completion`; expected fail before production fix because the created template stores non-empty `OpeningMessage` and `CompletionMessage`.

## UI, navigation and coordination

- **Pages affected**: `Quick Setup` as the reproduction path; no visual UI change.
- **Shapes affected**: existing Quick Setup selected-template chat title and confirmation flow.
- **Affected tables/lists**: none.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: none.
- **UI alternatives that require harmonization**: none; owner requested removal of generated opening/completion messages.
- **Selected and agreed decision**: Quick Setup will clear opening/completion fields for Bot-initiated drafts before persistence; existing Chat Templates editor remains able to set them manually later.
- **UILib reference examples**: `UILib/chat_view.html`; existing Quick Setup chat panel remains unchanged.
- **Component style**: existing `_Layout`, `_Navigation`, ibox, Bootstrap and scoped Quick Setup JS are unchanged.
- **Portal UI Conventions**: no tabs, modal confirmation or notification pattern changes.

## User scenarios and verification

### User history 1 - Clean Bot template defaults (Priority: P1)

User creates a Bot-initiated template through Quick Setup and the created template has no generated opening or completion messages.

**Why is this a priority?**: this protects the client-facing opening/closing chat copy from wizard-generated defaults.

**Independent verification**: run selected-template Quick Setup to confirmation, then inspect the created `ChatTemplate` in the test DB and assert `DialogInitiator=Bot`, `OpeningMessage=null` and `CompletionMessage=null`.

**Acceptance scenarios**:

1. **Dano.** a selected System Template Quick Setup flow is ready for confirmation, ** when** user confirms setup, **then** created `ChatTemplate.OpeningMessage` and `ChatTemplate.CompletionMessage` are empty.
2. **Dano.** a custom-description Quick Setup model response includes opening/completion fields while `dialogInitiator=Bot`, ** when** Quick Setup parses/finalizes the draft, **then** these fields are ignored and not persisted.

### Border cases

- Manual edits in the main `Chat Templates` UI can still set opening/completion messages.
- Non-Quick Setup templates that already have opening/completion messages remain unchanged.
- Default public chat link creation remains unchanged.
- Email/SMS link notification templates are unrelated and remain available for send-link workflows.

## Requirements

### Functional requirements

- **FR-001**: Quick Setup selected System Template drafts with `DialogInitiator=Bot` MUST set `OpeningMessage` and `CompletionMessage` to null.
- **FR-002**: Quick Setup custom-description parsed drafts with `DialogInitiator=Bot` MUST clear `openingMessage` and `completionMessage` even if the model returns them.
- **FR-003**: Quick Setup finalization MUST normalize Bot-initiated drafts before creating `ChatTemplate` so stale serialized drafts cannot persist generated opening/completion messages.
- **FR-004**: Existing `Chat Templates` editor behavior and non-Quick Setup template persistence MUST remain unchanged.

### Authorization and security

- **AUTH-001**: no new roles/policies; `/QuickSetup` remains `[Authorize]`.
- **AUTH-002**: existing CSRF-protected Quick Setup POST flow remains unchanged.
- **AUTH-003**: no Identity API changes.

### Data and models

- **Substances**: existing `QuickSetupConversation`, `ChatTemplate`, `ChatLink`.
- **Changes to ApplicationDbContext/EF Core models**: no changes.
- **Source of business data**: existing MS SQL tables.
- **Business settings/tariffs/limits**: no change.
- **File configuration**: no env changes.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **SQL security bindings: not applicable; no SQL users/logins/role memberships.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: No need.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: It doesn't apply.
- **Checking plan after schema sync**: It doesn't apply.

## Observations and errors

- **Logated events**: existing Quick Setup finalization logs remain sufficient; no new logging is needed for this normalization.
- **Runtime service debug panel**: not used.
- **User errors**: unchanged.
- **Developer/operational errors**: focused backend/UI regression catches the persistence contract.

## Criteria for success

- **SC-001**: Pre-fix UI test fails on non-empty generated opening/completion messages and post-fix UI test passes.
- **SC-002**: Focused backend Quick Setup tests verify selected-template, parser and finalizer normalization.
- **SC-003**: Portal build and UI test project build pass; no Database/env changes are introduced.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore`.
- **Backend checks**: focused `Portal.Tests` Quick Setup parser/finalizer tests.
- **UI checks**: `Portal.UiTests/FIX-092-quick-setup-no-opening-completion.cs`, desktop viewport, selected-template confirmation, DB assertion for created `ChatTemplate`.
- **Pre-fix UI Verification for Bugfix**: run focused FIX-092 UI test before production code changes; expected fail on non-empty opening/completion fields.
- **Post-fix UI Verification for Bugfix**: rerun the same focused UI test after fix and record pass in `quickstart.md`.
- **Git branch/commit for bugfix**: branch `FIX-092-quick-setup-no-opening-completion`; final commit `fix(FIX-092): quick setup no opening completion`.
- **Launching UI tests**: check `http://localhost:64921/Chats`; if needed run `docker compose -f Util/docker-compose.yml up --build -d`; then `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_092_quick_setup_no_opening_completion`; stop compose stack if it was started only for this run.
- **Testing `.env.example`**: It doesn't apply.
- **Database checks**: no schema change; run source diff/no-schema check.
- **Feature Backlog Closeout: Not applicable.

## Assumptions

- Quick Setup-generated chats should let the runtime ask its first assistant question instead of forcing a static opening message.
- Existing templates created before the fix are not backfilled by this code change.
- Default link notification templates are not the reported opening/completion messages and remain out of scope.
