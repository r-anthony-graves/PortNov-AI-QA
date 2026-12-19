# Feature specification: Automatic Abandoned Status for inactive chat sessions

**Feature Branch**: `FB-055-abandoned-session-timeout`  
**Created.**: 2026-06-25  
**Status**: Draft  
**Input description**: "Automatically translate Active chat sessions to AbandonedPlaceholder after AbandonedTimeout"minutes without activity on LastActivityUtc; show a separate page Failed to log into the chat when you re-enter;Send ChatAbandoned once during transition

## Purpose and boundaries

- **Purpose of the user script**: the owner of the Portal sees the authentic status of `Abandoned` in the sessions that the end client will receivethrew without further answers, and the end client can not quietly continue already closed by inactivity timeoutdialogue.
- **Outside the region**: manually restore abandoned session in `Active`, create new session when re-enteredclient, change of quota/billing rules, deletion of transcript/attachments, new notification channels, new Portal page or newfrontend framework/build pipeline.
- **User roles affected**: end client of ChatWebApp; authorized user of Portal as owner of chat template/session; background runtime service Portal.
- **BRD compliance**: supports `docs/Product.Name-BRD.md` sections 5.9.2 "Metrics of chats and sessions" on open / completed / abandonedsessions, 5.9.5 on structured events without PII, ZZXPH1ZZ/ZZXPH2ZZ for client chat experience, `US-017` for completion/drop-off metrics,`US-018` for session details and general event catalogue ZZXPH6ZZ/ZZXPH7ZZ `Chat Abandoned / Inactivity Timeout`.
- **backlog correspondence**: `docs/Feature-Backlog.md`, item `ZFB-055: Automatic Abandoned Status for Inactive Chat Sessions`.
- **Backlog closeout**: After successful implementation of item `FB-055` in `docs/Feature-Backlog.md` should be updated to `[x]` until final commit; if blocker is expected, item remains open and blocker is fixed.
- **Bug Backlog Compliance**: Not applicable.
- **Git workflow**: The current feature branch of `FB-055-abandoned-session-timeout`, created via Spec Kit git extension to spec/code changes.
- **MVP/US market/out-of-scope check**: the feature is included in the MVP because correct abandoned statuses are required for US SMB owners.completion/drop-off analytics and event notifications. Does not add post-MVP compliance workflow, CRM/campaign recovery or externalintegrations.

## Clarifications

### Session 2026-06-25

- Q: What is 5 minutes of inactivity? A: From any `ChatSessions.LastActivityUtc`.
- Q: What happens when a client returns after an abandoned transition? A: Show a separate page/state 'Notmanaged to enter the chat; the old session is not reactivated and the new session is not automatically created.
- Q: What to do with the `ChatAbandoned / Inactivity Timeout` event? A: Send `Active -> AbandonedPlaceholder` at the time of the first transition, exactly once per session, using a stable occurrence key type `session:{sessionId}:abandoned`.
- Q: What sessions to translate? `Status = Active` only if the timeout has expired. Final statuses are not retranslated; `Needs attention` (`AiState = FailedRecoverable`) is not translated into abandoned statuses.
- Q: What do you call a timeout setting? A: `ChatEvents/AbandonedTimeout`, value in minutes, base MVP value 5.
- Q: How soon after the expiration of the `AbandonedTimeout` session should become abandoned? A: Not later than 1 minute after the expiration of the timeout.
- Q: How to handle the old `ChatEvents/AbandonedTimeoutHours`? A: Hard replace: runtime no longer reads the old setting; if `AbandonedTimeout` is missing, default 5 minutes is used.
- Q: Do I need to keep a separate time for abandoned transition? A: No; separate timestamp is not needed, source of truth is `Status = AbandonedPlaceholder` and original `LastActivityUtc`.
- Q: What if `ChatAbandoned` send fails after status transition? `Abandoned` status remains authoritative; dispatch is retried later idempotently by stable occurrence key.
- Q: Should email/webhook delivery failures for `ChatAbandoned` fall under retry? A: Yes. Failed email and webhook deliveryattempts after `Active -> AbandonedPlaceholder` remain retryable by stable occurrence key until accepted delivery or terminal retry exhaustion.without duplicate accepted deliveries.

