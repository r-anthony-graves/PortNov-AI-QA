# Runtime email event notification delivery

**Feature Branch**: `FIX-011-event-email-runtime-delivery`
**Created.**: 2026-05-17
**Status**: Closed
**Input description**: “The notification with the email confirmation code came, but the notifications themselves did not come after they were activated. Chat started and attachment added.

## Purpose and boundaries

- **Purpose of the user script**: The confirmed recipient receives email notifications for runtime events `Chat Started` and `Attachment Uploaded` after enabling these events in the `Events` tab.
- **Outside the region**: Webhook delivery FB-013, new events, new UI, mass retries, and SMTP provider change.
- **User roles affected**: Authorized chat template owner and public ChatWebApp client as the source of the event.
- **BRD compliance**: `docs/Product.Name-BRD.md`, email notifications and chat templates management in Portal.
- **backlog correspondence**: `docs/Feature-Backlog.md`, `ZFB-012: Email Notifications for Chat Template Events'.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md`, item `FIX-011`, closed status after pre/post verification, source of report - user check runtime email notifications after confirmation.
- **Git workflow**: Dedicated branch `FIX-011-event-email-runtime-delivery` is created prior to changing Bug Backlog/spec/tests/production- code; final commit is mandatory in this branch.
- **MVP/US market/out-of-scope check**: The fix is included in the MVP as a delivery blocker for the already implemented FB-012.

## Current defect

