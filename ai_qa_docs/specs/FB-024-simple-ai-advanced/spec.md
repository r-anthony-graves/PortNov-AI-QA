# Specification of the feature: Simplified configuration of AI chat and advanced mode

> **SUPERSED BY FB-028 (2026-05-13)**: simple prompt sections remain
> Advanced tab, `Enable advanced features`, required fields
> strict collection and branching removed from MVP. For new features, use
> Simple prompt flow and `ChatSessionStructuredDataState`.

**Feature Branch**: `FB-024-simple-ai-advanced`  
**Created.**: 2026-05-05  
**Status**: Draft  
**Input description**: "ZFB-024: Simplified configuration of AI chat and advanced mode. Make system prompt with sections`Dialog instructions` and `Extraction rules` are the main way to configure simple chats; transfer required fields and branching to optionalAdvanced tab with `Enable advanced features` switch, where advanced settings take precedence over prompt for rigorous data collection.

## Clarifications

### Session 2026-05-05

- Q: How to account for the US market in FB-024? A: Interface, default prompt template, helper text, validation examples andsummary labels remain in English and take into account US regional expectations: US phone, US-friendly date examplesUSD/budget wording, English business-facing copy.
- Q: Do I need to migrate old chat and information collection data? A: No. Early development of ZZXPH0ZAllows clearing of old runtime chat/intake data instead of migration/backfill; UI/runtime should gracefully handle missingOld data without crashes.

## Purpose and boundaries

- **Purpose of the user script**: an authorized Portal user must quickly configure a simple AI chat via oneSystem prompt template, where the `Dialog instructions` section controls the dialogue, and the `Extraction rules` section controls the final summaryExtraction: Strictly required fields, validation, and branching remain available only as optional advanced mode.
- **Outside the region**: full session browsing dashboard (`FB-010`), email notifications and webhooks nChat template (`FB-012`, `FB-013`), dialog export (`FB-036`), attachments (`FB-009`), campaigns (`FB-015+`Z), hybridOperator mode (`FB-011`), CRM/webhook mapping from summary to external systems, editable separate extraction prompt UIoutside one system prompt textarea, AI scoring/ranking, legal CCPA/HIPAA expertise and migration/backfill of old runtimechat/intake data.
- **User roles affected**: Authorized user Portal as the owner of the chat template; end client without registration, passing public chat; administrator only for diagnosis without a new UI.
- **BRD compliance**: `docs/Product.Name-BRD.md` Sections 1 Brief Summary, 2 Description of the Problem, 3.1 Main User, 4 Reviewsolutions", 5.0 "General architectural requirements", 5.2.1 "Basic parameters", 5.4 "AI dialogue engine", 6.2 US-003/US-004/US-005 and 6.5US-018/US-019 in terms of transcript/collected data.
- **backlog correspondence**: `docs/Feature-Backlog.md`, `ZFB-024: Simplified configuration of AI chat and advanced mode.
- **MVP/US market/out-of-scope check**: the feature is included in the MVP as a UX simplification of the main value of Product.Name: create an AI chat in a few monthsminutes without the feeling of a complex shape designer. Interface, default prompt template, helper/error text and summary labelsremain in English and take into account regional market expectations: US phone formats, US-friendly date examples,USD/budget wording and English business-facing copy. Ficha doesn't add out-of-scope elements of BRD: team accounts.native application, direct billing, formal SLA or AI scoring/ranking.

## UI, navigation and coordination * (required for UI changes) *

- **Pages affected**: existing chat template creation/editing pages in Portal; existing public `ChatWebApp` runtime without a new page.
- **Shapes affected**: the chat template form receives an updated default system prompt template with sections `### Dialog instructions ###` and`### Extraction rules ###`; existing controls required fields and branch rules are placed in the `Advanced` tab; `Branches` tabIt is renamed `Advanced`.
- **Affected tables/lists**: Existing lists of required fields and branch rules in the editor are displayed in the `Advanced` tab; when `Enable advanced features` is off, they are visible but not available for change.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization: no; owner agrees one prompt textarea system instead of twoSingle areas, prompt sections as a stable template, Advanced tab instead of Branches tab, visible read-only advancedControls with toggle off.
- **Selected and agreed decision**: the basic setup of a simple chat is done via the system prompt template with twosections; `Enable advanced features` is deactivated by default for new templates; existing templates do not require migration/backfill andreceive default off if there is no explicit stored value; advanced controls remain visible, but read-only/disabledUI copy and prompt template are written in English for the US market.
- **Component style**: use existing `_Layout`, `_Navigation`, `_TopNavbar`, chat template editor tabs, Bootstrap/INSPINIA`ibox`, `form-group`, `form-control`, `btn`, `table/table-responsive` and Font Awesome; no new frontend ZZXPH9Z packages are added.
- **Portal UI Conventions**: tabs follow `docs/Portal-UI-Conventions.md` and current ZZXPH1ZZ/save/update; state-changing save/update operations useexisting redirect/notification stack; destructive operations in Advanced tab use shared confirmation dialog, not nativeZZXPH3ZZ/ZZXPH4ZZ.ZZ