## UI, navigation and coordination

- **Pages affected**: the existing `Portal -> Sessions` list/detail only through the existing status label `Abandoned`; the existing ChatWebApp link page receives a separate unavailable state/page with the title "Failed to log in to the chat".
- **Shapes affected**: No new forms are added. Chat composer in the abandoned state is not available and does not appear as a continuation of the dialogue.
- **Affected tables/lists**: `Portal -> Sessions` list/detail, export filters and dashboard analytics must use existing `ChatSessionDashboardStatusMapper` for `Abandoned`.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: resolved. The owner has selected a separate page/state “failed to log in to the chat” to re-enter the end client after abandoned transition.
- **Selected and agreed decision**: Portal does not receive a new navigation surface. For owner-facing UI usedexisting `Abandoned` badge. For client-facing, ChatWebApp abandoned session displays a separate unavailable state/page withSafe text, without transcript, composer, upload controls and the ability to send a message.
- **UILib reference examples**: verified by `UILib/chat_view.html` for chat shell/client conversation pattern, `UILib/empty_page.html` and `UILib/404.html` forunavailable/empty state pattern, `UILib/badges_labels.html` for label styling, `UILib/notifications.html` for Portal notification conventions. Newdependency/framework/pipeline is not added.
- **Component style**: Use existing ChatWebApp `Link.cshtml` layout/classes and Portal `ibox`, Bootstrap labels, Font Awesome only where already used. Portal status badge remains produced by existing dashboard mapper.
- **Portal UI Conventions: No new tabs/modal/confirmation dialog is required. User-facing errors must be safe and consistent withexisting chat unavailable states; Portal notifications only if implementation already uses existing notificationpattern for operator/session actions.

## User scenarios and verification

### User Story 1 - Automatically close an abandoned session (Priority: P1)

As the owner of Portal, I want a session without customer activity to automatically become `Abandoned`, so that the session list, analytics and notifications show the real state of the dialogue.

**Why is this a priority?**: Now abandoned event can be considered timeout, but the session itself remains `Active`, which is why the owner sees outdated active chats.

**Independent verification**: Create a `Active` session with `LastActivityUtc` older than `AbandonedTimeout` minutes, run abandoned scan, check status transition, Portal label `Abandoned` and one `ChatAbandoned` notification occurrence.

**Acceptance scenarios**:

1. **Dano.** session with `Status = Active`, `AiState != FailedRecoverable` and `LastActivityUtc` older than `AbandonedTimeout` minutes, ** when** performed abandoned scan,**Then** session gets `Status = AbandonedPlaceholder`, saves the original `LastActivityUtc` as an inactivity point, and Portal shows the label`Abandoned`.
2. **Dano.** The session already has `CompletedPlaceholder`, `Blocked` or `AbandonedPlaceholder`, **When ** performed abandoned scan, **then** status does not change.
3. **Dano.** The session is displayed as `Needs attention` because of `AiState = FailedRecoverable`, ** when ** timeout has expired and is executed abandoned scan, **then** the session remains in its current state and does not receive `Abandoned`.

---

### User history 2 - Do not let the client continue abandoned chat (Priority: P1)

As an end-customer who returns to an old link after an inactivity timeout, I need to see a clear message.Failed to log in to the chat so as not to think the chat is still active and accepting responses.

**Why is this a priority?**: Abandoned transition becomes the final session; the client UI does not have to reactivate the old dialog.

**Independent verification**: Open ChatWebApp link for session after transition to `AbandonedPlaceholder` and verify dedicated unavailable state without transcript/composer/upload controls.

**Acceptance scenarios**:

1. **Dano.** The existing session is transferred to `AbandonedPlaceholder`, ** when** the client opens the link with the same session token, **then**ChatWebApp displays the page/state “failed to log in to the chat” and a secure explanation that the chat is no longer available.
2. **Dano.** an abandoned session ** when the client attempts to send a message or attachment via direct POST/stream endpoint, **then** request rejected with safe unavailable response and session remains abandoned.

