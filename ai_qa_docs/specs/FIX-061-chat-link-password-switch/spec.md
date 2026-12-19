# FIX-061 Chat link password switch

**Feature Branch**: `FIX-061-chat-link-password-switch`
**Created.**: 2026-07-07  
**Status**: Implemented  
**Input description**: On the page Chat Templates -> Edit Chat -> Links, you need to change the usual checkbox Password protected to UILib/form_advanced.html Custom switch - onoffswitch-inner

## Purpose and boundaries

- **Purpose of the user script**: The owner of the chat template in Links tab includes password protection through a visual custom switch in the style of INSPINIA, and not through a regular checkbox.
- **Outside the region**: Change backend rules password protection, password hashing, public link behavior, ChatWebApp password gate, quotas, QR code, Database schema, new frontend pipeline or new UI framework.
- **User roles affected**: Authorized owner of chat template.
- **BRD compliance**: `docs/Product.Name-BRD.md`, self-service configuration and sharing of chat links for MVP business users.
- **backlog correspondence**: Bugfix is associated with `docs/Feature-Backlog.md` item `ZFB-006: Chat link management; no separate `FB-XXX` is created.
- **Backlog closeout**: Not applicable to bugfix.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md`, item `FIX-061`, owner request from 2026-07-07.
- **Git workflow**: Dedicated branch `FIX-061-chat-link-password-switch` created before changing Bug Backlog/spec/tests/production- code; final commit is mandatory.
- **MVP/US market/out-of-scope check**: Fix improves existing MVP chat link management UI without expanding product scope.

## Current defect

