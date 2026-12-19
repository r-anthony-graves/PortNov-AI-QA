# Bugfix specification: FIX-091 Quick Setup Dialog Settings calendar marker

**Feature Branch**: `FIX-091-quick-setup-dialog-settings-calendar-marker`  
**Created.**: 2026-08-14  
**Status**: Draft  
**Input description**: "Quick Setup asks for a Calendar name after selecting General - Contact request even though the prompt explicitly says it is not a calendar-booking prompt"

## Purpose and boundaries

- **Purpose of the user script**: authorized Portal user selects a ready-made System Template and Quick Setup asks for a Calendar name only when the template explicitly requires event/calendar work.
- **Outside the region**: changing artifact quota behavior, public link defaults, ChatWebApp runtime orchestration, calendar creation semantics, user template CRUD, Database schema, env configuration or frontend pipeline.
- **User roles affected**: Authorized user of Portal.
- **BRD compliance**: `docs/Product.Name-BRD.md`, MVP chat setup and public link creation flow.
- **backlog correspondence**: `docs/Feature-Backlog.md` item `FB-071: Quick Setup agent`; bugfix tracked as `FIX-091`.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md` item `FIX-091`, open until pre/post UI trace, backend tests, build checks and final commit complete.
- **Git workflow**: dedicated branch `FIX-091-quick-setup-dialog-settings-calendar-marker` created before backlog/spec/tests/production changes; final commit `fix(FIX-091): quick setup dialog settings calendar marker` is required.
- **MVP/US market/out-of-scope check**: in-scope MVP Quick Setup correctness; no regulated market behavior change.

## Current defect

- **Observable behavior**: after selecting `General - Contact request`, Quick Setup asks for `What should this chat be called?`; after the owner enters a title, Quick Setup asks for a Calendar name even though the prompt says `This is not a calendar-booking prompt`.
- **Expected behaviour**: a non-calendar System Template proceeds to confirmation after the chat title; calendar name is requested only when the prompt declares calendar/event work.
- **Reproducibility**: consistently when the selected prompt body contains negated calendar/booking text or generic words such as `availability`.
- **Influence on the user/business**: the wizard creates unnecessary friction, suggests wrong artifacts, and can cause owners to attach calendars to contact-only chats.
- **Probable area of failure**: `QuickSetupCalendarIntentDetector` keyword fallback matches raw prompt text without understanding negation or template metadata.
- **Pre-fix UI evidence**: add `Portal.UiTests/FIX-091-quick-setup-dialog-settings-calendar-marker.cs`; filter `FullyQualifiedName~FIX_091_quick_setup_dialog_settings_calendar_marker`; expected fail before production fix because confirmation is not shown and a calendar prompt appears.

## UI, navigation and coordination

- **Pages affected**: `Quick Setup`.
- **Shapes affected**: selected System Template title prompt and subsequent confirmation/calendar step.
- **Affected tables/lists**: System Template catalog seed content only; no list rendering change.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: none.
- **UI alternatives that require harmonization**: none; owner selected explicit marker approach.
- **Selected and agreed solution**: introduce a canonical `### Dialog Settings ###` section with JSON `{"calendar required": true | false }`; Quick Setup respects it before keyword fallback.
- **UILib reference examples**: `UILib/chat_view.html`; existing Quick Setup chat panel style remains unchanged.
- **Component style**: existing Razor, Bootstrap/INSPINIA and Quick Setup JS are reused; no new frontend dependency.
- **Portal UI Conventions**: no modal, tab or notification changes.

## User scenarios and verification

### User history 1 - Non-calendar template skips Calendar name (Priority: P1)

Owner selects a non-calendar System Template that contains calendar-related negated language and reaches confirmation without being asked for a Calendar name.

**Why is this a priority?**: this is the reported defect and affects a core ready-made template path.

**Independent verification**: seed a System Template with `calendar_required=false`, select it in Quick Setup, enter a chat title, and assert the next Agent message is the confirmation summary with `WillCreateCalendar=false`.

**Acceptance scenarios**:

1. **Dano.** a selected System Template includes `### Dialog Settings ###` with `calendar_required=false`, ** when** user enters a chat title, **then** Quick Setup prepares confirmation without asking for Calendar name.
2. **Dano.** the same prompt includes negated words like `not a calendar-booking prompt` and generic `availability`, the explicit marker wins over keyword fallback.

### User history 2 - Calendar template still asks Calendar name (Priority: P1)

Owner selects or describes a chat that declares calendar work and Quick Setup requests the Calendar name before artifact confirmation.

**Why is this a priority?**: the fix must not break valid event/appointment setup.

**Independent verification**: seed or generate a prompt with `calendar_required=true`, enter a title, and assert Quick Setup asks for Calendar name before confirmation.

**Acceptance scenarios**:

1. **Dano.** a prompt includes `calendar_required=true`, ** when** Quick Setup reaches calendar intent evaluation, **then** `CalendarNameRequired=true`.
2. **Dano.** a generated custom prompt includes `calendar_required=false`, ** when** the LLM separately sets calendar intention true by mistake, **then** the explicit prompt marker prevents Calendar name request.