## User scripts and check *(required)*

### User Story 1 - Configure a simple AI chat via prompt sections (Priority: P1)

The authorised user creates or edits the chat template and sees one main prompt textarea system witha template divided into `Dialog instructions` and `Extraction rules`. He describes how the assistant should conduct a dialogue and what should get into the conversation.Complete summary without setting up required fields and branches.

**Why is this a priority?**: This is the main UX goal of the feature: to remove the feeling of an overloaded designer and make the creation of a simple chat fast.

**Independent verification**: Create a new chat template, leave advanced features off, fill in prompt sections and save template; make sure the required fields/branches is not needed to run simple chat.

**Acceptance scenarios**:

1. **Dano.** The user opens the creation of a new chat template, ** when** the form is displayed for the first time, ** then** system prompt contains the template with sections `### Dialog instructions ###` and `### Extraction rules ###`, and `Enable advanced features` is turned off.
2. **Dano.** The user saves template with advanced mode turned off, ** when dialog and extraction instructions are filled in prompt, ** then ** template is saved without required fields and branch rules.
3. **Dano.** The user has deleted or renamed section headings, ** when ** template is used in simple runtime,**The system then applies fallback: all prompt is used as dialog context, and summary extraction gets all of it.prompt as guidance without crashing runtime.

---

### User Story 2 - Use simple summary extraction instead of strict fields (Priority: P1)

The end client runs a chat set up in simple mode. Assistant conducts conversation on `Dialog instructions`, transcript is savedAs a source of truth, and after completion, the system creates a final business-facing summary based on transcript and`Extraction rules`.

**Why is this a priority?**: Without summary extraction, simple mode will replace structured fields with raw transcript only; the platform user needs a compact summary of the collected requirements.

**Independent verification**: go to simple template public chat before completion; check that transcript is savedstrict `ChatSessionFieldValues` are not created for disabled advanced mode and session summary contains customer/request/contact/budget/timeline/next step or notes missinginformation.

**Acceptance scenarios**:

1. **Dano.** simple template with advanced mode turned off, ** when** the client completes the dialogue, ** then** the system stores transcript and generates a summary from transcript with `Extraction rules` in mind.
2. **Dano.** `Extraction rules` requires you to extract the name, contact, request, budget, and timeline, **when** some information is missing from transcript, **then** the summary clearly reflects the missing information and does not make up facts.
3. **Dano.** summary extraction temporarily ended in error, **when** session is completed, **then** transcriptThe error is logged securely and the summary can be regenerated later without being re-generated.Passing a chat by the client.

---

### User Story 3 - Manage strict collection in Advanced tab (Priority: P2)

A user who needs deterministic validation, required fields and conditional branches includes `Enable advanced features` in thetab `Advanced`. Once enabled, advanced controls become editable and runtime uses strict collection.priority over prompt in terms of data collection.

**Why is this a priority?**: existing required fields/branching remain important for complex intake flows, CRM-ready data and validation to be tested.

**Independent verification**: Open the editor, enable `Enable advanced features`, add the required field and branch rule, chat and make sure strict collection/validation/branching works and takes precedence over conflicting prompt instructions about data collection.

**Acceptance scenarios**:

1. **Dano.** advanced mode is turned off, ** when** the user views the `Advanced` tab, **then** required fields and branch rules are visible, but add/edit/delete controls are not available.
2. **Dano.** The user includes `Enable advanced features`, ** when ** it saves template, **then** required fields and branch rules become active for runtime and editable in the UI.
3. **Dano.** prompt asks to collect `name` and `phone`, and advanced required fields ask `email` and `budget`, ** when**advanced mode enabled, **then** runtime must strictly collect `email` and `budget`; tone/business context from promptIt continues to apply.