- **Observable behavior**: On the `Chat Templates -> Edit Chat -> Links` page, the `Password protected` field appears as a regular browser checkbox; inline edit link also uses a regular checkbox for password toggle.
- **Expected behaviour**: Both password toggle use custom switch from `UILib/form_advanced.html` with `onoffswitch-inner` and `onoffswitch-switch`, retaining the existing form binding and password field show/hide behavior.
- **Reproducibility**: Always on the Links tab for saved chat template, in the create-link form and in the open inline edit bar existing link.
- **Influence on the user/business**: The UI does not match the INSPINIA-selected form pattern and appears less consistent with other Portal controls.
- **Probable area of failure**: Razor markup in `Portal/Views/Chats/_LinksTab.cshtml`; CSS classes already exist in `Portal/wwwroot/css/style.css`.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-061-chat-link-password-switch.cs`, filter `FullyQualifiedName~FIX_061_chat_link_password_switch`, expected fail/diagnostic without `.onoffswitch .onoffswitch-inner` around password toggles.

## UI, navigation and coordination

- **Pages affected**: `Chat Templates -> Edit Chat -> Links`.
- **Shapes affected**: Create chat link form; inline edit chat link form.
- **Affected tables/lists**: Existing Links table inline edit row only.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: Owner explicitly selected `UILib/form_advanced.html` custom switch.
- **Selected and agreed decision**: Replace ordinary checkbox markup with local `onoffswitch` markup while keeping `name="PasswordProtected"`, `value="true"`, checked/disabled state and `.chat-link-password-toggle` hook on the input.
- **UILib reference examples**: `UILib/form_advanced.html`, lines with `onoffswitch`, `onoffswitch-inner`, `onoffswitch-switch`.
- **Component style**: Existing Razor partial, Bootstrap grid/form groups, INSPINIA `onoffswitch` CSS already included in `Portal/wwwroot/css/style.css`; no new dependency.
- **Portal UI Conventions**: Existing tabs pattern remains; no confirmation dialog or notification changes; native `alert`/`confirm` not used.

## User scenarios and verification

### Create-link password toggle is a custom switch (Priority: P1)

`Password protected` rendered as a custom switch in the create-link form.

**Why is this a priority?**: Owner-requested visual correction in the primary link workflow.

**Independent verification**: Open saved chat template Links tab and assert create-link password toggle is inside `.onoffswitch` with `.onoffswitch-inner` and `.onoffswitch-switch`.

**Acceptance scenarios**:

1. **Dano.** saved chat template, ** when** Links tab rendered, **then** create-link `Password protected` uses `onoffswitch` markup.
2. **Dano.** user toggles the switch, ** when it becomes checked, ** then** existing password field show/hide behavior still works.

### Inline edit password toggle is a custom switch (Priority: P1)

Edit row for an existing link and sees the password toggle rendered as the same custom switch pattern.

**Why is this a priority?**: The page should not mix the new custom switch with the old checkbox for the same concept.

**Independent verification**: Expand an existing link edit row and assert its password toggle has `onoffswitch-inner`/`onoffswitch-switch` while retaining checked state for password-protected links.

**Acceptance scenarios**:

1. **Dano.** existing password-protected link, ** when ** edit row opens, ** then ** password toggle is checked and rendered as a custom switch.
2. **Dano.** existing unprotected link, ** when ** edit row opens, ** then ** password toggle is unchecked and rendered as a custom switch.

### Border cases

- Unsaved create state must keep the switch disabled when Links controls are disabled.
- `chat-link-password-toggle` JavaScript selector must continue to find each checkbox input.
- POST binding must continue to submit `PasswordProtected=true` only when checked.
- Existing `.onoffswitch` CSS should be reused without changing global switch styles.

## Requirements

### Functional requirements

- **FR-001**: Create-link `Password protected` control MUST render as `UILib/form_advanced.html` custom switch markup with `.onoffswitch-inner`.
- FR-002: Inline edit password control MUST render as the same custom switch markup.
- **FR-003**: Checkbox inputs MUST keep existing names, values, checked states and `.chat-link-password-toggle` class.
- FR-004: Existing password field visibility behavior MUST keep working when the switch changes.

### Authorization and security

- **AUTH-001**: Owner-scope and authorization checks for chat link create/update routes do not change.
- **AUTH-002**: Existing POST forms keep antiforgery tokens and server-side password validation.
- **AUTH-003**: Identity APIs do not change.

### Data and models

- **Substances**: Existing `ChatLink`.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: Existing MS SQL chat link data through current MVC services.
- **Business settings/tariffs/limits**: No change.
- **File configuration**: Nope.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **SQL security bindings**: Not applicable; users/logins/server principals/role memberships are not added.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: No need.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: Not applicable.
- **Checking plan after schema sync**: Not applicable.

## Observations and errors

- **Logated events**: No new server logs; Visual Razor markup fix only.
- **Runtime service debug panel**: Not used.
- **User errors**: Existing validation messages for password-required behavior remain unchanged.
- **Developer/operational errors**: UI regression captures DOM contract and toggle behavior.

## Criteria for success

- **SC-001**: Create-link password toggle contains `.onoffswitch-inner` and `.onoffswitch-switch`.
- **SC-002**: Inline edit password toggle contains `.onoffswitch-inner` and `.onoffswitch-switch`.
- **SC-003**: Toggling either control still reveals the related password input and submits through the existing MVC binding.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore`.
- **Backend checks**: `dotnet test Portal.Tests/Portal.Tests.csproj --filter "ChatLin" k|FB006"` if relevant tests are present; otherwise document no backend logic change.
- **UI checks**: `Portal.UiTests/FIX-061-chat-link-password-switch.cs`; adjacent FB-006/FB-062 Links tab smoke if needed.
- **Pre-fix UI Verification for Bugfix**: Run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_061_chat_link_password_switch` before production fix; fail on missing `.onoffswitch-inner` is expected.
- **Post-fix UI Verification for Bugfix**: The same test must pass after the Razor markup fix.
- **Git branch/commit for bugfix**: Work is on `FIX-061-chat-link-password-switch`; final commit message `fix(FIX-061): chat link password switch`.
- **Launching UI tests**: Check `GET http://localhost:64921/Chats`; if Portal is not running, raise `docker compose -f Util/docker-compose.yml up --build -d`, wait for `/Chats`, launch UItest, stop the stack if it was raised for the test only. If Docker is not available, use a local fallback`AGENTS.md`.
- **Testing `.env.example`**: Not applicable.
- **Database checks**: Not applicable.
- **Feature Backlog Closeout**: Not applicable.

## Assumptions

- Existing INSPINIA `onoffswitch` CSS in `Portal/wwwroot/css/style.css` is sufficient; no CSS edit should be required.
- The user request covers both visible password toggles on Links tab: create form label `Password protected` and inline edit password toggle.
- Backend password protection behavior is already correct and remains unchanged.