### Border cases

- Existing prompts without `### Dialog Settings ###` keep the current keyword fallback for backward compatibility.
- Invalid or malformed Dialog Settings JSON falls back to the existing keyword detector.
- The `calendar_required` marker does not create a calendar by itself; it only controls whether Quick Setup asks for a Calendar name before confirmation.
- Quick Setup page-abandon reset behavior and full dialog persistence remain unchanged.

## Requirements

### Functional requirements

- **FR-001: Quick Setup prompt bodies generated by the agent MUST include a `### Dialog Settings ###` section before dialog instructions.
- **FR-002**: The `### Dialog Settings ###` section MUST contain parseable JSON with boolean `calendar_required`.
- **FR-003**: Quick Setup calendar intent detection MUST read `calendar_required` first and treat it as authoritative when present.
- **FR-004**: When `calendar_required=false`, selected-template and custom-description flows MUST NOT request a Calendar name because of keyword matches in the prompt text.
- **FR-005**: When `calendar_required=true`, selected-template and custom-description flows MUST request Calendar name before confirmation if no calendar name is already set.
- **FR-006**: Prompts without a valid Dialog Settings marker MUST keep the legacy keyword fallback.
- **FR-007**: Seeded System Templates and default General Contact Request prompt MUST include the marker and remain aligned.

### Authorization and security

- **AUTH-001**: no new roles/policies; `/QuickSetup` remains `[Authorize]`.
- **AUTH-002**: no Identity API changes.
- **AUTH-003**: Quick Setup dialog persistence policy remains unchanged; conversations continue to be stored fully for analysis.

### Data and models

- **Substances**: existing `SystemPromptTemplate`, `QuickSetupConversation`, `ChatTemplate`, `Calendar`.
- **Changes to ApplicationDbContext/EF Core models**: no changes.
- **Source of business data**: existing MS SQL tables and seeded system prompt rows.
- **Business settings/tariffs/limits**: no change.
- **File configuration**: no env changes.

### Database and Database Project

- **Affected Database Project Objects**: `Database/Scripts/SeedSystemPromptTemplates.sql` data seed only.
- **SQL security bindings: not applicable; no SQL users/logins/role memberships.
- **Expected schema diff**: none.
- **Transfer/backfill/cleanup of data**: existing post-deploy seed updates canonical System Template bodies when applied.
- **Risks of deleting/changing existing data**: seed updates bodies for canonical System Templates only.
- **Remote target database for sync**: Not applicable to local fix.
- **Checking plan after schema sync**: verify no schema object changes and seeded/default prompt alignment test passes.

## Observations and errors

- **Logated events**: existing `CalendarIntentDetected` log remains; marker-derived reason should be safe and diagnostic.
- **Runtime service debug panel**: not used.
- **User errors**: unchanged.
- **Developer/operational errors**: malformed marker falls back to legacy detection rather than blocking setup.

## Criteria for success

- **SC-001**: Pre-fix UI test fails on non-calendar marked template being routed to Calendar name; post-fix UI test passes.
- **SC-002**: Focused backend tests prove `calendar_required=false` overrides calendar keywords and `calendar_required=true` requests Calendar name.
- **SC-003**: Seeded `General - Contact request` and `ChatTemplateDefaults.SystemPrompt` include `calendar_required=false` and stay identical.
- **SC-004**: Portal and UI test project builds pass; Database changes are limited to seed content, with no env changes.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore`.
- **Backend checks**: focused `Portal.Tests` for Quick Setup detector/orchestrator and `ChatTemplateDefaultsTests`.
- **UI checks**: `Portal.UiTests/FIX-091-quick-setup-dialog-settings-calendar-marker.cs`.
- **Pre-fix UI Verification for Bugfix**: run focused FIX-091 UI test before production changes; expected fail on missing confirmation / Calendar prompt present.
- **Post-fix UI Verification for Bugfix**: rerun the same focused UI test after fix and record pass in `quickstart.md`.
- **Git branch/commit for bugfix**: branch `FIX-091-quick-setup-dialog-settings-calendar-marker`; final commit `fix(FIX-091): quick setup dialog settings calendar marker`.
- **Launching UI tests**: check `http://localhost:64921/Chats`; if needed run `docker compose -f Util/docker-compose.yml up --build -d`; then `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_091_quick_setup_dialog_settings_calendar_marker`; stop compose stack if it was started only for this run.
- **Testing `.env.example`**: no env-template change expected.
- **Database checks**: inspect `Database/Scripts/SeedSystemPromptTemplates.sql` only; no `.sqlproj` schema object change expected.
- **Feature Backlog Closeout: Not applicable.

## Assumptions

- The canonical marker name is `calendar_required`.
- User-facing Quick Setup copy remains English.
- The existing keyword fallback is still valuable for old prompts that have not been reseeded or edited.
