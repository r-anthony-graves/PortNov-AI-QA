# Feature Specification: Pre-chat notice for ChatWebApp

**Feature Branch**: `FB-068-pre-chat-notice`
**Created.**: 2026-07-29
**Status**: Draft
**Input description**: Add a page to ChatWebApp before opening the chat with centered text: `You are entering AI-assisted chat`,`[Chat Title]`, `Information will be shared with the link owner and may be processed by service providers.`, `By entering this chat you also agree to the Terms of service and Privacy Policy`, links to Terms/Privacy and the `Enter Chat` button. You can take it from the current index page.

## Purpose and boundaries

- **Purpose of the user script**: Prior to AI-assisted public chat, the end customer receives an explicit, understandable notification.that the information will be transmitted to the owner of the link and can be processed by service providers, and goes to chatOnly after pressing `Enter Chat`.
- Outside the region: Do not change AI orchestration, system prompt/extraction rules, transcript persistence, attachments, quotas,link generation, Portal template editor, billing, tariffs, password validation rules, blocked/completed/unavailable states, legal documentText, database schema, migrations or long-term acceptance history.
- **User roles affected**: End Customer that opens a public chat link without Portal login.
- **BRD compliance**: `docs/Product.Name-BRD.md`: End Customer role and public chat flow; AI-assisted dialogue and business data collection; privacy/compliance expectations for US MVP.
- **backlog correspondence**: `docs/Feature-Backlog.md`, item `ZFB-068: Pre-chat notice for AI-assisted chat`.
- **Backlog closeout**: After successful implementation and validation of the item `FB-068` in `docs/Feature-Backlog.md` should be updated with `[ ]` on`[x]` until final commit. If the implementation is blocked, the item remains open and the blocker is recorded in the final report.
- **Bug Backlog Compliance**: This is a backlog feature, not a bugfix.
- **Git workflow**: Work is done in branch `FB-068-pre-chat-notice`.
- **MVP/US market/out-of-scope check**: Ficha enters the US MVP as privacy/legal disclosure before public AI-assisted chat. It does not add HIPAA-covered workflow, regulated health intake, separate BAA flow, or medical intake logic.

## Clarifications

### Session 2026-07-29

- Q: What scope do you need to remember to press `Enter Chat` so that you don’t show the notice again? A: Per public link + current ChatWebApp session token/browser session; resets at a new session or browser.

## Current defect * (not applicable to FB-068) *

- Not applicable: This is a new backlog feature, not a defect fix.

## UI, navigation and coordination * (required for UI changes) *

- **Pages affected**: Public ChatWebApp link page before switching to an existing chat UI on the `/{identifier}` route.
- **Shapes affected**: New `Enter Chat` action; the existing password gate form remains unchanged.
- **Affected tables/lists**: Nope.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: ChatWebApp public flow does not use Portal navigation.
- **UI alternatives that require harmonization**: Nope. Owner has already opted for a separate centered pre-chat screen before opening the chat.
- **Selected and agreed decision**: Separate centered screen in the style of the current `ChatWebApp/Pages/Index.cshtml`: light background, compact centered panel/card, Product.Name.LinkZ logo/title treatment, clear text hierarchy, one primary button `Enter Chat`.
- **UILib reference examples**: There is no suitable direct example for ChatWebApp public interstitial in `UILib/`; verified`UILib/buttons.html` as a general reference for primary action, but layout is taken from the current `ChatWebApp/Pages/Index.cshtml` because it is an existing one.Canonical public ChatWebApp style.
- **Component style**: Use standalone ChatWebApp styling, without Portal `_Layout`, `_Navigation`, `_TopNavbar`, ibox, sidebar or authenticated Portal shell. UI should be responsive, centered, without overlaying text on mobile/desktop.
- **Portal UI Conventions**: `docs/Portal-UI-Conventions.md` is not applicable to tabs, confirmation dialogs and notifications in this public ChatWebAppGeneral requirements for predictable primary action and no visual conflicts remain.

## User scripts and check *(required)*

### User Story 1 - Sign in to regular AI chat via notice (Priority: P1)

End Customer opens a valid public link, first sees a short AI/data disclosure, then clicks `Enter Chat` and enters an existing chat.

**Why is this a priority?**: This is the main legal/privacy disclosure before starting an AI-assisted dialogue and transferring data to the link owner.

**Independent verification**: Open the valid public chat link in the new browser/session context and check that transcript/composer and initial AI flow are not available before `Enter Chat`, and after clicking the current chat UI opens.

**Acceptance scenarios**:

