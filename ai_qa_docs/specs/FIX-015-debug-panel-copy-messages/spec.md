# Feature specification: Debug Panel copy all messages

**Feature Branch**: `FIX-015-debug-panel-copy-messages`  
**Created.**: 2026-05-24  
**Status**: Draft  
**Input description**: “Add a Copy all messages to clipboard button to the Debug Panel. Rename the Service debug signature to the current footer on the Debug Panel.

## Purpose and boundaries

- **Purpose of the user script**: The authorized Portal debug user opens the footer Runtime Debug Panel, sees entry point `Debug Panel`, and can copy all current runtime messages to the clipboard for diagnosis.
- **Outside the region**: new debug/admin page, server-side export endpoint, persistent debug storage, changing the scope of access `ServiceDebugPanel__LoginPattern`, changing the sources of debug messages, changing billing/Stripe diagnostics from `FIX-014`.
- **User roles affected**: an authorized Portal user whose login/email corresponds to `ServiceDebugPanel__LoginPattern`.
- **BRD compliance**: `docs/Product.Name-BRD.md`, Observability and Diagnosis of Runtime Behavior for MVP.
- **backlog correspondence**: `docs/Feature-Backlog.md` is associated with the "FB-038: Runtime debug panel of service messages".
- **Backlog closeout**: Not applicable to bugfix.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md`, item `FIX-015`, status open to pre/post UI evidence, build/tests and final commit.
- **Git workflow**: dedicated branch `FIX-015-debug-panel-copy-messages` is created prior to changing Bug Backlog/spec/tests/production- code; final commit is mandatory in this branch with `fix(FIX-015): debug-panel-copy-messages` message.
- **MVP/US market/out-of-scope check**: The fix is included in the MVP because `FB-038` is used for secure runtimeDiagnostics billing/chat flows, and copy-all reduces manual operating work without disclosing debug data beyond the limits already allowed.panel.

## Current defect

- **Observable behavior**: footer toggle displays the old `Service debug` signature; there is no action in the expanded Debug Panel that copies all runtime messages to clipboard.
- **Expected behaviour**: footer toggle displays `Debug Panel`; expanded panel contains `Copy all messages to clipboard` button with Font Awesome copyClick copies all visible debug messages, including live messages, to clipboard and gives a short notification/status withoutreboot.
- **Reproducibility**: whenever the Runtime Debug Panel is available to the current login/email.
- **Influence on the user/business**: owner/developer is forced to manually select diagnostic messages and sees an outdated panel name, which slows down the diagnosis of runtime/billing issues.
- **Probable area of failure**: `Portal/Views/Shared/Components/ServiceDebugPanel/Default.cshtml`, `Portal/wwwroot/js/script.js`, `Portal/wwwroot/css/style.css`, UI coverage `Portal.UiTests`.
- **Pre-fix UI evidence**: add `Portal.UiTests/FIX-015-debug-panel-copy-messages.cs`, filter `FullyQualifiedName~FIX_015_debug_panel_copy_messages`; expected pre-fix fail - toggle still contains `Service debug`, copy button `[data-testid='fix015-debug-copy-all']` is absent, clipboard text cannot be produced.

## UI, navigation and coordination

- **Pages affected**: shared footer Runtime Debug Panel on all authorized Portal pages, validated via `/Billing/Plans` or `/Chats`.
- **Shapes affected**: Nope.
- **Affected tables/lists**: existing list of Runtime Debug Panel messages.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: No; the project owner explicitly requested a copy-all button and a new footer label.
- *Selected and agreed decision**: add compact `btn btn-white btn-xs` action to heading Debug Panel next to login, useexisting Font Awesome `fa-copy`, do not add modal/notification flow except for the standard short client-side notification aftercopy.
- **UILib reference examples**: `UILib/clipboard.html` for copy-to-clipboard button (`btn btn-white` + `fa-copy`); `UILib/buttons.html` for compact icon/text buttons. Tabs, metrics, modal and confirmation examples are not applicable.
- **Component style**: Keep existing shared footer component, Bootstrap collapse, INSPINIA/Bootstrap button classes, Font Awesome icon, compact panel layout.
- **Portal UI Conventions: Notifications are used only for copy operation through existing `window.Portal.notify`; confirmation dialog/tabs is not applicable.

## User scenarios and verification

### User Story 1 - Footer entry point renamed (Priority: P1)

Authorized debug user sees the footer as an understandable entry point `Debug Panel`, not a legacy `Service debug`.

**Why is this a priority?**: This is a direct requirement of the project owner and part of the user experience of the panel.

**Independent verification**: UI test logs as debug-enabled user, opens `/Billing/Plans` or `/Chats`, checks for visible toggle text `Debug Panel` and the absence of `Service debug`.

**Acceptance scenarios**:

1. **Dano.** The current user has access to the Runtime Debug Panel, ** when** page footer is drawn, ** then** toggle contains `Debug Panel`.
2. **Dano.** the same footer, ** when** the user browses the label toggle, **then** the text of `Service debug` is not displayed.

---

### User Story 2 - Copy all visible runtime messages (Priority: P1)

Authorized debug user opens Debug Panel and copies all current runtime messages to clipboard with one click.

**Why is this a priority?**: This is the primary required capability and should work for diagnostic messages created before load and live after load.

**Independent verification**: The UI test creates a debug-message scenario, opens the panel, replaces the browser clipboard writer, presses the copy button, and checks for copied text.

**Acceptance scenarios**:

1. **Dano.** Debug Panel contains runtime messages, ** when** the user clicks `Copy all messages to clipboard`, ** then** clipboard receives text with all messages in the order displayed by the panel.
2. **Dano.** Message contains level, timestamp, source, request path and details, ** when** a user copies messages, ** then** copied text includes these secure fields in a readable plain-text format.
3. **Dano.** Debug Panel received live message via existing client rendering, ** when** the user presses the copy button, ** then** live message is also included in copied text.

### Border cases

- If messages are not available, the copy button is disabled or copies plain empty text without JS error.
- If `navigator.clipboard.writeText` is not available, fallback is used via temporary textarea and `document.execCommand('copy')`.
- Clipboard operation does not send messages to the server or write them to the database.
- Copy action must not break collapse behavior, SignalR live update, mobile footer layout or horizontal overflow.

## Requirements

### Functional requirements

- **FR-001**: Footer Debug Panel toggle MUST display label `Debug Panel`.
- **FR-002**: Footer Debug Panel toggle MUST NOT display label `Service debug`.
- **FR-003**: Expanded Debug Panel MUST show button `Copy all messages to clipboard` with Font Awesome copy icon.
- **FR-004**: Copy button MUST copy plain-text representation of all `.portal-service-debug-message` in the current DOM, including messages added live.
- **FR-005**: Copied text MUST include level, timestamp, source, optional request path, message text and details key/value pairs.
- **FR-006**: Empty state MUST NOT lead to JavaScript error; button must be disabled until at least one message exists, and become enabled when live message appears.
- **FR-007**: A successful copy MUST give a short standard Portal notification; a failed copy MUST give an error notification.
- **FR-008**: The implementation MUST use the existing shared footer component and `Portal/wwwroot/js/script.js`, without the new frontend dependency.

### Authorization and security

- **AUTH-001**: Debug Panel access remains gated by existing `ServiceDebugPanel__LoginPattern`; copy button does not render outside panel.
- **AUTH-002**: Copy operation is client-side only and does not add state-changing HTTP requests or CSRF scope.
- **AUTH-003**: Copied content is limited to already-rendered sanitized debug messages; no hidden secrets/raw payloads are fetched or persisted.

### Data and models

- **Substances**: existing runtime-only `ServiceDebugMessage` and `ServiceDebugPanelViewModel`.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: existing in-memory `ServiceDebugMessageStore`; copy reads DOM only.
- **Business settings/tariffs/limits**: Nope.
- **File configuration**: No new variables; existing `ServiceDebugPanel__LoginPattern` is used.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: Nope.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: Not applicable.
- **Checking plan after schema sync**: Not applicable.

## Observations and errors

- **Logated events**: No new server-side logs are required; copy is browser-local.
- **Runtime service debug panel**: using existing footer Debug Panel, login-gated, runtime-only, bounded in-memory, live updates preserved; copy reads sanitized rendered messages only.
- **User errors**: success/error copy result via standard Portal notification; no modal/confirmation.
- **Developer/operational errors**: failed clipboard API path remains visible through notification and browser console if developer tools are open; no secret-bearing logs are added.

## Criteria for success

### Measurable results

- **SC-001**: UI regression confirms footer toggle text is `Debug Panel` and `Service debug` is absent.
- **SC-002**: UI regression confirms copy button exists, uses `fa-copy`, and copies all rendered messages to clipboard stub.
- **SC-003**: UI regression confirms mobile viewport has no horizontal overflow after heading/button addition.
- **SC-004**: `dotnet build Portal/Portal.csproj` passes and no Database/ApplicationDbContext changes are present.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj`.
- **Backend checks**: Change is Razor/JS-only and does not alter service behavior; targeted UI regression is required.
- **UI checks**: add `Portal.UiTests/FIX-015-debug-panel-copy-messages.cs`; use `UILib/clipboard.html` and `UILib/buttons.html` references; check desktop/mobile, no overflow, toggle label, copy button and clipboard text.
- **Pre-fix UI Verification for Bugfix**: Before production-code changes, run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_015_debug_panel_copy_messages`; expected fail on the old label/missing button.
- **Post-fix UI Verification for Bugfix**: repeat the same filter after correction; expected pass and diagnostics recorded in `quickstart.md`.
- **Git branch/commit for bugfix**: verify branch `FIX-015-debug-panel-copy-messages`; final commit `fix(FIX-015): debug-panel-copy-messages`.
- **Launching UI tests**: check `GET http://localhost:64921/Chats`; if the Portal is not running, pick up `docker compose -f Util/docker-compose.yml up --build -d`, wait for `/Chats`, run UI filter, then stop compose if started only for test.
- **Testing `.env.example`**: Not applicable; no new variables.
- **Database checks**: confirm no changes to `Database/` and `Portal/Data/ApplicationDbContext.cs`.
- **Feature Backlog Closeout**: Not applicable to bugfix.

## Assumptions

- Local UI-test environment has `ServiceDebugPanel__LoginPattern` matching `PORTAL_UI_EMAIL`, as existing FB-038 tests require.
- Debug messages for copy regression can be generated by existing Subscription diagnostics from `FIX-014` or a nearest stable UI diagnostic path.
- Clipboard text format can be plain text optimized for human debugging, not JSON/export contract.
