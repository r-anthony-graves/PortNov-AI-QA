# Specification of the feature: Deletion of advanced scripts

**Feature Branch**: `FB-028-remove-advanced-scenarios`  
**Created.**: 2026-05-13  
**Status**: Draft  
**Input description**: You need to cut out all advanced scenario functionality:structured fields and their collection, as well as branching with conditions in the Advanced block. Before starting work, it is criticalPrepare regression UI tests for all simple chat functionality using LLM prompt. Before the changesYou need to agree on the composition of the tests and run them.

## Purpose and boundaries

- **Purpose of the user script**: the chat template owner must configure and run AI chat only through simpleprompt flow: `System prompt` with `Dialog instructions` and `Extraction rules` without strict required fields, validation/retry collection state and conditional branchRules from Advanced Mode.
- **Outside the region**: new external API/export/webhook, tariff changes, new provider settings, new dashboard, new delivery channels, hybrid operator mode, AI scoring/ranking, direct billing, native mobile app, EF migrations.
- **User roles affected**: Authorized Portal user as chat template owner; ChatWebApp end client as simple AI dialogue participant; administrator/developer only for secure diagnosis.
- **BRD compliance**: `docs/Product.Name-BRD.md`, Sections 1 Brief Summary, 2 Description of the Problem, 3.1 Main User, 4 ReviewSolutions", 5.0 "General architectural requirements", 5.2.1 "Basic parameters", 5.4 "AI-dialog engine", 6.2 US-003 and 6. 3US-011. The BRD Requirements for Mandatory Fields and Conditional Logic are revised for the MVP as Removable Advanced Framework.
- **backlog correspondence**: `docs/Feature-Backlog.md`, item `ZFB-028: Delete advanced scripts; the feature changes the solutions of `FB-024` and `FB-027`, leaving simple prompt as the only MVP way to configure AI chat.
- **Bug Backlog Compliance**: It doesn't apply.
- **MVP/US market/out-of-scope check**: the feature is included in the MVP as a simplification of the product for the US market: the user must runAI-chat via prompt without complex constructor strict fields/branches. UI copy and default prompt examples remainBusiness-facing English with US phone/date/USD examples.

## Clarifications

### Session 2026-05-13

- Q: What to show in Portal Sessions `Collected fields` when simple business JSON is not yet ready or extraction failed? A: Show `Unknown`.

## UI, navigation and coordination * (required for UI changes) *

- **Pages affected**: existing `Portal /Chats/Create` and `/Chats/Edit/{id}` pages; existing ChatWebApp runtime pages; existing Portal session list/detail views displaying collected fields/progress.
- **Shapes affected**: chat template editor; advanced controls for required fields and conditional branch rules; possible hidden inputs/server-side binders for `AdvancedFeaturesEnabled`, `RequiredFields` and branch rule actions.
- **Affected tables/lists**: required fields list, conditional branch rules list, Portal Sessions `Collected fields` and progress display.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Not expected.
- **UI alternatives that require harmonization**: resolved 2026-05-13: owner chose full removal of Advanced tab from Create/Edit UI.
- **Selected and agreed decision**: delete Advanced tab entirely from Create/Edit chat template UI. The user should notsee transitional read-only/empty Advanced surface; old deep links/hash/query references to advanced tab must land safely on theremaining editor surface without blank/broken UI.
- **Component style**: any remaining elements must use existing `_Layout`, `_Navigation`, `_TopNavbar`, Bootstrap/INSPINIA`ibox`, `form-group`, `form-control`, `btn`, `table/table-responsive` and Font Awesome; no new frontend ZZXPH9Z packages are added.
- **Portal UI Conventions**: `docs/Portal-UI-Conventions.md` is complied with. If Advanced tab is removed, tab state/history handling should not be left behind.Broken anchors. If destructive cleanup action appears in the UI, it must use shared confirmation dialog.However, it is preferable not to add a new cleanup UI within FB-028.

## User scripts and check *(required)*

### User Story 1 - Configure chat only with simple prompt (Priority: P1)

The authorized user creates or edits the chat template and works only with the basic template/link settings.system prompt. Required fields, strict validation/retry collection and conditional branch rules are not available as user-generatedAdvanced flow.

**Why is this a priority?**: This is the direct removal of a complex advanced builder that no longer needs to define the MVP setting of the chat.

**Independent verification**: open the Create/Edit template and verify that the user cannot add the required field,enable advanced mode or create conditional branch rule; template is saved and runs simple chat basedprompt.

**Acceptance scenarios**:

1. **Dano.** The user opens `/Chats/Create`, **When** the page is loaded, **then** he sees system prompt with simpleprompt sections and cannot see or use controls for advanced required fields and conditional branches.
2. **Dano.** the user opens the existing template, ** when** template contains legacy advanced records, **then** editor does not drop and does not offer to enable strict collection/branching.
3. **Dano.** The user saves template, ** when ** prompt is filled, ** then ** template is saved without the required fields/branch rules as mandatory conditions for starting the chat.

---

### User Story 2 - Simple ChatWebApp continues to work via LLM prompt (Priority: P1)

The end client opens the public link, passes the password gate if necessary, sees the opening behavior according toinitiator, sends messages, receives AI responses and saves transcript/current simple business JSON over `Extraction rules`, without strictfield values and branch activation.

**Why is this a priority?**: Before removing advanced functions, you need to prove that the basic simple chat flow does not regress.

**Independent verification**: feature-specific Playwright UI tests create simple templates with LLM promptpublic ChatWebApp scenarios and check transcript, assistant replies, reload, password gate, attachments-safe behaviorwhere applicable, current collected data rendering and completion state.

**Acceptance scenarios**:

1. **Dano.** Simple template with `Dialog instructions` and `Extraction rules`, ** when** the client sends a fact message, **then** ChatWebApp shows the client message, reply and saves transcript.
2. **Dano.** simple template specifies JSON shape in `Extraction rules`, ** when** client provides name/email/query, **then** PortalSessions shows simple collected data from prompt-based business JSON and does not show internal metadata.
3. **Dano.** Simple session reboots, ** when** the client returns via the same link/session cookie, **then** transcript and the ability to continue chat are saved.
4. **Dano.** Simple session does not have current business JSON, JSON is not yet ready or extraction failed, **when**The user opens Portal Sessions list/detail, then ** collected data/progress is displayed as `Unknown`.

---

### User Story 3 - Advanced runtime no longer affects sessions (Priority: P1)

The system must not create or update `ChatSessionFieldValues`, perform validation loop over legacy required fields, activate conditional branches, or block completion/open chat due to legacy advanced settings.

**Why is this a priority?**: UI removal is not enough; runtime should not leave behind hidden advanced logic that changes the behavior of simple chat.

**Independent verification**: pre-change baseline captures the behavior of template/session with legacy required fields and branch rulesuntil the circuit is removed. After destructive schema removal, the check is changed to no advanced schema/model/runtime references.no creation of strict values/branch activations and correct operation of Portal/ChatWebApp on a clean simple-only circuit.

**Acceptance scenarios**:

1. **Dano.** pre-change baseline contains template with legacy required fields, ** when** the client writes a message, ** then** baseline fixes that simple flow should not depend on strict values.
2. **Dano.** pre-change baseline contains legacy branch rules, ** when** the client reports a value that was previouslyactivated the branch, **then ** baseline captures the expected simple-only result before removing the branch.
3. **Dano.** post-change schema/model cleanup is done, ** when ** ChatWebApp and Portal Sessions work with simple-only data,**Then** advanced tables/models/routes is missing, strict values are not created, branch flow does not start, and Portal displaysSimple business JSON or `Unknown`.

---

### User Story 4 - Reconcile and run simple UI regression to changes (Priority: P0)

Before any production changes, the team must agree on the composition of feature-specific UI-regression tests.Add/update them to `Portal.UiTests`, run on the current implementation and save the baseline result. Only after that can youStart removing advanced functions.

**Why is this a priority?**: The user has explicitly indicated that regression safety net for simple chat via LLM prompt is critical and should be ready for changes.

**Independent verification**: prior to changing Portal/ChatWebApp/Database production files, there is an agreed test list, feature-specifictest class in `Portal.UiTests`, `dotnet test ... --filter ...` command executed, result and blockers recorded in spec/quickstart or subsequent planartifacts.

**Acceptance scenarios**:

1. **Dano.** The owner has agreed on a list of tests, **when** test class is added, **then** all tests use `UiBrowserLauncher` and do not call `playwright.Chromium.LaunchAsync(...)` directly.
2. **Dano.** Portal is available on `http://localhost:64921/Chats`, **When ** starts agreed filter, ** then ** regression tests pass or fix pre-change failures/blockers before production changes.
3. **Dano.** agreed test baseline not received, ** when ** `/speckit.plan` or implementation begins, ** then ** the work is blocked until the result is obtained or the owner-approved exception.

