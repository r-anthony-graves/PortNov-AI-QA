# Runtime debug model name from LiteLLM settings

**Feature Branch**: `FIX-044-runtime-model-name-settings`
**Created.**: 2026-06-23
**Status**: Draft
**Input description**: Implement the fix only in the part of the model name from settings.Model by fix process.

## Purpose and boundaries

- **Purpose of the user script**: The owner of the Portal should see in the Session Debug Panel and AI run metadata the actual name of the LiteLLM model from runtime settings, and not the outdated hardcoded `llama3`.
- **Outside the region**: Do not change model selection, prompt/envelope contract, calendar booking, parser/repair behavior, provider payload shape except for the diagnostic name request model.
- **User roles affected**: Authorized Portal owner viewing Sessions debug details
- **BRD compliance**: Supports operational diagnostics AI runtime from `docs/Product.Name-BRD.md`.
- **backlog correspondence**: is associated with `FB-008`, `FB-049` and `FB-053` in `docs/Feature-Backlog.md`; bugfix is maintained as `FIX-044`.
- **Backlog closeout**: Not applicable.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md` item `FIX-044`; source of report - owner observed mismatch between `llama3` in debug and configured `ollama_chat/mistral-small3.2:24b`.
- **Git workflow**: Dedicated branch `FIX-044-runtime-model-name-settings` is created prior to changing Bug Backlog/spec/tests/production- code; final commit is mandatory.
- **MVP/US market/out-of-scope check**: MVP is an observability fix for AI runtime; does not add new markets, integrations, or UI controls.

## Current defect * (required for bugfix/FIX-XXX) *

- **Observable behavior**: persistent session debug entries show `Model llama3`, and `ChatSessionAiRuns.ModelName` is initialized as `llama3`, while runtime provider settings can use another model such as `ollama_chat/mistral-small3.2:24b`.
- **Expected behaviour**: debug request summary/details and AI run model metadata use the resolved `LiteLlmProviderSettings.Model` value.
- **Reproducibility**: whenever `LiteLlm__Model` differs from `llama3`, affected orchestration paths still record `llama3`.
- **Influence on the user/business**: misleading diagnostics during prompt/runtime debugging; owner cannot reliably correlate provider behavior with the configured model.
- **Probable area of failure**: `ChatOrchestrationService` creates AI runs with hardcoded `ModelName = "llama3"` and prompt builders return `LiteLlmStreamRequest.Model = "llama3"` before debug logging.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-044-runtime-model-name-settings.cs` captures the nearest user-visible Session Debug Panel trace; backend pre-fix regression verifies the actual model-name mismatch.

## UI, navigation and coordination * (required for UI changes) *

- **Pages affected**: existing `Portal / ChatSessions / Details` debug panel only through displayed diagnostics.
- **Shapes affected**: Nope.
- **Affected tables/lists**: Nope.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: Nope.
- **Selected and agreed decision**: no UI layout changes; only diagnostic model value changes.
- **UILib reference examples**: Not applicable; the UI does not change.
- **Component style**: existing Debug Panel markup remains unchanged.
- **Portal UI Conventions**: Not applicable.

## User scripts and check *(required)*

### User Story 1 - Accurate AI run model diagnostics (Priority: P1)

The Portal owner opens the Session Debug Panel and sees a model that is actually configured for LiteLLM runtime.

**Why is this a priority?**: This is a direct reported defect and the main diagnostic value.

**Independent verification**: backend regression with `settings.Model = ollama_chat/mistral-small3.2:24b` asserts AI run and debug request use that model.

**Acceptance scenarios**:

1. **Dano.** `LiteLlm__Model=ollama_chat/mistral-small3.2:24b`, ** when** runtime prepares a client LLM request, **then** `ChatSessionAiRuns.ModelName` equals `ollama_chat/mistral-small3.2:24b`.
2. **Dano.** same settings, ** when** LLM request debug entry is written, **then** summary/details show `ollama_chat/mistral-small3.2:24b` and do not show `Model llama3`.

### Border cases

- Missing configured model keeps existing development default `llama3`.
- Invalid/missing provider credentials still fail through existing provider configuration behavior; this fix does not hide or rewrite provider errors.
- Runtime envelope and non-runtime client-turn paths must both use the same resolved model name.

## Requirements * (required)*

### Functional requirements

- **FR-001: The system MUST resolve `LiteLlmProviderSettings.Model` before creating chat AI run metadata for LLM-backed turns.
- **FR-002**: System MUST set `LiteLlmStreamRequest.Model` to the resolved model before writing LLM request debug entries.
- **FR-003**: The system MUST NOT change provider payload semantics beyond aligning diagnostics with the model value already used by `LiteLlmStreamingClient`.
- **FR-004**: System MUST preserve existing fallback to `llama3` when no model is configured.

### Authorization and security

- **AUTH-001**: Session Debug Panel remains owner-scoped through existing ChatSessions authorization.
- **AUTH-002**: No new POST/state-changing UI actions.
- **AUTH-003**: Identity APIs unchanged.

### Data and models

- **Substances**: existing `ChatSessionAiRun`, `ChatSessionDebugLogEntry`.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: existing MS SQL/EF Core entities only.
- **Business settings/tariffs/limits**: existing `LiteLlm__Model`/`LiteLlm:Model` configuration.
- **File configuration**: no new configuration keys.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: Nope.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: Not applicable.
- **Checking plan after schema sync**: Not applicable.

## Observations and errors

- **Logated events**: existing `LlmRequest`, `LlmResponse`, AI run metadata; values must show resolved model without secrets.
- **Runtime service debug panel**: existing persistent Session Debug Panel is used; no new runtime service debug storage.
- **User errors**: no new user-facing errors.
- **Developer/operational errors**: mismatch is prevented by backend regression; provider configuration errors remain existing behavior.

## Success criteria * (required)*

### Measurable results

- **SC-001**: Backend regression proves configured model appears in AI run metadata.
- **SC-002**: Backend regression proves LLM request debug snapshot uses configured model.
- **SC-003**: UI diagnostic trace confirms Session Debug Panel still renders LLM request/debug model information.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore`.
- **Backend checks**: `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX044"|ChatOrchestrationStreaming"`.
- **UI checks**: `Portal.UiTests/FIX-044-runtime-model-name-settings.cs` diagnostic trace; no layout change.
- **Pre-fix UI Verification for Bugfix**: run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_044_runtime_model_name_settings` and record diagnostic result.
- **Post-fix UI Verification for Bugfix**: rerun the same UI diagnostic after backend fix.
- **Git branch/commit for bugfix**: current branch must be `FIX-044-runtime-model-name-settings`; final commit message `fix(FIX-044): runtime model name settings`.
- **Launching UI tests**: follow standard `/Chats` readiness and docker compose flow from `AGENTS.md`; test uses `UiBrowserLauncher`.
- **Testing `.env.example`**: Not applicable.
- **Database checks**: no schema changes; verify no Database files changed.
- **Feature Backlog Closeout**: Not applicable.

## Assumptions

- `EnvironmentLiteLlmProviderSettingsResolver` remains the production source for resolved `settings.Model`.
- The fix may resolve settings twice per turn: once for diagnostics and once inside the streaming client for the provider payload.
- Existing test fakes can use a static settings resolver without making external network calls.
