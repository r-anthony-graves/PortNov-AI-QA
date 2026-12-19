# Bugfix specification: FIX-077 Bot initiator starts dialog

**Feature Branch**: `FIX-077-bot-initiator-starts-dialog`  
**Created.**: 2026-07-24  
**Status**: Completed  
**Input description**: "must be corrected so that the bot starts the dialogue if it is selected by the initiator"

## Purpose and boundaries

- **Purpose of the user script**: bot-initiated chat link and immediately sees the bot start the conversation, even when the template has no `OpeningMessage`.
- **Outside the region**: new Chat Template editor validation, new DB schema, frontend pipeline, link/password/auth redesign, custom default opening copy, backfill of old sessions.
- **User roles affected**: public ChatWebApp visitor; Portal owner indirectly through existing Chat Template settings.
- **BRD compliance**: `docs/Product.Name-BRD.md`, MVP client chat intake flow and AI-managed first response.
- **backlog correspondence**: `docs/Feature-Backlog.md`: `ZFB-005: Chat template setup, FB-007: Basic ChatWebApp client, related follow-up `FIX-074`.
- **Backlog closeout: not applicable to bugfix.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md`, item `FIX-077`, status closed; source: owner report 2026-07-23 after `FIX-074` made `OpeningMessage` optional for Bot.
- **Git workflow**: dedicated branch `FIX-077-bot-initiator-starts-dialog` created before Bug Backlog/spec/tests/production changes; final commit required on this branch.
- **MVP/US market/out-of-scope check**: first bot turn is core MVP chat intake behavior and does not expand product scope.

## Current defect

- **Observable behavior**: if `DialogInitiator=Bot` but `OpeningMessage` is empty, fresh ChatWebApp entry shows the empty prompt and does not request the initial AI question.
- **Expected behaviour**: Bot initiator starts regardless of opening text. With `OpeningMessage`, keep existing persisted opening + AI initial question. Without `OpeningMessage`, stream and persist the first AI-generated assistant question as sequence `1`.
- **Reproducibility**: always for fresh public chat session with Bot initiator and empty/whitespace Opening message.
- **Influence on the user/business**: bot-led intake silently becomes client-led, confusing the first impression and breaking the owner-selected dialog setting.
- **Probable area of failure**: `ChatWebApp/Services/ChatSessions/ChatSessionService.cs`, `ChatWebApp/Pages/Link.cshtml(.cs)`, `Portal/Services/ChatAi/ChatOrchestrationService.cs`, `Portal/Services/ChatAi/ChatPromptBuilder.cs`.
- **Pre-fix UI evidence**: add `Portal.UiTests/FIX-077-bot-initiator-starts-dialog.cs`, filter `FullyQualifiedName~FIX_077_bot_initiator_starts_dialog`; expected fail before production fix because rendered ChatWebApp form lacks `data-initial-question-url` for Bot without Opening message.

## UI, navigation and coordination

- **Pages affected**: `ChatWebApp/Pages/Link.cshtml`.
- **Shapes affected**: public chat message composer emits initial-question stream URL.
- **Affected tables/lists**: Nope.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: Owner requested existing Bot initiator behavior to work.
- **Selected and agreed decision**: no visible fake/default opening copy. If Opening message is empty, the first visible assistant bubble is the AI-generated initial question.
- UILib reference examples: not applicable; behavior-only public ChatWebApp runtime change, no Portal UI pattern selection.
- **Component style**: existing ChatWebApp transcript/composer markup and streaming JS are reused.
- **Portal UI Conventions**: not applicable; no Portal tabs/modals/notifications.

## User scenarios and verification

### Bot starts without opening copy (Priority: P1)

Public visitor opens a Bot-initiated chat whose Opening message is empty and sees the assistant start with one AI-generated first question.

**Why is this a priority?**: fixes the owner-selected initiator behavior for the first public chat screen.

**Independent verification**: UI test verifies initial-question stream is emitted for Bot without opening; backend test streams first AI question and verifies persisted assistant message sequence `1`.

**Acceptance scenarios**:

1. **Dano.** active public link for `DialogInitiator.Bot` and empty `OpeningMessage`, ** when** visitor opens the link, ** Then** ChatWebApp requests the initial assistant question without a client message.
2. **Dano.** the initial question stream completes, ** when** session is reloaded, ** then** transcript contains exactly one assistant message sequence `1` and no duplicate initial question.