### Border cases

- Existing templates/sessions contains legacy required fields, branch rules, field values or advanced flag to schema cleanup:pre-change baseline captures safe simple behavior; post-change checks are performed on clean simple-onlyNo advanced schema/model/runtime references.
- A URL with query/hash pointing to the legacy Advanced tab should not leave the user on the broken/blank state.
- Prompt without `Extraction rules` should continue simple chat fallback without runtime crash.
- LLM provider returns malformed/markdown-wrapped JSON: previous successful simple state and transcript are not erased.
- Simple session without current business JSON with pending extraction or failed extraction should show `Unknown`Portal Sessions collected/progress UI, do not hide transcript or display internal error details.
- Password-protected reusable link and one-time/open-count behavior should not regress due to deletion of advanced.
- Bot-initiated opening message should not be duplicated on reload.
- Client-initiated simple chat must remain empty/open until the first customer message.
- Attachments UI and transcript rendering should remain stable for simple chat where existing attachment feature is enabled.
- Structured logs must not contain raw transcript, full business JSON, contact details, provider secrets, password values/hashes or PII-heavy extracted data.

## Requirements * (required)*

### Functional requirements

- **FR-001**: The system MUST remove the user ability to enable `AdvancedFeaturesEnabled` for chat templates.
- **FR-002**: The system MUST remove the user's ability to create, edit or delete required fields as part of the chat template configuration.
- **FR-003: The system MUST remove the user's ability to create, edit, deactivate or execute conditional branch rules.
- **FR-004**: Runtime ChatWebApp MUST use simple prompt flow as the only supported dialog mode for new and existing templates.
- **FR-005**: Runtime MUST NOT create new `ChatSessionFieldValues` based on legacy required fields after FB-028.
- **FR-006**: Runtime MUST NOT activate branch-dependent fields or change completion/open state based on legacy conditional branch rules after FB-028.
- **FR-007: Existing simple prompt section parsing and LLM-assisted business JSON collection MUST be saved for simple chats.
- **FR-008**: Portal Sessions MUST display simple collected data from current prompt-based business JSON where available and must not expose internal metadata.
- **FR-009**: Existing legacy advanced data MUST be handled safely until cleanup via pre-change baseline.The destructive schema removal system MUST work on a simple-only circuit without advanced schema/model/runtime references and do not mixLegacy strict values with simple business JSON.
- **FR-009a**: Portal Sessions MUST show `Unknown` for simple collected data/progress if current business JSON is missing, pending or extraction failed.
- **FR-010**: Before changing the production code, the command must agree on the composition of simple-chat UI-regression tests.Add/update feature-specific tests to `Portal.UiTests` and execute an agreed filter on the current baseline.
- **FR-011**: All new/modified UI tests MUST run the browser via `Portal.UiTests/UiBrowserLauncher.cs`.
- **FR-012**: The implementation MUST NOT add a new visible extraction prompt textarea or a new navigation item.
- **FR-013**: The implementation MUST NOT add new secret/bootstrap variables unless explicitly required by an approved plan.