---

### User Story 4 - Securely open templates after clearing old runtime data (Priority: P3)

Existing or remaining after cleanup templates open and work without mandatory migration runtime chat/intakedata. If an explicit advanced flag is not saved for template, the system treats it as disabled. If the old sessions,messages, field values, summaries or branch/field records are cleared or partially missing, Portal and runtime showSafe empty/disabled states instead of errors.

**Why is this a priority?**: The project is at an early stage of development; it is quicker and safer to clear incompatible old runtime/intake data than to migrate, but the interface should not fall on incomplete data.

**Independent verification**: clear old runtime chat/intake data or open template with an incomplete set of linked datarecords; make sure that template editor, Advanced tab, and public runtime do not drop, but show empty/read-only/disabled states overfeature rules.

**Acceptance scenarios**:

1. **Dano.** existing template has required fields, but does not have explicit advanced flag, ** when** the user opens the editor after release, ** then** `Enable advanced features` is turned off, and existing fields are visible read-only.
2. **Dano.** existing required fields are displayed read-only, ** when** the user turns on advanced mode and saves template, ** then** fields become editable and runtime is used.
3. **Dano.** old sessions/messages/field values/summaries are cleaned or partially missing, ** when** user opens template editoror launches a new chat session, the interface does not drop and simple runtime starts without migrating old data.

### Border cases

- Prompt does not contain one or both section headings: runtime must use fallback without save error and without runtime crash.
- Prompt contains repeatable section headings: the system must apply a predictable parsing rule and not mix dialog/extraction instructions randomly.
- `Extraction rules` is asked to retrieve data that is not in transcript: the summary should mark missing information, not generate fictitious values.
- Advanced mode is turned off, but the database has the required fields/branches: they must not create `ChatSessionFieldValues`, activate branch rules or block completion.
- Advanced mode is enabled, but required fields are blank: runtime remains prompt-first on the dialog, but advanced tab is available; no fields is a mistake in itself.
- Advanced mode is enabled, but branch rule refers to a remote/unavailable field: save/execution must be blocked by server-side validation or safely skipped with logging.
- Old runtime chat/intake records are cleared or partially missing: Portal and ChatWebApp must show safe empty/unavailable states and not require migration.
- Summary extraction failure should not change transcript, block client from completed screen, or trigger duplicate completion side effects.
- Prompt injection from the end client must not change the extraction output contract, disclose internal prompts, owner identifiers, secrets or diagnostic details.
- Complete transcript bodies, extracted contact data and PII must not be included in structured logs.

## Requirements * (required)*

### Functional requirements

- **FR-001: The system MUST make system prompt the primary way to configure simple chat behavior for templates with `Enable advanced features` off.
- **FR-002**: Default system prompt for new templates MUST contain stable sections `### Dialog instructions ###` and `### Extraction rules ###`.
- **FR-003**: Runtime simple mode MUST use `Dialog instructions` for dialogue; if the section is missing, use all prompt as dialog instructions.
- **FR-004**: Runtime simple mode MUST use `Extraction rules` as guidance for post-completion summary extraction; if the section is missing, use all prompt as extraction guidance.
- **FR-005: The system MUST store transcript as the source of truth for simple mode regardless of the summary extraction result.
- **FR-006: The system MUST create and save a business-facing session summary for completed simple-mode sessions based on transcript, system prompt and extraction rules.
- **FR-007: Session summary MUST explicitly separate extracted facts from missing information and must not invent facts that are not in transcript.
- **FR-008**: The system MUST rename the `Branches` tab to `Advanced` to chat template editor.
- **FR-009**: The system MUST move the required fields controls to the `Advanced` tab next to branch rules.
- **FR-010**: The `Advanced` tab MUST contain a `Enable advanced features` switch.
- **FR-011**: For new templates, `Enable advanced features` MUST be turned off by default.
- **FR-012**: For templates without stored explicit advanced flag, the system MUST treat advanced mode as off without mandatory data migration/backfill.
- **FR-013**: Advanced mode required fields and branch rules MUST be visible in UI, but add/edit/delete controls MUST be disabled/read-only.
- **FR-014**: When advanced mode is turned off, runtime MUST NOT create strict required field runtime values.validation loop by required fields, activate branch rules or block completion due to existing fields/branches.
- **FR-015**: When advanced mode required fields are enabled, validation, retry/criticality rules and branching must take precedence over prompt instructions for strict collection flow.
- **FR-016**: Advanced mode prompt system must continue to apply tone, business context, general behavior and non-conflicting dialog instructions.
- **FR-017**: The system MUST allow advanced mode to be turned on/off only by the chat template owner and maintain this state together with template.
- **FR-018**: The system MUST support existing templates with previously created required fields/branch rules without removing these settings when advanced mode is turned off.
- **FR-019**: UI MUST use existing Portal tab, notification and confirmation dialog conventions.
- **FR-020**: The system MUST NOT add a separate visible extraction prompt textarea to the primary UI within FB-024.
- **FR-021: The system MUST log summary extraction of lifecycle and failures without raw transcript body, contact data, secrets or password metadata.
- **FR-022**: Interface text, default prompt template, helper/error text and summary labels for FB-024 MUST be in English and take into account US regional expectations.
- **FR-023**: As part of the implementation of FB-024, controlled cleanup of old runtime chat/intake data is allowed withoutSHOULD gracefully handle missing old sessions, messages, field values, summaries and relatedcollection records.

