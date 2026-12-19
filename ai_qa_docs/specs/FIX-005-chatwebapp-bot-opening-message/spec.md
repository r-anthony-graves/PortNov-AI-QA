# Feature specification: ChatWebApp bot opening message

**Feature Branch**: `FIX-005-chatwebapp-bot-opening-message`
**Created.**: 2026-05-12
**Status**: Closed
**Input description**: “The initial message does not work when bot is selected in the chat, it is necessary that the message is displayed to the user when entering the chat.”

## Purpose and boundaries

- **Purpose of the user script**: The public user should immediately see the initial bot message when entering the chat if the template is configured with `DialogInitiator.Bot`.
- **Outside the region**: Change the editor of templates, attachments, database scheme and Portal dashboard UI.
- **User roles affected**: A public ChatWebApp user; a chat owner indirectly via an already configured template.
- **BRD compliance**: `docs/Product.Name-BRD.md`, public intake chat flow and managed greeting/start dialogue.
- **backlog correspondence**: `docs/Feature-Backlog.md`, `ZFB-005: Configure the chat template and `ZFB-007: Basic client ChatWebApp`.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md`, item `FIX-005`, draft status associated with ZZXPH2ZZ/ZZXPH3ZZ.
- **MVP/US market/out-of-scope check**: The fix is included in the MVP because bot-initiated chat is a basic template setting and affects the first screen of a public user.

## Current defect