### Authorization and security

- **AUTH-001**: Only an authenticated chat template owner can change template prompt/link settings through existing Identity ownership checks.
- **AUTH-002**: All state-changing Portal activities require antiforgery validation and server-side ownership validation.
- **AUTH-003: The end client remains anonymous and does not receive Portal owner data, extraction diagnostics, legacy advanced settings or internal metadata.
- **AUTH-004**: Operations with users/roles are not added; ASP.NET Core Identity boundaries are retained.
- **AUTH-005: Provider output is considered untrusted; JSON ZZXPH0Z for simple business data must remain safe and logs must remain PII-safe.

### Data and models

- **Substances**: `ChatTemplate`, `ChatLink`, `ChatSession`, `ChatMessage`, simple current structured state/business JSON, final summary. Legacy advanced entities include `ChatTemplateRequiredField`, `ChatTemplateConditionalBranchRule`, `ChatTemplateConditionalBranchRuleField`, `ChatSessionFieldValue`.
- **Changes to ApplicationDbContext/EF Core models**: resolved 2026-05-13: owner chose immediate removal of advanced EF/Database model/schema objects and legacy advanced data as part of FB-028.
- **Source of business data**: Common MS SQL database via EF Core runtime data access for Portal and ChatWebApp.
- **Business settings/tariffs/limits**: No new tariffs or limits are added.
- **File configuration**: No new connections/secrets are expected; `.env.example` must remain unchanged unless the plan reveals a new bootstrap key.

