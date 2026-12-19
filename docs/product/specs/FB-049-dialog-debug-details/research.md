# Research: FB-049 Detailed dialog

## Decision 1: separate table of debug entries

**Decision**: add `ChatSessionDebugLogEntries` instead of the `ChatSessionAiRuns` extension.

**Rationale**: `ChatSessionAiRun` describes only LLM/server-authored run and already contains runtime metadata: provider, model, status, tokencounts, error. The FB-049 requirement is broader: you need to save system and user messages, system prompts, raw.provider outputs, structured-data parsing, appointment draft parsing, calendar coordinator decisions and validationfailures. These entries are heterogeneous, so a separate append-only table is easier for UI, retention, and testing.

**Alternatives considered**:
- Expand `ChatSessionAiRuns` prompt/raw output fields. Rejected: does not cover deterministic components and creates nullable fields for different types of events.
- Write in Serilog/file logs. Rejected: User requirement - access from the Chat Session Debug Panel, retention with session and owner-gated access.

## Solution 2: capture gate by owner login/email at the time of processing

**Decision**: Before recording debug entries resolve owner login/email session and call `IServiceDebugPanelAccess.IsEnabledForLogin(login)`. Capture only occurs if login/email corresponds to `ServiceDebugPanel__LoginPattern` at the time of processing.

**Rationale**: clarification answer A requires you not to write data for sessions whose owner is not allowed by the current pattern.This prevents the accumulation of sensitive debug payload for ordinary owners and maintains a single feature flag/access mechanism.control.

**Alternatives considered**:
- Capture for all, hide UI for unauthorized users. Rejected for clarification A and overstorage sensitive payload.
- Capture based on the current authenticated viewer. Rejected: chat processing can occur without Portal `ClaimsPrincipal`; the data owner is the session owner.

## Decision 3: best-effort capture service

**Decision**: implement `IChatSessionDebugLogService` with capture eligibility and append entries. Debug log log log log sanitized serilog message and do not interrupt the main chat flow.

**Rationale**: debug log should not impair the reliability of the dialogue. In the event of a insert/update failure, user LLM reply, deterministic booking flow, and saving regular `ChatMessages` should continue to work.

**Alternatives considered**:
- Make debug logging part of the main chat message transaction. Rejected: Increases blast radius and can break user script due to diagnostic function.
- Delayed queue/background worker. Rejected: Adds distributed component/complexity unnecessarily.

## Solution 4: Full raw provider output with redaction secrets

**Decision: save full raw provider output for all LLM calls, including internal extraction responses, afterRedaction of secrets and auth metadata. The UI can show the collapsed/scrollable preview, but the stored value must not be trimmed with the usualpreview limit.

**Rationale**: clarification answer B explicitly chose full raw output. This is important for diagnosing parser failures, appointment draft merge and unexpected LLM formatting.

**Alternatives considered**:
- Store only preview/first N chars. Overruled on clarification B.
- Keep only parsed JSON. Rejected: the cause of parse/format failures will be lost.

## Decision 5: deterministic component log categories

**Decision**: structured extraction, appointment draft and calendar coordinator write individual entries with category/component/stage, input conditions, result parse/merge/validation and safe error details.

**Rationale: The requirement includes detailed information about the operation of deterministic components. Separate entries allow you to see exactly where the dialog went from LLM to parsing/validation/server-authored reply.

**Alternatives considered**:
- Collect one large JSON for the entire turn. Rejected: harder to read in UI, harder to partially write in failure, worse for tests

## Solution 6: read-only snapshot UI on Details page

**Decision**: Add Debug Panel to `ChatSessions/Details.cshtml` downloaded with `ChatSessionDetailViewModel`. The panel does not receive live updates; the user updates the page for new data.

**Rationale**: The user has explicitly indicated that no online update is required. This reduces complexity and does not affect the SignalR/realtime UI.

**Alternatives considered**:
- SignalR stream for debug entries. Rejected: No persistent session log is required and would mix with runtime-only footer debug panel.
- Separate page/route. Rejected: Required access via Debug Panel on the Chat Session page.

## Solution 7: retention via Chat Session lifecycle

**Decision**: `ChatSessionDebugLogEntries.ChatSessionId` is removed cascade along with `ChatSessions`; a separate time-based purge/backfill is not required.

**Rationale**: clarification answer B for retention: same lifetime as Chat Session; delete with session/account cleanup.

**Alternatives considered**:
- Separate TTL/purge job. Rejected: contradicts the chosen lifecycle model and adds background complexity.

## Solution 8: SQL schema via Database Project

**Decision**: add `Database/dbo/Tables/ChatSessionDebugLogEntries.sql` and include to `Database.sqlproj`; then synchronize EF model/mapping to `Portal`.

**Rationale: The constitution prohibits EF migrations and ad-hoc schema changes. Database Project is the source of truth.

**Alternatives considered**:
- EF migration. Overruled by the constitution.
- Runtime create-if-not-exists. Rejected: schema must be manageable and reviewable.