1. **Dano.** A valid public chat link that should open the chat state, **When** End Customer opens the link for the first timefor this link in the current ChatWebApp session token/browser session, **then** it sees the centered notice with the exact title`You are entering AI-assisted chat`, chat name, disclosure text, links Terms/Privacy and button `Enter Chat`.
2. **Dano.** End Customer is on a pre-chat notice, ** when** it clicks `Enter Chat`, **then** the existing ChatWebApp chat UI is opened for that link without additional registration or Portal login.

---

### User History 2 - Preserve existing gated/unavailable flows (Priority: P1)

End Customer should not see a pre-chat notice in place of existing security states: password gate, blocked, completed, abandoned or unavailable.

**Why is this a priority?**: The feature should not break the availability, security, and current business logic of public links.

**Independent verification**: Check the password-protected link and one unavailable link separately from the regular valid chat.

**Acceptance scenarios**:

1. **Dano.** Password-protected public link with no password entered, **When** End Customer opens the link, **then**The existing password gate is displayed first, and the pre-chat notice appears only after the successful password step and before the first step.actual chat UI.
2. **Dano.** a link to a blocked, completed, abandoned or unavailable state, ** when** End Customer opens the link, **then** the existing state page/message is displayed without pre-chat notice and without the `Enter Chat` button.

---

### User history 3 - Behavior after login and direct action (Priority: P2)

After `Enter Chat`, the user should not get stuck on notice with a normal refresh/back, and attempts to send a message before login should not create transcript or AI response.

**Why is this a priority?**: This maintains normal UX and closes the risk of circumventing notice through direct POST/stream endpoints.

**Independent verification**: After `Enter Chat` update the page in the same browser/session context; separately try to perform chat action without prior `Enter Chat`.

**Acceptance scenarios**:

1. **Dano.** End Customer has already pressed `Enter Chat` for this public link in the current ChatWebApp session token/browser session, ** when**It updates the page or returns to browser navigation, **then** opens chat UI without re-note.
2. **Dano.** The current ChatWebApp session token/browser session has not yet passed `Enter Chat` for this public link, **when**Direct chat action is performed before entering, **then** new message, attachment, transcript turn or AI response is notThe user is sent to notice or receives a secure non-destructive error.

### Border cases

- If the chat title is missing or empty, the notice shows a neutral fallback `Chat` so that the second text block is not empty.
- Terms/Privacy links must remain accessible from the keyboard and lead to public legal pages (`/Terms`, `/Privacy`) even if ChatWebApp and Portal are hosted on different hostnames.
- Notice must not run initial AI question, streaming response or message persistence before `Enter Chat`.
- Notice should fit correctly on a narrow mobile viewport without cropping text, horizontal scrolling or overlapping a button.
- Existing password gate, completed, blocked, abandoned, not found and server error states retain current copy/behavior, except for subsequent notice after a successful password gate.

## Requirements * (required)*

### Functional requirements

- **FR-001: The system MUST show a pre-chat notice before the first display of transcript, composer, initial AIQuestion or streaming AI flow for a valid public chat link that is ready to open the chat state.
- **FR-002**: Notice MUST contain an accurate heading `You are entering AI-assisted chat`.
- **FR-003**: Notice MUST show the chat title as a separate line; if the title is missing or consists only of whitespace, MUST use fallback `Chat`.
- **FR-004**: Notice MUST contain `Information will be shared with the link owner and may be processed by service providers.`
- **FR-005**: Notice MUST contain the text `By entering this chat you also agree to the Terms of service and Privacy Policy`, where `Terms of service` and `Privacy Policy` are links to public legal pages.
- **FR-006**: Notice MUST contain exactly one primary action `Enter Chat` button that translates End Customer to an existing chat UI for the current link.
- **FR-007**: Password-protected links MUST save the existing password gate first step; after successful password step End Customer MUST see pre-chat notice before chat UI.
- **FR-008**: Links in a blocked, completed, abandoned, not found or unavailable state MUST NOT show a pre-chat notice and MUST retain existing state-specific behavior.
- **FR-009**: After `Enter Chat` for a specific public link in the current ChatWebApp session token/browser session, the system is NOTMUST re-show the notice to normal refresh/back navigation; new session or other browser MUST see againnotice.
- **FR-010**: Attempts to send a message, attachment or stream action to `Enter Chat` MUST NOT create a custom transcript turn, attachment record or AI response.
- **FR-011**: Feecha MUST NOT add database-backed history of acceptance of Terms/Privacy; `Enter Chat` is a session-scoped gating action for public chat UX.
- **FR-012**: Feecha MUST NOT change existing plan limits, quota checks, chat resolution rules, AI provider selection, message retention or attachment limits.

### Authorization and security

