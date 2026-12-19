# Bugfix specification: FIX-070 Support ticket requires description

**Feature Branch**: `FIX-070-support-ticket-requires-description`
**Created.**: 2026-07-22
**Status**: Draft
**Input description**: "If the Help & Technical support chat before the create ticket command was a regular dialog, ticket-flowshould not consider the old message as a description of the problem; with a new ticket intention, you must first request a descriptionproblems.

## Purpose and boundaries

- **Purpose of the user script**: the user explicitly creates a new support ticket after a regular support chat dialog andreceives a question about describing a new problem if the current message does not contain an explicit problem description.
- **Outside the region**: Transfer ticket-flow to LLM, change email gateway, delivery statuses, SMTP/env, Database schema, ticket recipient settings, Identity login source, rate limit, UI layout, frontend pipeline.
- **User roles affected**: Authorized Portal user with access to Help & Technical support chat.
- **BRD compliance**: `docs/Product.Name-BRD.md`, MVP self-service support/helpdesk escalation.
- **backlog correspondence**: `docs/Feature-Backlog.md`: `ZFB-066: Email Ticket Support'; bugfix `FIX-070`.
- **Backlog closeout: not applicable to bugfix.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md` item `FIX-070`, status open to pre/post trace, focused tests, build and final commit.
- **Git workflow**: dedicated branch `FIX-070-support-ticket-requires-description` is created prior to changing Bug Backlog/spec/tests/production- code; final commit is mandatory, expected `fix(FIX-070): support ticket requires description` message.
- **MVP/US market/out-of-scope check**: The fix is included in the MVP as correctness fix for completed FB-066 ticket escalation.

## Current defect

