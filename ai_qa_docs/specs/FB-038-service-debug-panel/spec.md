# Feature specification: Runtime debug panel of service messages

**Feature Branch**: `FB-038-service-debug-panel`
**Created.**: 2026-05-22  
**Status**: Draft  
**Input description**: "Implement a debug panel for service messages. The panel is available to the user whose loginApplies to the template from `.env`; the link opens the bar in the current footer; the mechanism runtime only, without a database;New server-side messages are updated live via SignalR/debug stream.

## Purpose and boundaries

- **Purpose of the user script**: give the owner/developer a secure runtime-only channel for viewing service scriptsdiagnostic messages inside the Portal without disclosing the panel to ordinary users and without manual refreshserver events.
- **Outside the region**: Database message storage, audit trail, ELK replacement, admin page, UI access template management, secret/token/excess PII display.
- **User roles affected**: an authorized Portal user whose login/email corresponds to a runtime access pattern; ordinary users do not see the link and bar.
- **BRD compliance**: supports `docs/Product.Name-BRD.md` sections 5.9 "Client metrics and ELK integration" and 7 "Non-functional"Observability and diagnosability of errors; does not replace mandatory structured logs.
- **backlog correspondence**: `docs/Feature-Backlog.md`, `ZFB-038: Runtime debug panel of service messages'.
- **Backlog closeout**: After successful implementation of item `FB-038` in `docs/Feature-Backlog.md` should be updated to `[x]` until final commit; if blocker is expected, item remains open and blocker is fixed.
- **Bug Backlog Compliance**: Not applicable.
- **Git workflow**: current `FB-038-service-debug-panel` branch.
- **MVP/US market/out-of-scope check**: The feature is an internal observability helper for MVP and does not change custom B2C scripts, payments, rates or out-of-scope BRD directions.

## UI, navigation and coordination * (required for UI changes) *

- **Pages affected**: a common footer of the authorized portion of the Portal via `_Footer.cshtml`.
- **Shapes affected**: Nope.
- **Affected tables/lists**: Nope.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: No; the link is placed in an existing footer.
- **UI alternatives that require harmonization**: No; the owner in the original query chose footer link with footer disclosure instead of a separate page/modulator.
- **Selected and agreed decision**: footer shows a compact `Service debug` link only when access is enabled; when pressed, the footer reveals the runtime-only panel with the current user's service messages.
- **UILib reference examples**: tested `UILib/layouts.html` for footer/layout density, `UILib/widgets.html` for compact diagnostic`UILib/buttons.html` for link/button states; there is no separate dedicated debug panel example in UILib.
- **Component style**: `_Layout.cshtml`, `_Footer.cshtml`, Bootstrap collapse, Font Awesome icon, local shared component without a new UI framework.
- **Portal UI Conventions**: ZZXPH0ZZ/ZZXPH1ZZ is used and existing notification/confirmation rules are not affected; tabs, confirmation dialog and notification stack are not applicable.

## User scripts and check *(required)*

### User Story 1 - Open runtime debug panel (Priority: P1)

An authorized owner/developer with a login matching the access template from `.env` opens any Portal page and sees a footer link to disclose service runtime messages.

**Why is this a priority?**: Without secure panel login, the mechanism does not provide diagnostic value and can reveal internal messages to ordinary users.

**Independent verification**: run the Portal from `ServiceDebugPanel__LoginPattern=artem.oganesyan*@gmail.com`, log in to the `artem.oganesyan+pw@gmail.com` user, make sure the footer contains the link and opens the panel; there is no link for another user.

**Acceptance scenarios**:

1. **Dano.** an authorized user with login `artem.oganesyan+pw@gmail.com` and the `artem.oganesyan*@gmail.com` template, ** when** the user opens the Portal page, **then** footer contains the `Service debug` link.
2. **Dano.** an authorized user whose login does not match the template ** when** the user opens the Portal page, **then** the link and the debug message bar are not rendered.

---

### User History 2 - Add service messages from different functions (Priority: P1)

Different controller/service/page flows can add runtime service debug message with source, severity and text, and the panel showsThese messages are sent to the current authorized user without recording in the database and receive new live messages during server events.

**Why is this a priority?**: The mechanism should be reusable for future extended logs/debags, not a one-time footer block.

**Independent verification**: via common service/sink add messages with different source/severity for the current user and make sure the panel component displays them in order from new to old.

**Acceptance scenarios**:

1. **Dano.** When ** any Portal service adds a message via a shared runtime component, **then** the message appears in the panel without saving in MS SQL.
2. **Dano.** several messages with different source/severity, ** when** the user opens the panel, ** then** each message shows time, source, severity and text.
3. **Dano.** The user has already opened the Portal page from the debug panel, ** when a new service event occurs on the server.and the service adds a message, **then** the open page receives a new message via SignalR debug stream without reload.

---

### User Story 3 - Keep secure and runtime-only borders (Priority: P2)

Regular users do not access the panel, and runtime messages live only in the memory of a process with a limited buffer size.

**Why is this a priority?**: Debug tooling should not become a permanent audit store or sensitive data leakage channel.

**Independent verification**: Check for matcher access patterns, no Database project changes, and bounded in-memory behavior.

**Acceptance scenarios**:

1. **Dano.** Empty or missing `ServiceDebugPanel__LoginPattern`, ** when** an authorized user opens the Portal, **then** the panel is off for everyone.
2. **Dano.** The in-memory buffer has reached the message limit for the user, ** when** a new message is added, **then** the old messages are pushed out without an entry in the database.

### Border cases

- An empty, whitespace-only or incorrect access template turns off the panel without a startup error.
- The `*` template is case-insensitive and does not require regex syntax from the owner.
- Unauthorized user, user without login/email and user outside the template does not see debug UI.
- Messages should not contain secrets, passwords, tokens, raw provider payload or excess PII.
- After restarting the runtime process, messages disappear.

## Requirements * (required)*

### Functional requirements

- **FR-001**: The system MUST read optional bootstrap setting `ServiceDebugPanel__LoginPattern` from runtime environment / `.env`.
- **FR-002**: The system MUST consider the debug panel turned on only for an authorized user whose login/email case-insensitive matches the template from `ServiceDebugPanel__LoginPattern`.
- **FR-003**: The access template MUST support wildcard `*`, including the example `artem.oganesyan*@gmail.com`, which allows all login/email starting with `artem.oganesyan` and ending with `@gmail.com`.
- **FR-004**: Footer MUST show a debug panel opening link only to users for whom access is enabled.
- **FR-005**: Clicking on the footer link MUST open the inline panel with service runtime messages without going to a separate page.
- **FR-006**: The system MUST provide a reusable runtime component/service through which different functions, controllers and pages can add service debug messages.
- **FR-007**: Each message must contain timestamp, severity, source, and text; additional details are allowed only in the sanitized string form.
- **FR-008**: Messages MUST be stored in process memory only, with a bounded user limit, and disappear when the application restarts.
- **FR-009**: When you add a new message on the server side, the system MUST publish live update to the current open debug panel connections of this login/email via SignalR.
- **FR-010**: SignalR debug stream MUST be protected by the same authenticated login pattern gate and must not send messages to users outside the template.
- **FR-011: The mechanism MUST NOT create or modify tables, EF Core business data models, Database project objects, or EF migrations.
- **FR-012**: `.env.example` files for Portal local/compose runs MUST document a new optional non-secret parameter without real values.

### Authorization and security

- **AUTH-001**: Access to panel UI is determined only by authenticated Identity user + runtime login pattern; no separate role or DB-backed permission is added.
- **AUTH-002**: State-changing POST actions are absent; CSRF is not applicable.
- **AUTH-003: User/role operations via Identity APIs are not added.

### Data and models

- **Substances**: runtime service debug message: timestamp, severity, source, text, optional details, request path.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: Not applicable; debug messages are not business data.
- **Business settings/tariffs/limits**: Nope.
- **File configuration**: optional non-secret bootstrap setting `ServiceDebugPanel__LoginPattern` in `.env` / environment variables; empty value disables panel.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: Nope.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: Not applicable.
- **Checking plan after schema sync**: Not applicable; schema sync is not required.

## Observations and errors

- **Logated events**: The inclusion/display of the panel is not specifically logged so as not to create noise; errors in adding debug messages should be safe and not break the user flow.
- **Runtime service debug panel**: used as the main feature of FB-038; shows sanitized runtime messages withsource/severity/timestamp for login/email coinciding with `ServiceDebugPanel__LoginPattern` stores data only in bounded in-memory storage, publishes liveupdates via a separate SignalR debug hub/topic and does not write messages to the database.
- **User errors**: Normal users do not see debug UI; in the absence of messages, a compact empty state is shown.
- **Developer/operational errors**: Incorrect or empty patterns turn off panel; messages must be sanitized and do not replace Serilog/ELK.

## Success criteria * (required)*

### Measurable results

- **SC-001**: The authorized user can open the debug panel from footer in no more than 1 click on any page of the authorized part of the Portal.
- **SC-002**: The user outside the login pattern in 100% verified scripts does not see the debug panel link and does not receive the markup panel.
- **SC-003**: Runtime messages appear in the dashboard without creating Database schema diff and disappear after the restart process.
- **SC-004**: The new reusable mechanism allows you to add a message from the server-side code with one line of call common service/sink.
- **SC-005**: In the open debug panel, new server-side messages become visible without reload within 2 seconds after the server publishes in the local environment.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal.sln`.
- **Backend checks**: add `Portal.Tests` coverage for wildcard matcher, off/on access, bounded in-memory message store and call realtime notifier when adding message.
- **UI checks**: add `Portal.UiTests/FB-038-service-debug-panel.cs`; use `UiBrowserLauncher`; check debug footer link/panel when enabled setting,No mobile overflow and no direct browser-launch calls. For live update you need to check Portal.run with `ServiceDebugPanel__LoginPattern`; if the server event trigger is not available from the UI test, cover the publish path backend test and explicitlySpecify the residual UI risk.
- **Pre-fix UI Verification for Bugfix**: Not applicable.
- **Post-fix UI Verification for Bugfix**: Not applicable.
- **Git branch/commit for bugfix**: Not applicable.
- **Launching UI tests**: Check `GET http://localhost:64921/Chats`; if the Portal is not running, raise the `docker compose -f Util/docker-compose.yml up --build -d` stack, wait for `/Chats`, run the `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB038`, then stop the compose stack if it was raised only for the test.
- **Testing `.env.example`**: check `Portal/.env.example` and `Util/.env.portal.example` for presence `ServiceDebugPanel__LoginPattern=` with safe placeholder/empty value.
- **Database checks**: Check for no changes to `Database` and `ApplicationDbContext`.
- **Feature Backlog closeout**: After successful checks, update `docs/Feature-Backlog.md` item `FB-038` to `[x]` and enable itchange to final commit; if item remains `[ ]`, specify blocker and do not call feature completed.

## Assumptions

- In Portal login/email, access is taken from authenticated Identity principal: first `Identity.Name`, then email claim.
- Empty `ServiceDebugPanel__LoginPattern` stands for “off for everyone.”
- Runtime-only messages are diagnostic helper, not audit/event store and do not replace Serilog structured logging.
