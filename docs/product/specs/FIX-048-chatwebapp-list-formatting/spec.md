# Feature specification: ChatWebApp list message formatting

**Feature Branch**: `FIX-048-chatwebapp-list-formatting`  
**Created.**: 2026-06-24  
**Status**: Draft  
**Input description**: In chatwebapp, the formatting of the message is not entirely correct. So, Poral sessions messageWith options for booking go each on a new line and in chatwebapp all on one line. You have to do it like Portal.If this is a list, the option should be shown on a new line for readability.

## Purpose and boundaries

- **Purpose of the user script**: ChatWebApp should show list-like assistant messages with string transfers saved, as Portal Sessions transcript already does.
- **Outside the region**: Do not add markdown renderer, HTML rendering of model text, new UI framework, new frontend pipeline, appointment orchestration changes, prompt contract, schema, env vars or Portal navigation/layout.
- **User roles affected**: the end client of ChatWebApp; the owner of Portal indirectly expects the coincidence of transcript readability between ChatWebApp and Portal Sessions.
- **BRD compliance**: Supports client chat transcript and appointment booking readability from `docs/Product.Name-BRD.md`.
- **backlog correspondence**: associated with `FB-007`, `FB-010` and `FB-053` in `docs/Feature-Backlog.md`; a separate bugfix `FIX-048`.
- **Backlog closeout**: Not applicable.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md` item `FIX-048`, source report is owner-provided ChatWebApp vs Portal Sessions formatting discrepancy.
- **Git workflow**: Dedicated branch `FIX-048-chatwebapp-list-formatting` is created prior to changing Bug Backlog/spec/tests/production- code; final commit is mandatory.
- **MVP/US market/out-of-scope check**: MVP client chat usability; improves readability for appointment options without changing business behavior

## Current defect

- **Observable behavior**: assistant message with booking options saved as newline-separated text renders in Portal Sessions as separate visual lines, but ChatWebApp collapses those line breaks in the message bubble.
- **Expected behaviour**: ChatWebApp message body preserves newline-separated options so each option appears on its own line, matching Portal Sessions readability.
- **Reproducibility**: reproducible when a persisted or streamed ChatWebApp message contains text such as `Available options:\n1. ...\n2. ...\n3. ...`.
- **Influence on the user/business**: appointment options become harder to scan on mobile; clients may miss options or misunderstand booking choices.
- **Probable area of failure**: ChatWebApp renders message bodies in `<p>` elements without `white-space: pre-wrap`; Portal Sessions uses `.portal-chat-message-body { white-space: pre-wrap; }`.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-048-chatwebapp-list-formatting.cs` seeds a ChatWebApp transcript with newline-separated booking options and expects preserved line wrapping.

## UI, navigation and coordination

- **Pages affected**: existing ChatWebApp public link page; Portal Sessions is reference behavior only.
- **Shapes affected**: Nope.
- **Affected tables/lists**: no new list component; newline-separated text inside existing chat bubbles.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: Nope.
- **Selected and agreed decision**: preserve plain-text line breaks in existing ChatWebApp message bubbles via CSS/DOM text rendering; keep text HTML-encoded through Razor/textContent.
- **UILib reference examples**: `UILib/chat_view.html` reviewed as chat surface reference; no new UI/navigation pattern required.
- **Component style**: keep existing ChatWebApp CSS classes and bubble layout; no Portal INSPINIA component changes.
- **Portal UI Conventions**: no tabs, confirmation dialogs or notifications involved; no new Portal UI controls.

## User scenarios and verification

### User history 1 - Booking options stay readable (Priority: P1)

The customer sees the agent’s message with multiple booking options and can scan each option on a separate line.

**Why is this a priority?**: Reported defect and direct readability issue for appointment booking.

**Independent verification**: seed persisted ChatWebApp assistant message with newline-separated options and verify CSS/line boxes preserve the line breaks.

**Acceptance scenarios**:

1. **Dano.** assistant message body contains newline-separated booking options, ** when** client opens ChatWebApp, **then** each option appears on its own visual line.
2. **Dano.** Message text is plain text, ** when** ChatWebApp renders it, **then** the browser does not interpret model text as HTML.

### Border cases

- Existing single-line messages must keep normal compact bubble spacing.
- Long option labels must wrap inside the bubble without horizontal overflow.
- Streamed assistant text and realtime operator messages use the same message paragraph styling.
- Attachment cards are not affected.

## Requirements

### Functional requirements

- **FR-001**: ChatWebApp MUST preserve newline characters in non-attachment chat message bodies as visual line breaks.
- **FR-002**: ChatWebApp MUST continue to render message bodies as text, not unsafe HTML.
- **FR-003**: The fix MUST apply to server-rendered transcript messages, streamed messages appended by `Link.cshtml` JavaScript and realtime operator messages appended by `chat-client-session-realtime.js`.
- **FR-004**: The fix MUST not introduce horizontal overflow on mobile chat view.

### Authorization and security

- **AUTH-001**: No authorization changes.
- **AUTH-002**: No new POST/state-changing UI actions.
- **AUTH-003**: Identity APIs are not changed.

### Data and models

- **Substances**: existing `ChatMessage` and ChatWebApp transcript view models.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: existing MS SQL chat transcript.
- **Business settings/tariffs/limits**: Nope.
- **File configuration**: Nope.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: Nope.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: Not applicable.
- **Checking plan after schema sync**: Not applicable.

## Observations and errors

- **Logated events**: no new logging; visual rendering only.
- **Runtime service debug panel**: Not used.
- **User errors**: no new user-facing errors.
- **Developer/operational errors**: UI regression captures CSS/line rendering diagnostics.

## Criteria for success

### Measurable results

- **SC-001**: Pre-fix UI regression fails or records diagnostic because ChatWebApp message paragraph does not preserve line breaks.
- **SC-002**: Post-fix UI regression passes for newline-separated booking options.
- **SC-003**: Relevant build/test checks pass and no schema/env changes are present.

## Verification plan

- **Minimum local inspection**: `dotnet build ChatWebApp/ChatWebApp.csproj --no-restore`.
- **Backend checks**: not required for CSS-only rendering; run targeted build.
- **UI checks**: `Portal.UiTests/FIX-048-chatwebapp-list-formatting.cs`; uses `UiBrowserLauncher`; checks mobile viewport, no horizontal overflow and preserved newline line boxes.
- **Pre-fix UI Verification for Bugfix**: run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_048_chatwebapp_list_formatting` before production changes.
- **Post-fix UI Verification for Bugfix**: rerun the same UI test after fix.
- **Git branch/commit for bugfix**: current branch must be `FIX-048-chatwebapp-list-formatting`; final commit message `fix(FIX-048): chatwebapp list formatting`.
- **Launching UI tests**: follow standard `/Chats` readiness and compose/local fallback flow.
- **Testing `.env.example`**: Not applicable.
- **Database checks**: no schema changes; verify no `Database/` changes.
- **Feature Backlog Closeout**: Not applicable.

## Assumptions

- The intended list format is newline-separated plain text from the runtime/model, not markdown-to-HTML conversion.
- Matching Portal Sessions means preserving line breaks, not changing ChatWebApp bubble structure.