- **Observable behavior**: After a regular dialogue, such as `where I can create a chat?`, the user writes `create ticket`; ticket-flow takes the old user message from history as `ProblemDescription` and immediately asks for criticality.
- **Expected behaviour**: A new explicit `create ticket` without explicit problem description should start drafting and ask `Please briefly describe the problem...`; an old non-ticket history should not fill the problem description of the new ticket.
- **Reproducibility**: Replays when history has a previous user message at least 12 characters long, similar to a problem description for a deterministic extractor.
- **Influence on the user/business**: Tickets can be sent with an incorrect description of the problem, the support team gets a false context.
- **Probable area of failure**: `SupportTicketFieldExtractor.Extract(...)` combines all user messages from history with the current message; with the new draft, this allows the old non-ticket history to fill in `ProblemDescription`.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-070-support-ticket-requires-description.cs`, filter `FullyQualifiedName~FIX_070_support_ticket_requires_description`, expected fail before production fix: after normal chat history + `create ticket` UI does not show description prompt.

## UI, navigation and coordination

- **Pages affected**: Authorized Portal pages with floating Help & Technical support chat; UI trace uses `/Chats`.
- **Shapes affected**: existing support chat input only.
- **Affected tables/lists**: Nope.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: The server-side collection behavior changes.
- **Selected and agreed decision**: when creating a new ticket draft, use the current ticket-intent message toextraction, not all previous non-ticket history. Existing multi-turn draft continues to use ongoing ticket drafthistory.
- **UILib reference examples**: not applicable, visual/UI layout does not change.
- **Component style**: existing support chat widget remains unchanged.
- **Portal UI Conventions**: not applicable; tabs/confirmation/notifications does not change.

## User scenarios and verification

### User Story 1 - A new ticket after a regular question (Priority: P1)

The user first asks the usual support bot question, then asks to create a ticket. If the `create ticket` team is notexplicit description, the bot asks for a description of the problem rather than reusing the past question.

**Why is this a priority?**: This is a user-visible defect and the source of incorrect support tickets.

**Independent verification**: Backend streaming test and Playwright trace with the usual history before `create ticket`.

**Acceptance scenarios**:

1. **Dano.** In history there is a non-ticket user message `where I can create a chat?`, ** when** the user sends `create ticket`, ** then** support chat responds promptly to the description of the problem.
2. **Dano.** The user sends `create ticket` with explicit `Problem: Export fails...`, **When** all required fields are present, **then** existing all-fields-in-one-message submit path is saved.

### Border cases

- Ongoing ticket draft with `TicketDraftId` may still use the conversation turns from that draft to collect missing fields.
- Explicit problem labels (`Problem:`, `Issue:`, `Description:` / Russian equivalents) in the same ticket-intent message remain accepted.
- Non-ticket RAG fallback remains unchanged.
- No raw problem/contact values should be added to logs or debug panel beyond existing safe behavior.

## Requirements

### Functional requirements

- **FR-001: New ticket draft MUST ignore previous non-ticket support chat history when deciding whether `ProblemDescription` is present.
- **FR-002**: New draft with message `create ticket` and no explicit problem description MUST ask for problem description before criticality/contact.
- **FR-003**: Existing multi-turn ticket draft MUST continue collecting criticality/contact from later user turns.
- **FR-004**: All-fields-in-one-message path MUST continue submitting when current ticket-intent message contains explicit description, criticality and contact.
- **FR-005**: Fix MUST NOT change email delivery transport, recipient settings, ticket table schema, rate limit or user-facing success/failure copy.

### Authorization and security

- **AUTH-001**: Support chat remains authenticated-only in Portal.
- **AUTH-002**: Existing support chat POST validation/antiforgery behavior remains unchanged.
- **AUTH-003**: Identity login remains source of truth for ticket login.

### Data and models

- **Substances**: existing runtime `SupportTicketDraft` and persistent `SupportTicket`.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: existing MS SQL `SupportTickets` only when submitted.
- **Business settings/tariffs/limits**: No change.
- **File configuration**: No change.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **SQL security bindings: not applicable.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: No need.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: No need.
- **Checking plan after schema sync**: It doesn't apply.

## Observations and errors

- **Logated events**: existing `SupportTicketIntentDetected`, draft missing/completed and delivery events remain sufficient.
- **Runtime service debug panel**: existing sanitized messages remain unchanged; no new raw PII.
- **User errors**: existing support ticket prompts/success/failure copy remain unchanged.
- **Developer/operational errors**: backend tests cover extractor boundary.

## Criteria for success

- **SC-001**: Pre-fix UI trace reproduces the wrong skip-description behavior; post-fix UI trace passes and sees description prompt.
- **SC-002**: Focused backend tests verify new draft ignores prior non-ticket history but all-fields-in-one-message still submits.
- **SC-003**: `dotnet build Portal/Portal.csproj --no-restore` succeeds; no Database/env-template changes.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore --output TestResults/FIX-070-build/out`.
- **Backend checks**: `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter "FB066"|FIX070"`.
- **UI checks**: `Portal.UiTests/FIX-070-support-ticket-requires-description.cs`; no visual layout changes.
- **Pre-fix UI Verification for Bugfix**: run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_070_support_ticket_requires_description`; expected fail before production fix.
- **Post-fix UI Verification for Bugfix**: same filter must pass after fix; result recorded in `quickstart.md`.
- **Git branch/commit for bugfix**: final commit on `FIX-070-support-ticket-requires-description`, message `fix(FIX-070): support ticket requires description`.
- **Launching UI tests**: standard `/Chats` readiness check, compose fallback if needed, browser via `UiBrowserLauncher`.
- **Testing `.env.example`**: It doesn't apply.
- **Database checks**: no schema/env changes; confirm via git diff.
- **Feature Backlog Closeout: Not applicable to bugfix.

## Assumptions

- The support ticket flow remains deterministic/server-owned for this fix.
- A plain `create ticket` is a command to start a new ticket, not a problem description.
- Explicit labeled descriptions in the same user message are safe to accept for one-turn ticket creation.