- **AUTH-001**: Pre-chat notice is available on the public ChatWebApp link and does not require a Portal account, authenticated user role or Identity login.
- **AUTH-002**: Any state-changing action that captures the transition through `Enter Chat` or sends chat data MUSTpass server-side validation for the current link/session scope; POST actions must use the existing CSRF/antiforgeryproject pattern.
- **AUTH-003**: Operations with Portal users/roles do not participate in feature; Identity APIs do not change.

### Data and models

- **Substances**: Public chat link/session, chat template title, pre-chat entry flag keyed by public link + current ChatWebApp session token/browser session.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: Existing ChatWebApp/Portal service APIs and MS SQL data are already used for link resolution, template title and session state.
- **Business settings/tariffs/limits**: There are no new settings, tariffs or limits.
- **File configuration: No new secrets. If `/Terms` and `/Privacy` links require absolute Portal public baseURL for separate hosting ChatWebApp/Portal, use existing non-secret public base URL mechanism or addSeparate non-secret setting with secure placeholder in `.env.example`.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **SQL security bindings**: SQL users/logins/server principals/role memberships are not and should not be included in ZZXPH0Z, DACPAC or schema sync.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: No need.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: Not applicable: schema sync is not required.
- **Checking plan after schema sync**: Not applicable: schema sync is not required.

## Observations and errors

- **Logated events**: Sanitized events to display notice, successful `Enter Chat` and block direct chat action to `Enter Chat`.Logs should not contain message text, attachment contents, full personal data, legal text body or secrets.
- **Runtime service debug panel**: The feature does not require runtime debug panel, SignalR updates or DB persistence for debug events.
- **User errors**: If you log in to chat after notice, use existing unavailable/error states ChatWebApp or secure message without disclosing internal reasons.
- **Developer/operational errors**: Log enough context to diagnose route/link/session state without PII-heavy payloads and without transcript content.

## Success criteria * (required)*

### Measurable results

- **SC-001**: 100% first-time valid public chat opens for public link in the new ChatWebApp session token/browser session show pre-chat notice to transcript, composer or AI response.
- **SC-002**: After clicking `Enter Chat` End Customer enters the existing chat UI in one user action and can continue the standard chat flow.
- **SC-003**: Password-protected and unavailable links retain current gates/states; pre-chat notice appears only for chat-ready flow.
- **SC-004**: Terms/Privacy links are visible, clickable and lead to public legal pages on desktop and mobile.
- **SC-005**: UI notice passes desktop and mobile check without horizontal scrolling, text overlay or clipped button.

## Verification plan

- **Minimum local inspection**: `dotnet build ChatWebApp/ChatWebApp.csproj --no-restore`; if the implementation affects the shared Portal legal URL/config code, additionally `dotnet build Portal/Portal.csproj --no-restore`.
- **Backend checks**: Add or update relevant tests for pre-chat gating by public link + current ChatWebApp session token/browser session, password/unavailable branch preservation and direct chat action before `Enter Chat`.
- **UI checks**: Add/update Playwright UI tests to `Portal.UiTests` for valid public link, password-protected flow, unavailable flow, refresh-after-enter and mobile viewport. Tests should use common `Portal.UiTests/UiBrowserLauncher.cs`.
- **Pre-fix UI Verification for Bugfix**: Not applicable to `FB-068`.
- **Post-fix UI Verification for Bugfix**: Not applicable to `FB-068`.
- **Git branch/commit for bugfix**: Not applicable to `FB-068`.
- **Launching UI tests**: Check availability of `http://localhost:64921/Chats` and ChatWebApp test URL; if Portal/ChatWebApp is not running, raise the stack`docker compose -f Util/docker-compose.yml up --build -d`, wait for readiness, start `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter <FB-068 filter>`, then stop the compose stack if it was raised only for the test.
- **Testing `.env.example`**: It does not apply if the implementation reuses the existing public base URL mechanism; if a new non-secret legal/public base URL is added, update `.env.example` without real secrets.
- **Database checks**: Not applicable; Database project/schema sync must not be changed.
- **Feature Backlog Closeout**: After successful implementation and validation, update `docs/Feature-Backlog.md` item `FB-068` to `[x]`.Include this change in the final commit. Until the implementation is completed, the item remains `[ ]`.

## Assumptions

- Chat title is taken from the existing title/template data, which is already displayed in the ChatWebApp header.
- `Enter Chat` is required as UX/legal gating action for a specific public link in the current ChatWebApp session token/browser session, but not as a separate database-backed legal acceptance ledger.
- For password-protected links, the current password gate is first saved so that the notice does not extend access to the secure chat flow.
- Public legal pages already exist in Portal on `/Terms` and `/Privacy`; ChatWebApp must link to them correctly for the current deployment topology.