### Authorization and security

- **AUTH-001**: Only an authenticated chat template owner can change system prompt, advanced flag, required fields and branch rules.
- **AUTH-002**: All state-changing Portal actions for template/advanced settings require antiforgery validation and server-side ownership checks.
- **AUTH-003: The end client remains anonymous and does not have access to Portal Owner Data, Advanced Settings, Extraction Rules Output Format Internals or Diagnostics.
- **AUTH-004**: Summary extraction output is considered AI-generated and untrusted; display/export future features should consider that source of truth is transcript.
- **AUTH-005**: Prompt construction and logging shall not disclose secrets, password values/hashes, owner private identifiers, raw provider keys or PII-heavy transcript/extracted values in structured logs.

### Data and models

- **Substances**: `ChatTemplate` receives advanced mode; system prompt remains the text source of prompt sections.ZZXPH1ZZ/equivalent summary entity stores the final simple-mode summary, status/timestamps/error metadata for extraction; `ChatSessionFieldValue` remains strictAdvanced-mode entity and does not use simple mode. Old runtime `ChatSession`, `ChatMessage`, `ChatSessionFieldValue`, summary/intake records canbe cleared as part of the implementation without backfill.
- **Changes to ApplicationDbContext/EF Core models**: Add/reflect advanced flag to chat template; add/reflect session summary storage or equivalent model; update runtime logic so that simple/advanced mode is clearly selected from template state.
- **Source of business data**: Common MS SQL database via EF Core runtime access for Portal and ChatWebApp/AI runtime.
- **Business settings/tariffs/limits**: No new tariffs or limits are added; existing AI provider/settings from FB-008 continue to be used for dialog and summary extraction.
- **File configuration**: No new connections/secrets are added; `.env.example` does not need to be updated if the implementation uses an existing AI provider configuration path.

### Database and Database Project

- **Affected Database Project Objects**: `dbo.ChatTemplates` or equivalent table for advanced flag; new table/columnssession summary extraction of result/status/timestamps/error metadata, if such storage does not already exist; ZZXPH1ZZ/owner/session status indices forfuture dashboard.
- **Expected schema diff**: Additive changes without removing existing required fields, branch rules, sessions or messages.
- **Transfer/backfill/cleanup of data**: mandatory migration of existing templates and runtime chat/intake is not required; no data requiredAdvanced flag is treated as off. Backfill summaries for old sessions are not included in FB-024. In the earlyControlled cleanup of old sessions/messages/field values/summaries/intake artifacts is allowed if they are not compatible with the new model.
- **Risks of deleting/changing existing data**: deletion of old runtime chat/intake data is permissible under the owner's decisionimplementation of FB-024; primary risk - UI/runtime address missing legacy records, so all relevantviews/services must have safe empty/missing-data handling.
- **Remote target database for sync**: Use the same controlled schema compare/sync workflow and remote target as the previous Portal Database project feature when running remote sync.
- **Checking plan after schema sync**: check for additive columns/tables/indexes, ZZXPH1Z behavior for templates without advancedflag, safe handling of missing old runtime/intake records, insert/update/select for summary storage, no EF migrations; ifcleanup was executed, confirm the expected list of cleaned tables/data and no runtime crashes.

## Observations and errors