- **Observable behavior**: When you first log in to a public chat with `DialogInitiator.Bot` and a filled `OpeningMessage` transcript is empty and shows empty prompt.
- **Expected behaviour**: When you create a new session, `OpeningMessage` immediately appears in transcript as a message.assistant / system; after loading the page, ChatWebApp shows an empty streaming bubble and adds the firstThe AI question is to let the user understand the next step.
- **Reproducibility**: Always for a new session by active public link with bot initiator and non-empty opening message.
- **Influence on the user/business**: The user does not receive an agreed first question/hello, the bot-led intake script starts incorrectly.
- **Probable area of failure**: `ChatWebApp/Services/ChatSessions/ChatSessionService.cs`, creating a new `ChatSession` without the initial `ChatMessage`.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-005-chatwebapp-bot-opening-message.cs`, filter `FullyQualifiedName~FIX_005_chatwebapp_bot_opening_message`; expected fail to fix: opening message not found in `.chat-transcript`, no assistant message sequence 1 in the database.

## Concomitant defect of completion message

- **Observable behavior**: In simple-mode dialog, LLM completes the intake and writes the final answer, but the configured `CompletionMessage` does not appear in ChatWebApp.
- **Expected behaviour**: When simple structured extraction returns `IsComplete=true`, the session ends, `CompletionMessage` is saved by the next transcript message and displayed to the user in the current streaming session without reload.
- **Probable area of failure**: `Portal/Services/ChatAi/CompletionDetectionService.cs`, `Portal/Services/ChatAi/ChatOrchestrationService.cs`, live SSE handling in `ChatWebApp/Pages/Link.cshtml`.

## UI, navigation and coordination

- **Pages affected**: `ChatWebApp/Pages/Link.cshtml`.
- **Shapes affected**: The Composer remains unchanged.
- **Affected tables/lists**: Nope.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: No; existing rendering transcript items are used.
- **Selected and agreed decision**: Create the first assistant message at the start of a new session only for `DialogInitiator.Bot`unempty `OpeningMessage`, then run initial AI turn on the client once after the first render without blocking the downloadpages.
- **Component style**: ChatWebApp uses existing `.chat-message.system` bubbles; Portal INSPINIA conventions are not affected.
- **Portal UI Conventions: Tabs, confirmation dialog and notifications are not applicable.

## User scenarios and verification

### User Story 1 - User sees the bot's launch message (Priority: P1)

The public user opens the link to the bot-initiated chat and immediately sees the initial message configured by the owner.

**Why is this a priority?**: This is a broken first impression and the start of the main chat intake flow.

**Independent verification**: Playwright opens a fresh public link created with `DialogInitiator.Bot` and checks the visible text of the opening message in transcript.

**Acceptance scenarios**:

1. **Dano.** active public link to the template with `DialogInitiator.Bot` and `OpeningMessage`, ** when** the user first opens the link, **then** transcript contains the opening message.
2. **Dano.** **When** initial AI turn is available, **then** transcript contains the first bot question after opening message.
3. **Dano.** the session created after the first login, ** when** the page is reloaded, ** then** the opening message and the first question are not duplicated.

### Border cases

- For `DialogInitiator.Client`, empty transcript and prompt "Start the conversation when you are ready." are saved.
- Empty or whitespace-only `OpeningMessage` does not create an empty message.
- Repeated `ResolveEntryAsync` for an existing session does not add a duplicate of the opening message.

## Requirements

### Functional requirements

- **FR-001**: When starting a new session for `DialogInitiator.Bot`, the system MUST add `OpeningMessage` as the first transcript message.
- **FR-002**: The initial message MUST have `ChatMessageSenderRole.Assistant`, sequence number `1` and accepted/system-generated compatible status.
- **FR-003**: When you re-enter the same session, the system MUST NOT create duplicates of the opening message.
- **FR-004**: For `DialogInitiator.Client`, the behavior of empty transcript MUST NOT change.
- **FR-005**: After displaying the opening message, the system MUST once request the first question from the AI without waiting for the client message.
- **FR-006**: Initial AI question MUST NOT be repeated when reloading or re-entering an existing session.
- **FR-007**: Downloading ChatWebApp SHOULD NOT wait for an LLM response; the user should see the opening message immediately afterrender, and the first AI question should stream in an empty assistant bubble without text `Thinking...`.
- **FR-008**: For a simple-mode session, the system MUST consider the dialogue complete when the persisted structured data state has `Status=Completed` and `IsComplete=true`.
- **FR-009**: At the end of the session, the system MUST save configured `CompletionMessage` as the next assistant/system-generated.Transcript message and transfer it to the final stream event for immediate display in ChatWebApp.

### Authorization and security

- **AUTH-001**: Public access on the existing chat link/session token model does not change.
- **AUTH-002**: POST forms and antiforgery do not change.
- **AUTH-003**: Identity APIs are not affected.

### Data and models

- **Substances**: Existing `ChatTemplate`, `ChatSession`, `ChatMessage` are used.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: MS SQL via EF Core.
- **Business settings/tariffs/limits**: Nope.
- **File configuration**: Nope.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: No need.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: Not applicable.
- **Checking plan after schema sync**: Not applicable.

## Observations and errors

- **Logated events**: Expand the existing PII-safe session start event with the open message flag without logging text; the initial AI run is logged as orchestration request/completion without the question text.
- **User errors**: They don't.
- **Developer/operational errors**: UI regression is diagnosed through Playwright screenshot/html artifacts; backend behavior is covered by the service test.

## Criteria for success

- **SC-001**: Fresh bot-initiated ChatWebApp session shows opening message on the first render.
- **SC-002**: Initial AI turn adds the first question after the opening message and does not repeat the greeting.
- **SC-003**: Client-initiated session continues to show empty transcript prompt.
- **SC-004**: Completed simple-mode ChatWebApp session shows configured completion message.

## Verification plan

- **Minimum local inspection**: `dotnet build ChatWebApp/ChatWebApp.csproj`.
- **Backend checks**: Add/run a relevant `Portal.Tests` or service-level test if the test infrastructure allows you to test `ChatSessionService.StartSessionAsync`.
- **UI checks**: `Portal.UiTests/FIX-005-chatwebapp-bot-opening-message.cs`, fresh link, visible opening message, no duplicate after reload, client-initiated empty state.
- **Pre-fix UI Verification for Bugfix**: Run filter `FullyQualifiedName~FIX_005_chatwebapp_bot_opening_message` before production fix and write the result to `quickstart.md`.
- **Post-fix UI Verification for Bugfix**: Repeat the same filter after correction.
- **Launching UI tests**: According to the project standard through readiness `http://localhost:64921/Chats`, compose if necessary, browser through `UiBrowserLauncher`.
- **Testing `.env.example`**: Not applicable.
- **Database checks**: Not applicable.

## Assumptions

- `CHATWEBAPP_UI_BASE_URL` indicates the launched ChatWebApp; fallback `http://localhost:2515`.
- Opening Message should be stored as a regular transcript message so that Portal Sessions and reload see the same data source.
- Open message text is not logged in order not to expand the PII surface.