---

### User Story 3 - Send an abandoned event once (Priority: P2)

As the owner who configured email/webhook events, I want to receive one session drop notification so I don’t get doubles every time I scan background.

**Why is this a priority?**: existing ZZXPH1ZZ/ZZXPH2ZZ notification channels already expose `ChatAbandoned`; status transition shall retain this contract and not create duplicate delivery attempts.

**Independent verification**: Perform abandoned scan multiple times for the same expired session and verify only one occurrence/delivery path for `session:{sessionId}:abandoned`.

**Acceptance scenarios**:

1. **Dano.** active session is first translated to abandoned, ** when** scan saves transition, **then** dispatches `ChatAbandoned / Inactivity Timeout` occurrence with key `session:{sessionId}:abandoned`.
2. **Dano.** The same session is already abandoned, ** when ** the next scan is repeated, ** then ** the event is not sent again.

### Border cases

- `ChatEvents/AbandonedTimeout` is missing, empty or invalid: safe default 5 minutes and logs a warning without secrets/PII. is used
- `ChatEvents/AbandonedTimeout` is 0 or negative: the value is considered invalid and the fallback is 5 minutes.
- Session has `Status = Active` and `BotControlState = Paused`: timeout still applies because agreed rule is based on `LastActivityUtc` for all Active sessions except `Needs attention`.
- Session has `Status = Active` and `AiState = FailedRecoverable`: do not convert, because Portal maps it to `Needs attention`.
- Several scanner instances run concurrently: only one transition and one `ChatAbandoned` occurrence are recorded.
- Session becomes completed or blocked while scanner is evaluating it: final status wins and scanner must not overwrite it with abandoned.
- Session `LastActivityUtc` is exactly at threshold boundary: transition occurs only when elapsed minutes are greater than or equal to configured timeout according to UTC comparison.
- `ChatAbandoned` dispatch or email/webhook delivery fails after status transition: session remains `AbandonedPlaceholder`; event dispatch/delivery is retried later by stable occurrence key without reactivating, rolling back the session or creating duplicate accepted deliveries.

## Requirements

### Functional requirements

- **FR-001**: The system MUST store business setting `ChatEvents/AbandonedTimeout` in minutes and use 5 as MVP default when the setting is missing or invalid.
- **FR-002**: System MUST evaluate abandoned eligibility from `ChatSessions.LastActivityUtc` using UTC time, not from last message sender or AI state transitions.
- **FR-003**: System MUST translate eligible sessions from `ChatSessionStatus.Active` to `ChatSessionStatus.AbandonedPlaceholder` after `AbandonedTimeout` minutes of inactivity.
- **FR-004**: The system MUST NOT translate sessions with `Status` other than `Active`.
- **FR-005**: The system MUST NOT translate sessions with `AiState = FailedRecoverable`, because they are represented as `Needs attention`.
- **FR-006**: Transition to abandoned MUST NOT require a dedicated abandoned timestamp, MUST keep `LastActivityUtc` as the inactivity source, and MUST NOT clear transcript, attachments, structured data, appointment draft or debug logs.
- **FR-007**: At the time of the first successful transition `Active -> AbandonedPlaceholder` system MUST send a dispatch existing `ChatAbandoned / Inactivity Timeout` event using stable occurrence key `session:{sessionId}:abandoned`.
- **FR-008**: Repeated scanner runs and event retry runs MUST be idempotent: no duplicate status writes and noduplicate accepted abandoned deliveries for the same session/occurrence key, while failed email/webhook delivery attempts remainretryable until accepted or terminal retry exhaustion.
- **FR-009**: Portal Sessions list/detail MUST show `Abandoned` through existing status mapping for sessions with `AbandonedPlaceholder`.
- **FR-010**: Dashboard analytics, metrics and dialog export filters MUST treat persistent `AbandonedPlaceholder` consistently with the existing `Abandoned` UI status and drop-off reporting.
- **FR-011**: ChatWebApp MUST reject entry/message/attachment attempts for abandoned sessions and show a dedicated unavailable state/page titled 'Unable to log in'.
- **FR-012**: ChatWebApp abandoned state/page MUST NOT display composer, upload controls or allow stream start for the abandoned session.
- **FR-013**: The feature MUST NOT introduce EF migrations, Code First schema management, new frontend framework or new notification channel.
- **FR-014**: Existing `ChatEvents/AbandonedTimeoutHours` use MUST be hard-replaced: runtime logic MUST NOT read it after FB-055, and missing `ChatEvents/AbandonedTimeout` fell back to default 5 minutes.
- **FR-015**: Background abandoned scan cadence MUST ensure eligible sessions transition to abandoned no later than 1 minute after configured `AbandonedTimeout` expires under normal runtime conditions.