- **Logated events**: advanced mode enabled/disabled for template, prompt section parsing fallback, simple dialog started, summary extraction requested/completed/failed/retried, summary missing-information produced, advanced strict runtime selected, strict fields ignored because advanced disabled.
- **User errors**: Portal shows validation/operation errors via notification stack; ChatWebApp shows safe recoverablesummary/dialog errors without provider details; in summary extraction failure, the owner sees transcript as an available sourceThe summary may be missing/pending/failed..
- **Developer/operational errors**: malformed prompt sections, invalid advanced settings, failed summary extraction, provider errors,DB save/concurrency errors and inconsistent branch/field references logged via Serilog with correlation/session/template identifiers without raw PII/secrets.

## Success criteria * (required)*

### Measurable results

- **SC-001**: A new user can create a simple chat template with prompt sections and advanced mode turned off in 2 minutes without adding required fields or branch rules.
- **SC-002**: 100% of new templates get `Enable advanced features = off` by default.
- **SC-003**: In 100% backend/UI tests, simple mode does not create strict field values and does not activate branch rules when advanced mode is turned off.
- **SC-004**: In 100% covered scenarios, advanced mode on applies the required fields/validation/branching as a priority over conflicting prompt data collection instructions.
- **SC-005**: In 95% of local test sessions completed simple-mode sessions with available AI provider summary appears or goes to the terminal failed state within 30 seconds after completion.
- **SC-006**: In 100% of tests, summary extraction does not invent missing reference values and explicitly marks missing information.
- **SC-007**: Existing templates with pre-existing required fields/branches open without losing these settings; with advanced off controls, read-only is visible, while on becomes editable.
- **SC-008**: Structured logs for FB-024 do not contain raw transcript body, contact details, provider secrets, password values/hashes or full extracted summary text.
- **SC-009**: Schema diff for FB-024 is additive; controlled data cleanup of old runtime ZZXPH1Z records canA separate, clearly validated implementation step without mandatory migration/backfill.
- **SC-010**: 100% UI/backend tests for missing legacy chat/intake data show safe empty/unavailable states without unhandled exceptions.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal.sln`.
- **Backend checks**: prompt section parsing/fallback, simple vs advanced runtime selection, summary extraction request/result/errorstates, no strict field values/branches when advanced off, advanced priority when on, ownership/authorization checks, logging redactionchecks, missing old runtime/intake data handling, schema text checks for Database project.
- **UI checks**: update/add Playwright UI tests to `Portal.UiTests` for Create/Edit template: English default prompt sections,Advanced tab rename, `Enable advanced features` off by default, disabled/read-only fields/branches when off, enabled controls when on, save/notification behaviorno overlap desktop/mobile, safe empty states after old data cleanup. For `ChatWebApp` check simple-mode completion/summary-visible state there,where the summary is displayed in runtime; if the summary is only visible in a future dashboard, check the backend/UI contract withoutnew dashboard.
- **Launching UI tests**: check the `GET http://localhost:64921/Chats`; if the Portal is not running, raise the `docker compose -f Util/docker-compose.yml up --build -d` stack, wait for the `/Chats`, run the `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB_024"`, then stop the compose stack if it was raised only for the test.
- **Testing `.env.example`**: Not applicable if no new secret/bootstrap variables are added.
- **Database checks**: schema compare/sync plan for agreed remote DB; local schema text tests; post-sync SELECTAdvanced flag default/off behavior, optional cleanup of old runtime chat/intake records and summary storageconfirm the absence of EF migrations.

## Assumptions

- FB-024 relies on completed FB-005, FB-006, FB-007 and FB-008: chat templates, links, sessions/transcript, AI orchestration, required fields and branch rules already exist.
- `SystemPrompt` remains one visible textarea in Portal; a second large extraction prompt field in UI is not added.
- Sectional markers `### Dialog instructions ###` and `### Extraction rules ###` are stable technical prompt template headers and are not localized within parsing.
- The FB-024 user interface and default prompt text are written in English for the US MVP market; regional examples use US phone/date/currency conventions.
- Existing templates without explicit advanced flag are treated as `Enable advanced features = off`; the owner can manually enable advanced mode.
- Summary extraction uses the existing AI provider/orchestration border and does not require a new external connection.
- Summary is a convenient business-facing output, but transcript remains the source of truth for controversial or incomplete data.
- The project is at an early stage of development, so the old runtime chat/intake data can be cleared instead of migrated; the new views/services should be resistant to the absence of legacy-related data.
