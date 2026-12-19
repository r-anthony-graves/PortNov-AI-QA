# Data Model: FB-055 Automatic Abandoned Status for inactive chat sessions

## Existing Entity: ChatSession

**Source**: `Portal.Models.ChatSessions.ChatSession`, `Database/dbo/Tables/ChatSessions.sql`

Relevant fields:

- `Id`: stable session identifier used in event occurrence key.
- `OwnerUserId`: owner scope for Portal visibility and event dispatch.
- `ChatTemplateId`: template scope for notification settings.
- `ChatLinkId`: public link association for ChatWebApp entry resolution.
- `SessionTokenHash`: client token hash used to authorize returning client requests.
- `Status`: lifecycle status. FB-055 uses existing `ChatSessionStatus.AbandonedPlaceholder = 4`.
- `AiState`: AI/operator state. `FailedRecoverable` maps to Portal UI `Needs attention` and blocks abandoned transition.
- `StartedUtc`: session start time.
- `LastActivityUtc`: source of truth for inactivity timeout.
- `CompletedUtc`: completion marker. Must remain null for active abandoned eligibility.
- `UpdatedUtc`: updated when status changes to `AbandonedPlaceholder`.
- `Messages`, `Attachments`: preserved; not deleted or hidden in Portal export because of FB-055.

### State Transition

Allowed FB-055 transition:

```text
Active + AiState != FailedRecoverable + LastActivityUtc <= (UtcNow - AbandonedTimeout)
    -> AbandonedPlaceholder
```

Skipped states:

- `CompletedPlaceholder`
- `Blocked`
- `AbandonedPlaceholder`
- any status other than `Active`
- `Active` with `AiState = FailedRecoverable`

Invariants:

- `LastActivityUtc` is not rewritten by abandoned transition.
- `CompletedUtc` is not set by abandoned transition.
- No `AbandonedUtc` or equivalent timestamp is introduced.
- Transcript, attachments, collected structured data, appointment draft and debug logs remain unchanged.
- If another process changes status to final while scanner is evaluating the row, final status wins and scanner must not overwrite it.

## Runtime Setting: ChatEvents/AbandonedTimeout

**Source**: runtime settings table seeded by `Database/dbo/PostDeployment/SeedSettings.sql`

Canonical row:

```text
Category: ChatEvents
Key:      AbandonedTimeout
Type:     Number
Value:    5
Unit:     minutes
```

Rules:

- Runtime code reads only `ChatEvents/AbandonedTimeout`.
- Missing, empty, non-numeric, zero or negative values fall back to 5 minutes and log a warning without secrets/PII.
- Old `ChatEvents/AbandonedTimeoutHours` may remain in historical data but must not be read by scanner, dashboard or other runtime logic after FB-055.
- No `.env.example` variable is added.

## Existing Entity: EventNotificationDeliveryAttempt

**Source**: `Portal.Models.EventNotifications.EventNotificationDeliveryAttempt`, `Database/dbo/Tables/EventNotificationDeliveryAttempts.sql`

Relevant fields:

- `EventTypeId`
- `EventOccurrenceKey`
- `Channel`
- `RecipientId`
- `WebhookEndpointId`
- `Status`
- `AttemptNumber`
- `MaxAttempts`
- `NextRetryUtc`
- `ChatSessionId`
- `OwnerUserId`
- `ChatTemplateId`

FB-055 occurrence key:

```text
session:{ChatSession.Id}:abandoned
```

Idempotency role:

- Existing unique indexes guard duplicate delivery attempts per event occurrence and channel target.
- Dispatcher duplicate checks suppress accepted duplicate deliveries.
- Scanner may retry abandoned event dispatch when no matching delivery attempt exists for the stable occurrence key.
- Failed email and webhook delivery attempts for `ChatAbandoned` remain retryable by occurrence key until `ProviderAccepted` or terminal retry exhaustion.
- Existing webhook retry service continues to update retryable webhook attempts; email retry support must be added or reused if current email path cannot retry failed abandoned deliveries.

No new event type is added; existing `ChatAbandoned` remains active.

## Existing Model: ChatSessionEntryResult

**Source**: `Portal.Services.ChatSessions` result type used by ChatWebApp

FB-055 behavior:

- Add or use `State = "abandoned"` for returning clients whose existing session has `Status = AbandonedPlaceholder`.
- `SessionId` may be present for diagnostics/server-side validation, but the view should treat the state as unavailable.
- `TemplateTitle` is optional and must not replace the visible abandoned page title.
- `Messages` and `TranscriptItems` must be empty for the abandoned entry result shown to the client.
- `ErrorMessage` contains a safe user-facing explanation, not owner data or transcript details.

## Existing Model: ChatPageViewModel

**Source**: `ChatWebApp/Models/ChatPageViewModels.cs`

FB-055 additions:

- `State = "abandoned"` is considered unavailable.
- Add state helper if needed, for example `IsAbandoned`.
- `IsUnavailable` includes `abandoned`.
- `IsComposerDisabled` remains true for any non-chat state; abandoned should not render the composer at all because it uses the unavailable branch.

View contract:

- Browser title and main heading for abandoned state: Unable to log in.
- Status text can be `Chat unavailable` or a localized/safe equivalent, but the primary heading must match the accepted title.
- No transcript, composer, upload controls or stream-start form are rendered.

## Portal Status Descriptor

**Source**: `Portal.Services.ChatSessions.ChatSessionDashboardStatusMapper`

Existing descriptor:

```text
Status:   ChatSessionDashboardUiStatus.Abandoned
Slug:     abandoned
Label:    Abandoned
CssClass: label label-default
```

FB-055 rule:

- Sessions with persisted `Status = AbandonedPlaceholder` display as `Abandoned`.
- Sessions with `AiState = FailedRecoverable` continue to display as `Needs attention`, even if stale by timeout.

## Database Impact

Expected schema diff:

- No table, column, index or constraint change expected.

Expected data seed diff:

- Add/update `ChatEvents/AbandonedTimeout = 5`.
- Runtime no longer reads `ChatEvents/AbandonedTimeoutHours`.

Deployment/backfill:

- Existing sessions are not bulk-converted during Database deployment.
- Runtime scanner converts eligible sessions after deployment.
- Verify `ChatSessions` constraint still permits status `4`.
