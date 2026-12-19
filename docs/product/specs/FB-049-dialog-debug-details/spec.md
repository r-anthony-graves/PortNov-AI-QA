# Specification of the feature: Detailed log of the dialogue in the Chat Session Debug Panel

**Feature Branch**: `FB-049-dialog-debug-details`
**Created.**: 2026-06-19  
**Status**: Draft  
**Input description**: “It is necessary to implement improvements to preserve detailed information about the dialogue and to implementAccess it through the Debug Panel on the Chat Session page. Online update of this information is not required. Indialog details should display all system and user messages, system prompts used ininteraction with LLM, if deterministic parsing components are used in the dialogue, etc.It's in the log and give you detailed information about their work.

## Purpose and boundaries

- **Purpose of the user script**: give the owner/developer a secure session-scoped debug snapshot that allows you to use it.understand which messages, system bumps, LLM calls, and deterministic runtime components were involved in processingconcrete dialogue.
- **Outside the region**: live/online update Debug Panel via SignalR, separate debug page or new itemnavigation, changing client ChatWebApp UI, replay LLM calls, editing saved debug entries, replacingSerilog/ELK, disclosure of API keys/tokens/password hashes/raw HTTP headers/provider secrets, automatic backfill full debug history forsessions created before the introduction of the feature.
- **User roles affected**: Authorized Chat Session owner whose login/email is additionally authorized by existing DebugPanel login pattern; ordinary owners without debug access and users outside the owner scope do not see session debug details.
- **BRD compliance**: supports `docs/Product.Name-BRD.md` Sections 5.2.3 "Data Extraction Rules", 5.4 "AI Dialogue Engine", 5. 9."Customer metrics and integration with ELK", 6.4 `US-013` "View live chat", 6.5 `US-018` "Session details"Section 7, Non-Functional Requirements for Observability, Diagnostics of AI Scenarios and Safe Operation.
- **backlog correspondence**: `docs/Feature-Backlog.md`, `ZFB-049: Detailed log of dialogue in the Chat Session Debug Panel'.
- **Backlog closeout**: After successful implementation of item `FB-049` in `docs/Feature-Backlog.md` should be updated to `[x]` until final commit; if blocker is expected, item remains open and blocker is fixed.
- **Bug Backlog Compliance**: Not applicable.
- **Git workflow**: current `FB-049-dialog-debug-details` branch.
- **MVP/US market/out-of-scope check**: The feature is included in the MVP as an internal observability/debugging helper for AI sessions and does not change B2C chat flow, tariffs, payments, campaigns, compliance scope or out-of-scope integrations.

## Clarifications

### Session 2026-06-19

- Q: Who should see session Debug Panel details? → A: Only the Chat Session owner whose login/email matches `ServiceDebugPanel__LoginPattern`.
- Q: How long should persisted session debug logs be kept? → A: Keep debug logs for the same lifetime as the Chat Session; delete with session/account cleanup.
- Q: When should session debug logs be captured? → A: Capture only when the session owner matches `ServiceDebugPanel__LoginPattern` at processing time.
- Q: Should raw LLM provider outputs be persisted? → A: Store full raw provider outputs for all LLM calls, including internal extraction responses.

## UI, navigation and coordination * (required for UI changes) *

- **Pages affected**: `Chat Sessions -> Details` / page specific Chat Session.
- **Shapes affected**: Debug Panel is a read-only snapshot.
- **Affected tables/lists**: Add a list/timeline debug entries inside the Chat Session Debug Panel.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: No; the navigation remains through the existing `Chat Sessions` list and the details page.
- **UI alternatives that require harmonization: No; the owner in the original request asked Debug Panel exactly on the pageChat Session and separately indicated that no online update is required. Single page, footer-only runtime panel, tabThe panel and live stream are not selected.
- **Selected and agreed decision**: read-only `Debug Panel` appears on existing Chat Session Details.debug-authorized owner; bar shows persistent snapshot when opening/refresh page and does not subscribe to liveupdates.
- **UILib reference examples**: checked by `UILib/project_detail.html` for detail-page layout with basic content and diagnosticsblocks, `UILib/tabs_panels.html` for ibox/collapsible/scroll panel pattern, `UILib/widgets.html` for compact activity/debug list; `UILib/code_editor.html` tested for longtext/code-like blocks, but no new CodeMirror/dependency is added.
- **Component style**: the existing `_Layout`, `_Navigation`, `_TopNavbar`, Bootstrap/INSPINIAZ `wrapper wrapper-content`, `ibox`, `ibox-title`, `ibox-content`, Font Awesome icons; no new dependencies, frontend pipeline or UI framework are added.
- **Portal UI Conventions**: `docs/Portal-UI-Conventions.md` is complied with: tabs/confirmation dialog/notifications is not applicable because there are no state-changing actions; the read-only panel does not use page-width banners or change shared navigation.

## User scripts and check *(required)*

### User Story 1 - View debug snapshot dialogue (Priority: P1)

The owner/developer with debug access opens the page of a particular Chat Session and sees the Debug Panel with a chronology.dialog processing: system and user messages, LLM system prompts, LLM run metadata and internal resultsruntime steps.

**Why is this a priority?**: Without a snapshot available on the session page, it is impossible to diagnose why the AI hasWhy structured data has been updated in a certain way or why deterministic coordinatorblocked the action.

**Independent verification**: create a new chat session with LLM interaction, open `Chat Sessions -> Details` by a user whoowns the session and corresponds to the Debug Panel login pattern, and make sure that the Debug Panel contains trigger user/clientmessage, final assembled system prompt, LLM run status/model/provider and related debug entries.

**Acceptance scenarios**:

1. **Dano.** A new Chat Session with a completed LLM turn, ** when** debug-authorized owner opens the details page, **then** Debug Panel shows persisted entries for that turn without waiting for a live event.
2. **Dano.** LLM request was collected from guardrail prompt, appointment/calendar context, template `Dialog instructions` and structured state, ** when**The user opens the LLM entry and sees the final system prompt and readable breakdown source sections.
3. **Dano.** The user does not own the session or does not conform to the Debug Panel login pattern, ** when** heopens/attempts to open details, **then** session debug details are not rendered or accessible via backend query.

---

### User History 2 - Preserve the operation of deterministic components (Priority: P1)

When processing the dialog, the system stores the structured log about the deterministic parsing/validation/coordinator components: what data they received.What decision was made, which fields/constraints changed and why success, skip, block or failure was returned.

**Why is this a priority?**: In the current AI runtime, part of the behavior is determined not only by LLM, but also by deterministic parsing/merge/validation; without these details, debug log does not explain the final state of the dialogue.

**Independent verification**: Run the session with prompt-based structured data extraction and calendar appointment draft/coordinator path, then check that the Debug Panel contains entries for parser/extractor/merge/coordinator decisions with safe details.

**Acceptance scenarios**:

1. **Dano.** Simple structured data extraction updates business JSON, **When** turn is completed, **then** debug logExtraction rules snapshot, provider response parse result, merged field count, missing fields and completionreadiness.
2. **Dano.** calendar appointment draft used in session, ** when** draft extraction and coordinator validationDebug log shows draft fields, missing/rejected fields, allowed-service/required-field/availability/confirmation decisions and safe reason codes.
3. **Dano.** deterministic component omitted due to lack of relevant settings, **when** turn is complete, **then**The debug log clearly shows the skipped component and the safe cause, rather than leaving a diagnostic gap.

---

### User history 3 - Diagnose errors and incomplete data (Priority: P2)

The owner/developer can distinguish between provider failure, JSON parse failure, rejected deterministic validation, quota block, and the absence of debug data for the old session without reading server logs.

**Why is this a priority?**: Diagnostics should be useful not only on the happy path, but also in incomplete/failed scenarios, where the user usually seeks support.

**Independent verification**: Create test failed/blocked cases and make sure that Debug Panel shows status, safe error code/message, component source and timestamp without secrets.

**Acceptance scenarios**:

1. **Dano.** LLM provider or JSON parser returned the error ** when** session details are open debug-authorized owner, **then** Debug Panel shows failed entry with safe error code/message and no raw secrets.
2. **Dano.** session was created before implementation of FB-049 and does not have persisted debug entries, ** when** details are open,**The Debug Panel shows the empty state with the explanation that detailed debug log is only available for new ones.processed turns.

### Border cases

- Session without LLM turns shows empty state instead of error.
- Multiple LLM calls in one client turn are displayed as separate entries with explicit links to trigger message and AI run.
- Long prompts, JSON and details should not break layout: UI uses bounded scroll/expandable blocks and saves access to the full text saved.
- System messages and prompts may contain business context and client data; access is limited to owner + debug login pattern, and provider secrets/tokens/passwords/raw headers are always edited prior to saving.
- If the debug entry record fails, the main chat flow should not fall; the debug persistence failure is fixed by the sanitized serilog event.
- Existing footer Runtime Debug Panel from FB-038 remains runtime-only and does not become a source of persistent session details.

## Requirements * (required)*

### Functional requirements

- **FR-001**: The system MUST save persistent, chronological debug log for new Chat Session processing onlywhen the session owner corresponds to `ServiceDebugPanel__LoginPattern` at the time of processing and in this processing LLM calls are created ordeterministic runtime decisions.
- **FR-002**: Debug log MUST be linked to `ChatSession` and, where applicable, to `ChatSessionAiRun`, trigger `ChatMessage`, assistant/system message and deterministic component source.
- **FR-003**: For LLM interactions, the system MUST save the final assembled system prompt, breaking its main source.sections, trigger user/client message, provider/model/status/timestamps/token counts/error safe fields, number of transcript messages in request and full rawProvider output content after secret redaction.
- **FR-004**: For the provider request context, the system MUST display all system and user/client messages participating inassistant/operator transcript messages must also be displayed if they were included in the request context.
- **FR-005**: For prompt-based structured data extraction, the system MUST save extraction rules snapshot, previousbusiness JSON summary, full raw provider output, provider response parse status, merge result, missing fieldscompletion readiness failed parse/rejected envelope details and safe error code/message.
- **FR-006**: For calendar appointment runtime, the system must save appointment draft extraction details, activefield catalog summary, field provenance/update summary, schema validation outcome, merge outcome and coordinator decisionsrequired fields, allowed services, booking horizon, weekdays/excluded dates, availability, duplicate booking andconfirmation-before-add.
- **FR-007**: For any deterministic parsing/coordinator component, the system MUST store component name, stage, input summary,output summary, decision (`success`, `skipped`, `blocked`, `failed`), reason code, affected fields/counts and safe detailsSufficient to understand behavior without reading source code.
- **FR-008**: Chat Session Details MUST load Debug Panel as persistent snapshot when server-side page load or refresh; new entries MUST NOT appear online/live without reload.
- **FR-009**: Debug Panel MUST show entries in chronological order with timestamp, severity/source, related turn/message/run identifiers, title, summary and expandable details.
- **FR-010**: Debug Panel MUST have a stable empty state for sessions without debug entries, legacy sessions and turns processed when the session owner does not comply with `ServiceDebugPanel__LoginPattern`.
- **FR-011**: Debug capture failure MUST NOT block client chat, operator actions, LLM streaming, structuredextraction or appointment booking; the main flow continues and failure logs safely.
- **FR-012**: The system MUST NOT save or display API keys, access tokens, passwords, password hashes, rawprovider auth headsers, connection strings, webhook secrets, Stripe secrets or raw HTTP headers in session debug details.
- **FR-013**: The system MUST retain the full text of the prompts/messages necessary for the diagnosis of LLM behavior, with the exception of nUI can fold/hide long blocks, but full persisted text must be availabledebug-authorized owner.
- **FR-014**: Existing footer Runtime Debug Panel from FB-038 MUST remain runtime-only; FB-049 MUST add session-scoped persistent details without changing its live SignalR contract.
- **FR-015**: Persisted session debug log entries MUST be stored as long as the associated Chat Session and deleted with session/account cleanup.
- **FR-016**: Full raw provider outputs MUST be saved for all captured LLM calls, including assistant response calls,structured data extraction calls and appointment draft extraction calls; redaction retains the ban on secrets/auth headersIt does not replace raw content summarized-only view.

### Authorization and security

- **AUTH-001**: Access to the Debug Panel session is permitted only by an authenticated Identity user who owns the session.Chat Session (`OwnerUserId`) and corresponds to the existing `ServiceDebugPanel__LoginPattern`; if the pattern is empty/not specified or the owner is notThe pattern, persisted session Debug Panel is hidden.
- **AUTH-002**: State-changing POST actions are not available; CSRF is not applicable to the read-only Debug Panel.
- **AUTH-003: User/role operations via Identity APIs are not added.
- **AUTH-004**: Backend query for debug entries MUST apply the owner scope before downloading debug payload so that the user cannot receive prompts/messages from someone else's session through a direct URL or crafted request.

### Data and models

- **Substances**: session debug log entry: id, session id, optional AI run id, optional related message id, timestamp, sequence/order, category, component/source, severity, title, summary, role/message kind, full text content where needed, full raw provider output where applicable, structured details JSON, safe error code/message.
- **Changes to ApplicationDbContext/EF Core models**: add model/DbSet/mapping for persistent session debug log entries and relation to ChatSession/AiRun/Message where applicable.
- **Source of business data**: MS SQL via EF Core runtime data access; source of truth for schema - project `Database`.
- **Business settings/tariffs/limits**: No new business settings are added; capture and access use existing `ServiceDebugPanel__LoginPattern` as bootstrap debug setting.
- **File configuration**: no new connections/integrations; `.env.example` does not require new variables if usedexisting `ServiceDebugPanel__LoginPattern`. If the pattern is turned off or does not match the owner login/email during processing, persisted sessionDebug entries are not created for this turn.

### Database and Database Project

- **Affected Database Project Objects**: new `dbo.ChatSessionDebugLogEntries` table with FK on `dbo.ChatSessions`, nullable FK/index links on `dbo.ChatSessionAiRuns` and `dbo.ChatMessages` where feasible, constraints for category/severity/order and indexes by session/order/timestamp.
- **Expected schema diff**: add persistent table for session debug entries; existing `ChatMessages`, `ChatSessionAiRuns`, `ChatSessionStructuredDataStates`, `ChatSessionAppointmentDrafts` should not be disruptively altered without a separate justification in the plan.
- **Transfer/backfill/cleanup of data**: backfill for old sessions is not required; legacy sessions show empty state or partialavailable transcript/AiRun summary only if already available without synthetic reconstruction. New debug entries removedwith the associated Chat Session/account cleanup and do not require a separate time-based purge.
- **Risks of deleting/changing existing data**: no deletion or modification of existing chat/session/runtime data required; debug logRetention is equal to lifetime Chat Session, so the risk of database growth from large prompts and full raw provider outputs shouldPlan with bounded indexes/query shape and cleanup cascade checks.
- **Remote target database for sync**: The same remote target MS SQL database used by Portal Database schema compare/sync workflow.
- **Checking plan after schema sync**: schema compare should only show the expected new table/index/constraints; after sync check the creation of a new session, the appearance of debug entries, the owner-scoped read and the absence of EF migrations.

## Observations and errors

- **Logated events**: sanitized Serilog events for debug capture failure, unexpected payload redaction, debug query load failure and database write failure; full prompts/client messages are not written in Serilog.
- Runtime service debug panel**: existing footer Debug Panel from FB-038 remains runtime-only, login-pattern gatedand live-updated; new Debug Panel session persisted, session-scoped, owner-scoped, no-live snapshot on ChatSession Details. It can use the same login pattern to access, but does not write data in in-memory runtime buffer.and does not rely on SignalR.
- **User errors**: A debug user does not see a panel; a debug-authorized owner sees an empty state or safe error state instead of a stack trace.
- **Developer/operational errors**: Debug persistence failures log securely and do not break the main chat flow; Database/query failures display safe message and preserve page usability.

## Success criteria * (required)*

### Measurable results

- **SC-001**: Debug-authorized owner opens persistent Debug Panel for a specific Chat Session with details page without separate navigation and no more than 1 click/expand action.
- **SC-002**: In 100% of new covered LLM turns processed at owner login/email matching `ServiceDebugPanel__LoginPattern`, Debug Panel afterRefresh shows trigger user/client message, final system prompt, full raw provider output and AI run metadata for theprovider interaction.
- **SC-003**: In 100% of new covered deterministic component executions processed with owner login/email matching `ServiceDebugPanel__LoginPattern`,Debug Panel shows component source, decision, reason code and safe structured details sufficient to explainsuccess/skip/block/failure.ZZ
- **SC-004**: Debug Panel does not live-update: entries created after page render become visible only after reload/refresh.
- **SC-005**: Users without owner scope or without Debug Panel login-pattern access in 100% verified scenarios do notsee session debug details and cannot load them by direct request; turns processed while owner did not match the patterndo not create persistent debug entries.
- **SC-006**: Secret scan/test fixtures confirm no API keys, tokens, passwords, hashes, connection strings or raw auth headers are persisted or rendered in debug entries.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal.sln --no-restore`.
- **Backend checks**: add/update ZZXPH0Z coverage with filter `FB049` for session debug capture service, LLMprompt/message snapshot persistence, full raw provider output persistence, structured data extraction log, appointmentdraft/coordinator log, owner + login-pattern authorization, redaction of secrets, debug persistence failure non-blockingbehavior and database mapping.
- **UI checks**: add `Portal.UiTests/FB-049-dialog-debug-details.cs`; use `Portal.UiTests/UiBrowserLauncher.cs`; check Chat Session Details Debug Panel visible fordebug-authorized owner, hidden for non-pattern user, system prompt/client message/full raw provider output/deterministic entries rendered.empty legacy state, no live update before refresh, desktop/mobile no overflow with long prompts.
- **Pre-fix UI Verification for Bugfix**: Not applicable.
- **Post-fix UI Verification for Bugfix**: Not applicable.
- **Git branch/commit for bugfix**: Not applicable.
- **Launching UI tests**: Check `GET http://localhost:64921/Chats`; if Portal is not running, raise the `docker compose -f Util/docker-compose.yml up --build -d` stack, wait for `/Chats`,start `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB049`, then stop the compose stack if it was raised just for the test. New/Modified PlaywrightThe tests must run the browser through the common `Portal.UiTests/UiBrowserLauncher.cs`.
- **Testing `.env.example`**: if only existing `ServiceDebugPanel__LoginPattern` is used, check that no new env vars have been added; if the plan decides to add a separate non-secret toggle, update `Portal/.env.example` and `Util/.env.portal.example` to a secure placeholder.
- **Database checks**: update `Database/dbo/Tables` and `Database.sqlproj`; check for no EF migrations; perform schema compare/sync review for `dbo.ChatSessionDebugLogEntries`; after sync smoke-check create/read debug entries.
- **Feature Backlog closeout**: After successful checks, update `docs/Feature-Backlog.md` item `FB-049` to `[x]` and enable itchange to final commit; if item remains `[ ]`, specify blocker and do not call feature completed.

## Assumptions

- "System Messages" includes persistent `ChatMessageSenderRole.System` messages and LLM provider system prompt; "User Messages" includes client/user messages that were trigger or part of the request context.
- Assistant/operator transcript messages are also displayed when they are included in the LLM request context so that debug snapshot explains the full prompt context.
- Detailed debug log is required only for turns processed after FB-049 implementation at owner login/email matchingHistorical sessions and non-matching processing turns are not required to receive synthetic reconstruction.
- Debug details may contain client-provided business data because they are already in the owner-scoped transcript.Access is further restricted by the Debug Panel login pattern, and secrets and infrastructure credentials are always redacted.
- The main capture and access mechanism uses the existing FB-038 `ServiceDebugPanel__LoginPattern`; a separate role/permission is not added without a new owner requirement.
- Persisted debug entries have the same retention lifecycle as Chat Session: they are stored until session/account data is deleted and do not have a separate 90-day purge in the MVP.
- Full raw provider outputs are saved for captured LLM calls, including internal extraction responses.client-provided data and model text, but must not include infrastructure secrets, auth headsers or providercredentials.
