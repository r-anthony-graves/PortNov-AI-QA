# Bugfix specification: FIX-090 Quick Setup final link duplicate

**Feature Branch**: `FIX-090-quick-setup-final-link-duplicate`  
**Created.**: 2026-08-14  
**Status**: Draft  
**Input description**: "Quick Setup final setup link message appears twice; only the second copy is rendered as a link"

## Purpose and boundaries

- **Purpose of the user script**: authorized Portal user confirms Quick Setup artifacts and sees one clear final Agent message with the generated public chat link.
- **Outside the region**: changing artifact creation, System Template selection flow, custom-description LLM inference, transcript persistence policy, link generation defaults, ChatWebApp runtime behavior, Database schema, env configuration or frontend pipeline.
- **User roles affected**: Authorized user of Portal.
- **BRD compliance**: `docs/Product.Name-BRD.md`, MVP chat setup and public link creation flow.
- **backlog correspondence**: `docs/Feature-Backlog.md` item `FB-071: Quick Setup agent`; bugfix tracked as `FIX-090`.
- **Backlog closeout**: not applicable to backlog feature
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md` item `FIX-090`, open until pre/post UI trace, build/no-schema/no-env checks and final commit complete.
- **Git workflow**: dedicated branch `FIX-090-quick-setup-final-link-duplicate` created before backlog/spec/tests/production changes; final commit `fix(FIX-090): quick setup final link duplicate` is required.
- **MVP/US market/out-of-scope check**: in-scope MVP Quick Setup usability correction; no market-specific regulated behavior change.

## Current defect

- **Observable behavior**: after the user confirms Quick Setup, the chat transcript renders two consecutive Agent messages with `Setup is ready. Open this link to test the chat...`; the first is plain text and the second is a clickable link.
- **Expected behaviour**: after confirmation the transcript renders exactly one final Agent message, and that one message contains the clickable public URL.
- **Reproducibility**: consistently after selected System Template flow reaches `Confirm setup` and the confirmation succeeds.
- **Influence on the user/business**: duplicate final output looks unreliable and distracts from the generated test link, even though artifacts are created successfully.
- **Probable area of failure**: `Portal/wwwroot/js/quick-setup.js` response rendering. Backend finalizer returns both `messages[FinalLink]` and `publicUrl`; frontend appends both independently.
- **Pre-fix UI evidence**: add `Portal.UiTests/FIX-090-quick-setup-final-link-duplicate.cs`; filter `FullyQualifiedName~FIX_090_quick_setup_final_link_duplicate`; expected fail before production fix because final Agent article count is 2 instead of 1.

## UI, navigation and coordination

- **Pages affected**: `Quick Setup`.
- **Shapes affected**: Quick Setup composer only as part of the existing confirm path; no new controls.
- **Affected tables/lists**: none.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: none.
- **UI alternatives that require harmonization**: none; owner explicitly reported duplicate final message and asked to fix it through the fix process.
- **Selected and agreed decision**: render final-link response messages as a single message with an anchor and suppress the additional `publicUrl` fallback when a `FinalLink` message has already been rendered.
- **UILib reference examples**: `UILib/chat_view.html`; existing Quick Setup chat panel style remains unchanged.
- **Component style**: existing `_Layout`, `_Navigation`, ibox, Bootstrap and scoped Quick Setup JS are reused; no new frontend dependency.
- **Portal UI Conventions**: no tabs, modal confirmation or notification pattern changes.

## User scenarios and verification

### User history 1 - Single final link message (Priority: P1)

User completes Quick Setup and sees one final Agent message with a clickable test link.

**Why is this a priority?**: the final message is the success state of the wizard; duplication makes the completed flow look broken.

**Independent verification**: run selected-template Quick Setup to confirmation and assert the transcript contains exactly one Agent message with `Setup is ready. Open this link to test the chat:` and exactly one public URL anchor.

**Acceptance scenarios**:

1. **Dano.** Quick Setup selected-template flow is ready for confirmation, ** when** user clicks `Confirm setup`, **then** the transcript contains exactly one final Agent message with the generated link.
2. **Dano.** backend response includes a `FinalLink` message and `publicUrl`, ** when** frontend applies the response, **then**the `FinalLink` message is rendered as the clickable link and `publicUrl` is not appended as a second message.

### Border cases

- Completed responses that contain `publicUrl` but no `FinalLink` message should still show the fallback public URL once.
- Repeated/duplicate confirmation tokens remain handled by the existing backend idempotency path.
- Stored Quick Setup conversation messages are not altered; full transcript persistence remains available for later analysis.
- Quick Setup page-abandon reset behavior remains unchanged.

## Requirements

### Functional requirements

- FR-001: Quick Setup frontend MUST render at most one final public-link Agent message per successful response.
- **FR-002**: A response message with kind `FinalLink` MUST render its embedded URL as a clickable external link.
- **FR-003**: `response.publicUrl` MUST be used only as fallback when no `FinalLink` message was rendered from `response.messages`.
- **FR-004**: Backend finalizer response contract and persistent transcript messages MUST remain unchanged.

### Authorization and security

- **AUTH-001**: no new roles/policies; `/QuickSetup` remains `[Authorize]`.
- **AUTH-002**: existing CSRF-protected POST confirmation path remains unchanged.
- **AUTH-003**: no Identity API changes.

### Data and models

- **Substances**: existing `QuickSetupConversation`, `QuickSetupConversationMessage`, `ChatTemplate`, `ChatLink`.
- **Changes to ApplicationDbContext/EF Core models**: no changes.
- **Source of business data**: existing MS SQL tables.
- **Business settings/tariffs/limits**: no change.
- **File configuration**: no env changes.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **SQL security bindings: not applicable; no SQL users/logins/role memberships.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: No need.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: It doesn't apply.
- **Checking plan after schema sync**: It doesn't apply.

## Observations and errors

- **Logated events**: existing Quick Setup finalization logs remain sufficient; no new logging is needed for a client rendering fix.
- **Runtime service debug panel**: not used.
- **User errors**: unchanged.
- **Developer/operational errors**: focused UI regression catches the response-rendering contract.

## Criteria for success

- **SC-001**: Pre-fix UI test fails on duplicate final Agent messages and post-fix UI test passes.
- **SC-002**: Final success text appears once and contains exactly one clickable public URL anchor.
- **SC-003**: Portal build and UI test project build pass; no Database/env changes are introduced.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore`.
- **Backend checks**: no backend behavior change planned; existing focused Quick Setup finalizer test already asserts response contract.
- **UI checks**: `Portal.UiTests/FIX-090-quick-setup-final-link-duplicate.cs`, desktop viewport, selected-template confirmation, final message count and anchor count.
- **Pre-fix UI Verification for Bugfix**: run focused FIX-090 UI test before production code changes; expected fail on duplicate final Agent message.
- **Post-fix UI Verification for Bugfix**: rerun the same focused UI test after fix and record pass in `quickstart.md`.
- **Git branch/commit for bugfix**: branch `FIX-090-quick-setup-final-link-duplicate`; final commit `fix(FIX-090): quick setup final link duplicate`.
- **Launching UI tests**: check `http://localhost:64921/Chats`; if needed run `docker compose -f Util/docker-compose.yml up --build -d`; then `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_090_quick_setup_final_link_duplicate`; stop compose stack if it was started only for this run.
- **Testing `.env.example`**: It doesn't apply.
- **Database checks**: no schema change; run source diff/no-schema check.
- **Feature Backlog Closeout: Not applicable.

## Assumptions

- User-facing Quick Setup copy remains English.
- The backend can continue to expose `PublicUrl` for clients/diagnostics; frontend is responsible for avoiding duplicate rendering.
- The selected-template flow from `FIX-089` remains the reproduction path because it avoids LiteLLM and reaches confirmation deterministically.