### Database and Database Project

- **Affected Database Project Objects**: delete advanced schema objects and references: `ChatTemplateRequiredFields`, `ChatTemplateConditionalBranchRules`, `ChatTemplateConditionalBranchRuleFields`, `ChatSessionFieldValues`, `ChatTemplates.AdvancedFeaturesEnabled` and related indexes/constraints/FKs. Exact SQL object names must be confirmed in plan.
- **Expected schema diff**: destructive schema removal is approved for FB-028; diff must be explicit, limited to advanced strict fields/branching objects, and must not remove simple prompt, links, transcript, simple structured state or final summary storage.
- **Transfer/backfill/cleanup of data**: legacy advanced rows/values are deleted with removed objects; no backfill/archive is required. Before applying schema cleanup, pre-change simple UI baseline must be recorded and plan must list impacted objects.
- **Risks of deleting/changing existing data**: removing advanced tables/columns is destructive and can delete legacy template configuration/session field values; ignoring data avoids immediate data loss but leaves unused schema.
- **Remote target database for sync**: development/test MS SQL target current Portal/compose environment or coordinated remote target project when executing schema compare/sync.
- **Checking plan after schema sync**: Check no EF migrations, expected schema diff only, confirmed cleanup result, successful simple-only reads for templates/sessions, and no remaining advanced schema/model/runtime references.

## Observations and errors

- **Logated events**: simple prompt chat started, simple structured collection completed/failed safely, legacy advanced data ignored, legacy advanced route/action blocked if still reachable, schema cleanup result if approved.
- **User errors**: Portal shows validation/operation errors via existing notification stack; ChatWebApp shows safe generic errors without provider details.
- **Developer/operational errors**: Serilog captures template/session identifiers, result category, mode/simple-only path and error category without raw transcript, full JSON, contact details, secrets or provider keys.

## Success criteria * (required)*

### Measurable results