### Authorization and security

- **AUTH-001**: Portal Sessions list/detail/export/dashboard visibility continues to use existing authenticated owner-scoped authorization; abandoned transition must not expose cross-owner data.
- **AUTH-002**: ChatWebApp abandoned entry/message/attachment endpoints validate the existing session token/hash and return only safe unavailable messages without owner data or hidden transcript details.
- **AUTH-003**: Background abandoned scanning runs as system runtime behavior and must not require an interactive user identity.
- **AUTH-004**: Event payload and logs must use existing sanitized event notification payload rules and must not include transcript body, attachment contents, password values, secrets or unnecessary PII.

### Data and models

- **Substances**: existing `ChatSession` with `Status`, `AiState`, `LastActivityUtc`, `UpdatedUtc`; existing `EventNotificationOccurrence`; existing runtime setting rows for `ChatEvents`.
- **Changes to ApplicationDbContext/EF Core models**: no new model properties are expected; existing enum value `ChatSessionStatus.AbandonedPlaceholder = 4` is used. No `AbandonedUtc` or equivalent dedicated timestamp is introduced.
- **Source of business data**: shared MS SQL database through EF Core runtime data access.
- **Business settings/tariffs/limits**: canonical runtime setting `ChatEvents/AbandonedTimeout` in minutes, default 5. Existing `AbandonedTimeoutHours` is deprecated and is not read by runtime after FB-055.
- **File configuration**: no new `.env.example` variables, external connections or secrets.

### Database and Database Project

- **Affected Database Project Objects**: `Database/dbo/Tables/ChatSessions.sql` already permits `Status = 4`; `Database/dbo/PostDeployment/SeedSettings.sql` and related settings seed/backfill scripts for `ChatEvents/AbandonedTimeout`; event seed for `ChatAbandoned` remains existing.
- **Expected schema diff**: no table/column/index change expected. Data seed diff expected for replacing/adding `ChatEvents/AbandonedTimeout` in minutes.
- **Transfer/backfill/cleanup of data**: add/update `ChatEvents/AbandonedTimeout = 5` through Database seed/post-deploy flow; old `ChatEvents/AbandonedTimeoutHours` may remain as inert historical data but MUST NOT be read by runtime. Existing sessions are not bulk-converted during deployment, only by runtime scanner after deployment.
- **Risks of deleting/changing existing data**: no data deletion. Risk is accidental premature session closure if timeout units are misread; requirements fix units as minutes and default as 5.
- **Remote target database for sync**: shared Portal MS SQL target selected by the normal Database project deployment/sync process for the environment; no new database target is introduced.
- **Checking plan after schema sync**: verify `ChatEvents/AbandonedTimeout` exists with value `5`, runtime code no longer reads `ChatEvents/AbandonedTimeoutHours`, `ChatSessions` check constraint still permits status `4`, and `ChatAbandoned` event type remains active.

## Observations and errors