### Border cases

- Bot with non-empty `OpeningMessage` keeps existing sequence `1` opening and sequence `2` AI initial question behavior.
- Client initiator still renders the empty prompt and does not auto-start AI.
- Existing sessions are not backfilled; fresh/incognito session is required to see new start behavior after changing a template.
- Bot paused sessions must not start AI automatically.

## Requirements

### Functional requirements

- **FR-001**: ChatWebApp MUST mark Bot-initiated sessions as initial-question pending when no transcript messages exist and no AI run has started.
- **FR-002**: `StreamInitialQuestionAsync` MUST support Bot sessions without a persistent opening message.
- **FR-003**: The first AI-generated question for Bot without Opening message MUST persist as `ChatMessageSenderRole.Assistant`, sequence `1`, status `StreamingFinalized`.
- **FR-004**: The same initial-question stream MUST be idempotent across reloads and not create duplicates.
- **FR-005**: Existing Bot + non-empty `OpeningMessage` and Client initiator behavior MUST remain unchanged.

### Authorization and security

- **AUTH-001**: Existing public link/session-token authorization model remains unchanged.
- **AUTH-002**: Existing ChatWebApp POST handlers and antiforgery model remain unchanged.
- **AUTH-003**: Identity APIs are not affected.

### Data and models

- **Substances**: existing `ChatTemplate`, `ChatSession`, `ChatMessage`, `ChatSessionAiRun`.
- **Changes to ApplicationDbContext/EF Core models**: no schema model changes planned; DTO/view model flags may be added.
- **Source of business data**: MS SQL via EF Core.
- **Business settings/tariffs/limits**: existing quota checks/consumption only.
- **File configuration**: Nope.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **SQL security bindings**: not applicable; no users/logins/role memberships.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: existing sessions are not changed.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: It doesn't apply.
- **Checking plan after schema sync**: It doesn't apply.

## Observations and errors

- **Logated events**: existing orchestration requested/started/completed events; add safe diagnostic distinction for initial question without opening if needed.
- **Runtime service debug panel**: existing debug log remains bounded to session diagnostics; no new debug panel storage.
- **User errors**: existing stream error message remains `The assistant is temporarily unavailable. Please try again.`
- **Developer/operational errors**: provider failures and quota blocks remain structured and PII-safe.

## Criteria for success

- **SC-001**: Bot without Opening message emits initial-question stream on first ChatWebApp render.
- **SC-002**: Completed initial stream persists exactly one assistant message sequence `1`.
- **SC-003**: Client initiator keeps existing empty transcript prompt.

## Verification plan

- **Minimum local inspection**: `dotnet build ChatWebApp/ChatWebApp.csproj --no-restore` and `dotnet build Portal/Portal.csproj --no-restore`.
- **Backend checks**: focused `Portal.Tests` for `ChatSessionEntryTests` and `ChatOrchestrationStreamingTests`.
- **UI checks**: `Portal.UiTests/FIX-077-bot-initiator-starts-dialog.cs` via `UiBrowserLauncher`.
- **Pre-fix UI Verification for Bugfix**: run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_077_bot_initiator_starts_dialog` before production fix; expected fail/diagnostic recorded in `quickstart.md`.
- **Post-fix UI Verification for Bugfix**: rerun the same filter after fix and record pass in `quickstart.md`.
- **Git branch/commit for bugfix**: final commit on `FIX-077-bot-initiator-starts-dialog`, message `fix(FIX-077): bot initiator starts dialog`.
- **Launching UI tests**: check `http://localhost:64921/Chats`; if unavailable, use `docker compose -f Util/docker-compose.yml up --build -d`, wait for readiness, run UI filter, then stop compose if started only for tests.
- **Testing `.env.example`**: It doesn't apply.
- **Database checks**: no schema diff; verify `git diff -- Database` is empty.

## Assumptions

- If `OpeningMessage` is empty, no placeholder greeting should be invented.
- Fresh session behavior is required; old sessions are not retroactively changed.
- Real AI provider availability is covered by backend fake-provider tests; UI trace avoids provider dependency where possible.