- **SC-001: 100% agreed pre-change simple-chat UI regression tests have a recorded baseline result before production-code changes begin.
- **SC-002**: You can create and save a simple prompt chat template in under 2 minutes without interacting with Advanced settings.
- **SC-003**: 100% new templates use simple prompt flow; no new template can enable advanced strict collection through Portal UI.
- **SC-004**: 100% tested ChatWebApp simple scenarios keep transcript, assistant response, reload continuation and prompt-based structured state behavior.
- **SC-005**: 100% post-change checks confirm advanced schema/model/runtime references are absent and no strict field values or branch activations can be created after FB-028.
- **SC-006**: 100% tested Portal Sessions views render simple collected data without internal metadata and without horizontal overflow on desktop/mobile.
- **SC-006a**: 100% tested simple sessions without available current business JSON display `Unknown` in Portal Sessions collected/progress UI.
- **SC-007**: 100% security/logging checks show no raw transcript, full business JSON, provider secrets, password values/hashes or PII-heavy extracted data in structured logs.
- **SC-008**: 100% Database review checks match the owner-approved schema/data decision and do not use EF migrations.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal.sln`; if Database/SSDT tooling blocks full solution build, record the blocker and run relevant .NET project builds.
- **Backend checks**: after planning, update/remove tests for simple-only runtime selection, no strict field values, no branch activation, simple business JSON persistence, legacy advanced data safe handling, ownership/antiforgery checks and logging redaction.
- **UI checks**: proposed feature-specific regression test class `Portal.UiTests/FB-028-remove-advanced-scenarios.cs` must be agreed and run before production changes. Proposed coverage:
  1. Create/Edit simple template: default prompt sections, no usable advanced controls, save without required fields.
  2. ChatWebApp client-initiated simple flow: first message, assistant reply, transcript persistence, reload remains open.
  3. ChatWebApp bot-initiated simple flow: opening message appears once, no duplicate on reload.
  4. Simple LLM extraction flow: prompt `Extraction rules` produce current business JSON; Portal Sessions list/detail show business fields and hide `missingFields`/`isComplete`.
  5. Legacy advanced data ignored in pre-change baseline; post-change equivalent verifies advanced schema/model/runtime references are absent and simple-only runtime cannot create strict `ChatSessionFieldValues` or activate branch flow.
  6. Password-protected simple link: password gate still works and then opens the same simple chat flow.
  7. Mobile/desktop layout: ChatWebApp and Portal Sessions have no horizontal overflow or overlapping controls.
- **Post-change UI checks**: After deleting advanced add/update check that simple sessions without availablecurrent business JSON render `Unknown` in Portal Sessions collected/progress UI, password gate/open-count behavior remains stable, andattachments-safe transcript rendering does not regress where the existing attachment feature is enabled.
- **Reconciling UI tests before changes**: resolved 2026-05-13: owner approved the full proposed 7-test pre-change regression set as mandatory.
- **Launching UI tests**: check the `GET http://localhost:64921/Chats`; if the Portal is not running, raise the `docker compose -f Util/docker-compose.yml up --build -d` stack, wait for the `/Chats`, run the `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB028"`, then stop the compose stack if it was raised only for the test.
- **Pre-change baseline rule**: test class and agreed filter must be run before modifying Portal/ChatWebApp/Database production files for FB-028; failures/blockers must be recorded with diagnostics path.
- **Pre-change baseline result**: 2026-05-13 approved baseline filter `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB028_RemoveAdvancedScenarios"` is executed after starting compose stack;result `Passed: 7, Failed: 0, Skipped: 0`, duration `1 m 5 s`. Prior to this, the first run revealed test-only locator/timeout issues, they were fixed withoutChanges to the production code, then the baseline went completely. Compose stack stopped via `docker compose -f Util/docker-compose.yml down`.
- **Testing `.env.example`**: Unless implementation adds a new configuration variable.
- **Database checks**: owner resolved destructive removal on 2026-05-13; schema compare/sync plan must confirm only approved advanced objects are removed, no EF migrations are added, retained simple tables remain, and no unexpected destructive diff is present.

## Assumptions

- FB-028 relies on completed FB-005, FB-006, FB-007, FB-008, FB-024 and FB-027.
- Simple prompt sections `### Dialog instructions ###` and `### Extraction rules ###` remain the supported user-facing configuration model.
- LLM-assisted simple business JSON collection remains in scope; only advanced strict fields/branching are being removed.
- Existing tests in `Portal.UiTests/FB-024-simple-ai-advanced.cs`, `Portal.UiTests/FB-027-incremental-structured-data.cs`, `Portal.UiTests/FIX-003-structured-extraction-json-failures.cs` and `Portal.UiTests/FIX-005-chatwebapp-bot-opening-message.cs` provide useful patterns but FB-028 must have its own filterable regression suite.
