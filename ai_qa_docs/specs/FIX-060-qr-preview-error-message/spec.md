# Fix specification: FIX-060 QR preview error message

**Feature Branch**: `FIX-060-qr-preview-error-message`
**Created.**: 2026-07-07  
**Status**: Implemented  
**Input description**: "code appears but still appears and error message - QR preview could not be loaded."

## Purpose and boundaries

- **Purpose of the user script**: The chat template owner opens the QR code action for the chat link and sees a clean QR preview without a false error message.
- **Outside the region**: Change QR payload, URL generation, download contract, link quotas/statistics, ChatWebApp, new navigation, new UI framework, Database schema.
- **User roles affected**: Authorized owner of chat template.
- **BRD compliance**: `docs/Product.Name-BRD.md`, self-service management of chat links for MVP business users.
- **backlog correspondence**: Bugfix is associated with `docs/Feature-Backlog.md` item `ZFB-062: QR code for chat link`; no separate `FB-XXX` is created.
- **Backlog closeout**: Not applicable to bugfix.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md`, item `FIX-060`, owner report 2026-07-07.
- **Git workflow**: Dedicated branch `FIX-060-qr-preview-error-message` created before changing Bug Backlog/spec/tests/production- code; final commit is mandatory.
- **MVP/US market/out-of-scope check**: Fix eliminates false error-state in an already implemented MVP QR code action without extending the product.

## Current defect

- **Observable behavior**: In the modal QR code on the `Chat Templates -> Edit -> Links` page, the QR code is displayed, but the text `QR preview could not be loaded.` is visible at the same time.
- **Expected behaviour**: When a QR PNG loads successfully, error text and error notification are not displayed; when a real download fails, the error-state image becomes visible and the QR image is hidden.
- **Reproducibility**: For active chat link after opening action `QR code` in Links tab.
- **Influence on the user/business**: The user receives a conflicting UI signal and may consider the working QR code unreliable.
- **Probable area of failure**: Razor/JavaScript state for hiding `.chat-link-qr-image-error`; Bootstrap 4 does not provide a common `.hide` utility class.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-060-qr-preview-error-message.cs`, filter `FullyQualifiedName~FIX_060_qr_preview_error_message`, expected fail/diagnostic on visible `.chat-link-qr-image-error` when downloaded QR image.

## UI, navigation and coordination

- **Pages affected**: `Chat Templates -> Edit -> Links`.
- **Shapes affected**: Nope.
- **Affected tables/lists**: Existing Links table action `QR code`; action layout does not change.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: It corrects the false appearance of the existing error-state.
- **Selected and agreed decision**: Bootstrap 4-compatible hidden state for QR image/error elements and explicitly clear error state on successful image load.
- **UILib reference examples**: `UILib/notifications.html` for notification/error pattern; existing FB-062 modal/action pattern is retained.
- **Component style**: Razor partial, Bootstrap modal/buttons, Font Awesome icons and Portal notification stack.
- **Portal UI Conventions**: Notifications remain via `window.Portal.notify`; native ZZXPH1ZZ/ZZXPH2ZZ are not used; tabs/navigation are not changed.

## User scenarios and verification

### Successful QR preview has no false error (Priority: P1)

The owner opens the QR code action to the active link and sees the QR preview without the error text.

**Why is this a priority?**: This is a direct owner-reported defect in the new FB-062 user flow.

**Independent verification**: Open Links tab, press QR code for active link, wait for successful image load and check that error message is hidden.

**Acceptance scenarios**:

1. **Dano.** active chat link from the owner, ** when** the user opens action `QR code`, ** then** QR image is downloaded and `.chat-link-qr-image-error` is not visible.
2. **Dano.** QR image is loaded, ** when ** the user stays in modal, ** then ** notification `QR preview could not be loaded.` does not appear.

### User Story 2 - Real image failure still shows error (Priority: P2)

If the QR image endpoint is not available, the user receives an error state.

**Why is this a priority?**: Fix should not mask the actual preview download errors.

**Independent verification**: In test/JS diagnostic, replace image src with invalid URL and check for error text visibility.

**Acceptance scenarios**:

1. **Dano.** open QR modal, ** when** image gets invalid src, ** then** QR image is hidden and error text becomes visible.

### Border cases

- Reopening the modal after the previous error does not carry the stale error state.
- Password-protected link does not have to disclose a password; payload remains a public URL.
- Disabled QR actions for inactive/limit-reached links do not change.

## Requirements

### Functional requirements

- **FR-001**: QR modal MUST hide preview error text by default.
- **FR-002**: QR modal MUST hide preview error text after a successful `load` image event.
- **FR-003**: QR modal MUST show preview error text only after `error` image events and notify via Portal notification stack.
- **FR-004**: QR modal MUST retain existing Copy link and Download PNG behavior.

### Authorization and security

- **AUTH-001**: Authorization of QR routes and owner-scope checks do not change.
- **AUTH-002** State-changing actions are not added.
- **AUTH-003: Identity APIs don't change.

### Data and models

- **Substances**: There are no new entities.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: Existing chat links through FB-062 service; unchanged.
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

- **Logated events**: No new server logs; defect is client-side UI state.
- **Runtime service debug panel**: Not used.
- **User errors**: Real image load failure continues to show inline error text and Portal error notification.
- **Developer/operational errors**: UI regression captures image load state, error visibility and notification absence.

## Criteria for success

- **SC-001**: With successful QR image load inline text `QR preview could not be loaded.` is not visible.
- **SC-002**: With a successful QR image load, a Portal notification with the same text does not appear.
- **SC-003**: When forced invalid image src error text becomes visible, confirming that the real error state is saved.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore`.
- **Backend checks**: `dotnet test Portal.Tests/Portal.Tests.csproj --filter FullyQualifiedName~FB062` for adjacent QR backend contract.
- **UI checks**: `Portal.UiTests/FIX-060-qr-preview-error-message.cs`; adjacent `Portal.UiTests/FB-062-chat-link-qr-code.cs`.
- **Pre-fix UI Verification for Bugfix**: Run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_060_qr_preview_error_message` before production fix; fail/diagnostic is expected to run on visible inline error despite loaded image.
- **Post-fix UI Verification for Bugfix**: The same test must pass after fixing.
- **Git branch/commit for bugfix**: Work is on `FIX-060-qr-preview-error-message`; final commit message `fix(FIX-060): qr preview error message`.
- **Launching UI tests**: Check `GET http://localhost:64921/Chats`; if Portal is not running, raise `docker compose -f Util/docker-compose.yml up --build -d`, wait for `/Chats`, launch UItest, stop the stack if it was raised for the test only. If Docker is not available, use a local fallback`AGENTS.md`.
- **Testing `.env.example`**: Not applicable.
- **Database checks**: Not applicable.
- **Feature Backlog Closeout**: Not applicable.

## Assumptions

- The symptom is caused by client-side hidden class/state, not backend PNG generation failure, because the QR code appears visually.
- Existing FB-062 QR endpoints already return valid no-store PNG and remain unchanged unless tests reveal otherwise.
- Fix should stay scoped to QR modal state and not alter legacy `.hide` usage outside this modal.