- **Logated events**: abandoned scan started/completed counts, scan duration/cadence health, setting fallback/invalid value, session transitioned to abandoned with safe session id and owner/template ids, skipped `Needs attention` count, event dispatch accepted/rejected/retry-scheduled, concurrency/idempotency skip.
- **Runtime service debug panel**: not required. This is background Portal/session lifecycle behavior; persistent debug log for chat turns is not extended.
- **User errors**: ChatWebApp abandoned entry shows with safe explanatory message; Portal owner sees status `Abandoned` rather than technical errors.
- **Developer/operational errors**: setting parse failures, scan database failures and notification dispatch failures are logged through Serilog with safe ids/reason codes and without transcript bodies or secrets.

## Criteria for success

### Measurable results

- **SC-001**: 100% covered sessions with `Status = Active`, `AiState != FailedRecoverable` and `LastActivityUtc` older than configured timeout become `Abandoned` after the next abandoned scan.
- **SC-002**: 100% covered sessions in final statuses or `Needs attention` remain unchanged after abandoned scan.
- **SC-003**: Repeated scans and retry attempts for the same abandoned session produce no duplicate accepted `ChatAbandoned` notifications in covered idempotency scenarios.
- **SC-004**: A returning client for an abandoned session sees and cannot send a message or attachment in 100% covered entry/action scenarios.
- **SC-005**: Portal Sessions list/detail, dashboard drop-off and export status filters represent persisted abandoned sessions consistently as `Abandoned` in covered owner-scoped scenarios.
- **SC-006**: Under normal runtime conditions, eligible sessions become `Abandoned` within 1 minute after configured `AbandonedTimeout` expires.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal.sln --no-restore`.
- **Backend checks**: add/update `Portal.Tests` with filter `FB055|AbandonedSession` for setting parsing/default, Active-to-Abandoned transition, scan cadence/SLA, final-status skip, `FailedRecoverable` skip, idempotent event dispatch, email/webhook delivery retry, concurrency guard, ChatWebApp entry/message/attachment rejection, dashboard/export/status mapping.
- **UI checks**: add/update `Portal.UiTests/FB-055-abandoned-session-timeout.cs`; verify Portal Sessions list/detail shows `Abandoned`, ChatWebApp abandoned entry showsmanaged to log in to chat with no composer/upload controls, desktop/mobile no incoherent overlap. Tests must use `Portal.UiTests/UiBrowserLauncher.cs`.
- **Pre-fix UI Verification for Bugfix**: Not applicable.
- **Post-fix UI Verification for Bugfix**: Not applicable.
- **Git branch/commit for bugfix**: Not applicable.
- **Launching UI tests**: check the `GET http://localhost:64921/Chats`; if the Portal is not running, raise the `docker compose -f Util/docker-compose.yml up --build -d` stack, wait for the `/Chats`, run the `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB055`, then stop the compose stack if it was raised only for the test.
- **Testing `.env.example`**: The feature does not add external connections, secrets or environment variables.
- **Database checks**: verify Database project seed/post-deploy setting for `ChatEvents/AbandonedTimeout = 5`, verify no EF migrations, verify no table schema changes unless planning identifies a necessary idempotency support artifact and owner approves it.
- **Feature Backlog closeout**: after successful implementation and verification, update only `docs/Feature-Backlog.md` item `FB-055` to `[x]` before final commit. If implementation is blocked, leave `[ ]` and document blocker/residual risk.

## Assumptions

- Existing `ChatSessionStatus.AbandonedPlaceholder = 4` and `ChatSessionDashboardStatusMapper` are the intended domain/UI status path for abandoned sessions.
- Existing event notification infrastructure can enforce one occurrence per stable key and retry failed email/webhook deliveries; if implementation discovers it cannot, the plan/tasks must add the minimum DB-backed idempotency/retry support without changing the user-facing event contract.
- Event dispatch or email/webhook delivery failure does not roll back an abandoned status; recovery happens through idempotent event retry keyed by `session:{sessionId}:abandoned`.
- `AbandonedTimeout` is business-managed runtime data in MS SQL, not appsettings or environment configuration.
- Existing `LastActivityUtc` is updated consistently enough to be the single source for inactivity; this feature does not redefine what counts as activity.