- **Observable behavior**: Confirmation email with a one-time code comes, recipient is confirmed, but with the actual `Chat Started` and `Attachment Uploaded` emails do not come.
- **Expected behaviour**: Runtime events after activation and confirmation create a delivery attempt and are sent via the same real email provider path as the confirmation code.
- **Reproducibility**: Reproduced for confirmed address and included ZZXPH0ZZ/ZZXPH1ZZ. events
- **Influence on the user/business**: Paid-plan users consider notifications active, but do not receive operational alerts for new chats and attachments.
- **Probable area of failure**: The boundary of ChatWebApp -> Portal: confirmation code is sent from Portal, and runtime events are launched from ChatWebApp; the delivery path should not depend on a separate SMTP configuration of ChatWebApp.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-011-event-email-runtime-delivery.cs`, filter `FullyQualifiedName~FIX_011_event_email_runtime_delivery`; diagnostic must show that the Portal internal notification for ZZXPH2ZZ/ZZXPH3ZZ does not create FB-012 delivery attempts prior to correction.

## UI, navigation and coordination

- **Pages affected**: Existing `Chats/Edit/{id}?tab=events` and public ChatWebApp link page as event source.
- **Shapes affected**: Existing Events settings/recipient confirmation flow, no new controls.
- **Affected tables/lists**: Existing `EventNotificationDeliveryAttempts`.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: Nope.
- **Selected and agreed decision**: Fix backend event handoff/delivery; UI do not change.
- **Component style**: Existing tabs/notifications is retained.
- **Portal UI Conventions**: Not applicable to visual changes; the existing Events tab remains the same.

## User scenarios and verification

### User Story 1 - Runtime events send email notifications (Priority: P1)

The owner includes `Chat Started` and `Attachment Uploaded`, confirms the email recipient, after which the public client starts the chat and downloads attachment; the owner receives event emails.

**Why is this a priority?**: This is the basic runtime value of FB-012; confirmation flow alone does not deliver business notification.

**Independent verification**: Backend/UI diagnostic calls Portal internal notification for `SessionStarted` and `ClientAttachmentUploaded` to seeded session/template with confirmed recipient and checks delivery attempts via FB-012 dispatcher.

**Acceptance scenarios**:

1. **Dano.** confirmed receiver and enabled `ChatStarted` setting, ** when** Portal receives internal `SessionStarted`, **then** an email delivery attempt is created for that event.
2. **Dano.** confirmed receiver and enabled `AttachmentUploaded` setting, ** when ** Portal receives internal `ClientAttachmentUploaded`, **then ** an email delivery attempt c `AttachmentId` is created.
3. **Dano.** ChatWebApp runtime creates session/attachment, ** when** it sends realtime notification to Portal, **then**ChatWebApp must not create a competing LocalTest delivery attempt that will overwhelm Portal-side real delivery.

### Border cases

- Missing/invalid internal realtime notification remains rejected.
- Missing/unavailable attachment must not create an event notification attempt.
- Event dispatch failures must be best-effort: realtime dashboard update should not fall due to email provider issue.
- Logs must not disclose recipient email; use technical ids/provider key/failure category.

## Requirements

### Functional requirements

- **FR-001**: Portal MUST launch FB-012 dispatcher at accepted internal `SessionStarted` notification.
- **FR-002**: Portal MUST launch FB-012 dispatcher at accepted internal `ClientAttachmentUploaded` notification.
- **FR-003**: ChatWebApp MUST NOT create its own email delivery attempts for ZZXPH0ZZ/ZZXPH1ZZ, so as not to depend on ChatWebApp SMTP config and not to suppress Portal delivery duplicate guard.
- **FR-004**: Existing `ChatCompleted`, `ChatFailed`, `OperatorAttentionNeeded`, `ChatAbandoned` behavior shall not regress.

### Authorization and security

- **AUTH-001**: Internal realtime endpoint remains protected by `X-Portal-Realtime-Secret`.
- **AUTH-002**: Public ChatWebApp attachment/session actions retain existing validation and session token checks.
- **AUTH-003**: Recipient confirmation/owner-scope checks FB-012 are unchanged.

### Data and models

- **Substances**: Existing `ChatSessions`, `ChatSessionAttachments`, `NotificationEventTypes`, `ChatTemplateEventNotificationSettings`, `EventNotificationRecipients`, `EventNotificationDeliveryAttempts`.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: MS SQL via EF Core existing runtime tables.
- **Business settings/tariffs/limits**: Existing `EventEmailNotifications` capability and provider settings.
- **File configuration**: There are no new variables; the fix reduces the dependence of runtime event emails on `LinkDelivery` in ChatWebApp.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: Nope.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: Not applicable to FIX-011.
- **Checking plan after schema sync**: Not applicable.

## Observations and errors

- **Logated events**: Portal-side internal notification accepted/rejected, FB-012 event received, delivery skipped/provider accepted/provider failed without email address.
- **User errors**: UI unchanged; provider failures remain diagnostic in delivery ZZXPH0Z
- **Developer/operational errors**: Tests should distinguish missing dispatch from provider failure via `EventNotificationDeliveryAttempts`.

## Criteria for success

- **SC-001**: Pre-fix diagnostic captures no Portal-side delivery attempts for internal ZZXPH0ZZ/ZZXPH1ZZ.
- **SC-002**: Post-fix diagnostic shows attempts for both events.
- **SC-003**: Backend regression proves that Portal realtime handler calls FB-012 event source and ChatWebApp does not create competing direct attempts.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj`.
- **Backend checks**: `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB012"|FIX011|FB026"`.
- **UI checks**: `Portal.UiTests/FIX-011-event-email-runtime-delivery.cs`, diagnostic trace via Portal.UiTests and DB assertions.
- **Pre-fix UI Verification for Bugfix**: Run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_011_event_email_runtime_delivery` before production fix; wait for fail/diagnostic.
- **Post-fix UI Verification for Bugfix**: Repeat the same filter after fix; wait for pass.
- **Git branch/commit for bugfix**: After checks commit `fix(FIX-011): event-email-runtime-delivery`.
- **Launching UI tests**: According to the project standard: readiness `GET http://localhost:64921/Chats`, if necessary `docker compose -f Util/docker-compose.yml up --build -d`, then test filter, then stop compose if workflow lifted it.
- **Testing `.env.example`**: Docs do not require duplicated SMTP secrets in ChatWebApp.
- **Database checks**: Schema changes are missing.

## Assumptions

- Confirmation email comes from Portal, so the Portal-side provider configuration is considered to work.
- ChatWebApp already sends internal realtime notifications for `SessionStarted` and `ClientAttachmentUploaded`.
- Duplicate guard in `EventNotificationDeliveryAttempts` can suppress later real provider delivery if ChatWebApp creates LocalTest accepted attempts first.
