# Specification of the feature: Chat and SMS message quotas

**Feature Branch**: `FB-040-chat-message-quotas`  
**Created.**: 2026-05-27  
**Status**: Draft  
**Input description**: "1. The 'Messages per month' limit should work for client messages and responses within the public domain"chat. Calculation is required for any message including attachments. The current `LinkMessageDeliveryService` may be retained, butYou need to rename / reflect in the documentation that this is the limit of sending a chat link. 2. Free tariff is requiredTurn off Attachments. 3. It is necessary to limit SMS sending not only as a function, but also by the number of messages. ForBasic tariff - 50 messages, for Gold - 200.

## Purpose and boundaries

- **Purpose of the user script**: make tariff limits understandable and consistent with product logic:month' is considered by actual communication within an open chat, sending chat links is taken into account by a separateFree investments are not available, and SMS on paid tariffs have a monthly quantitative quota.
- **Outside the region**: public pricing page, checkout/billing lifecycle change, new tariff administration screensBasic/Gold price change, transfer of message or attachment history, change of transcript storage rules, full-fledgedusage analytics and notifications about approaching limits from FB-032.
- **User roles affected**: Authorized Portal user as chat owner and quota consumer; end customeropen chat as a source of messages / attachments; ChatWebApp/Portal runtime system as a quota contract consumer; operatorsystem as the owner of the tariff matrix.
- **BRD compliance**: clarifies [docs/Product.Name-BRD.md] (../../docs/Product.Name-BRD.md), Sections 5.7 "Notifications and Linking", 5.8.3 "Additional Requirements", 8 "Prices Plans (MVP)" and 9 "Trainable System Restrictions".
- **backlog correspondence**: implements [FB-040: Chat and SMS Message Quotas] (../../docs/Feature-Backlog.md); complements the foundation of FB-004"Tariffs and quotas", FB-007 "Basic client ChatWebApp", FB-009 "Investments in chat" and FB-014 "Sending links""customers".
- **Backlog closeout**: After successful implementation of item `FB-040` in `docs/Feature-Backlog.md` should be updated to `[x]` until final commit; if blocker is expected, item remains open and blocker is fixed.
- **Bug Backlog Compliance**: Not applicable.
- **Git workflow**: current branch `FB-040-chat-message-quotas`.
- **MVP/US market/out-of-scope check**: The feature is included in the MVP, because without correct accounting of messages, attachments and SMS, Free/Basic/Gold tariffs do not reflect the real consumption of expensive runtime resources in the US market.

## Clarifications

### Session 2026-05-27

- Q: How to process the last client message if the limit does not cover the AI reply/completion? A: Save the client.message and allow one mandatory AI response over the limit, then show a notification in the chat about the limit's exhaustionuse the service and block subsequent sending of messages.
- Q: How to calculate the monthly SMS quota for long messages and provider statuses? A: One received SMS-sending consumes 1 unit of `MonthlySmsMessages` regardless of the carrier segment count.
- Q: What to do when opening a new chat if `MonthlyMessages` has already been exhausted before session start/opening message? A: Don't start again.active chat session and do not save opening/initial assistant message; show the client that the limit of useWe're out of service.
- Q: How to interpret the current monthly `MonthlyMessages` usage, which was created by sending chat links to FB-040? A: Nothing.transfer; after the release of FB-040 `MonthlyMessages` for open-chat messages and `MonthlyChatLinkSends` for sending chat links begin to be consideredOld events remain only audit history.
- Q: Do I need to write off the mandatory AI response allowed beyond the limit after the last client message? A: Yes,Write off to `MonthlyMessages`; in parallel chat sessions, each last client message already received must receive the message.correct AI reply/notification, but new client/operator/attachment events after the limit is exhausted are blocked concurrency-safe.

## Current context and baseline values

- Now seed data is given by `MonthlyMessages`: Free = 10, Basic = 50, Gold = 100. After FB-040, this limit should apply to open chat messages.
- Now `LinkMessageDeliveryService` spends `MonthlyMessages` when sending a chat link. After FB-040, this expense should be transferred to a separate`MonthlyChatLinkSends` meaning/key with initial values Free = 10, Basic = 50, Gold = 100, unless the owner of the product specifies othersValues through tariff data.
- Now seed data includes `Attachments = 1` for Free; after FB-040 Free must have `Attachments = 0`.
- Now `SmsSending` is capability: Free = no, Basic = yes, Gold = yes. After FB-040, you additionally need a monthly quantity limit `MonthlySmsMessages`: Free = 0/disabled, Basic = 50, Gold = 200.
- Current consumable chat event creation points are distributed among `ChatWebApp.Services.ChatSessions.ChatSessionService`, `Portal.Services.ChatAi.ChatOrchestrationService`, `Portal.Services.ChatSessions.ChatSessionOperatorService` and `Portal.Services.Attachments.ChatSessionAttachmentService`;The FB-040 specification should cover all of these paths, not just one endpoint.
- `ChatWebApp` already registers `IQuotaService`, so runtime can use a common FB-004 quota contract without introducing a separate usage counter in ChatWebApp.

## UI, navigation and coordination * (required for UI changes) *

- **Pages affected**: No new pages. ChatWebApp must show the inline notification/error state in an existing chat when, after the last authorized exchange, the service usage limit is exhausted.
- **Shapes affected**: No new forms are added.
- **Affected tables/lists**: No new user tables/lists are added; tariff cards/lists must display correct limit names if affected by the implementation.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: Not within this specification because no new user flow or navigation entry is added.
- **Selected and agreed decision**: save existing Portal and ChatWebApp navigation; block quotas showthrough the existing error/notification locations of the respective scenarios. In ChatWebApp after the last authorized AI responseabove the limit, show a notification about the exhaustion of the service limit and block the sending field of messages.
- **UILib reference examples**: Not applicable: there are no new UI/layout/navigation solutions.
- **Component style**: The existing `_Layout`, `_Navigation`, `_TopNavbar`, `ibox`, Bootstrap and Font Awesome are retained; the new UI framework/icon pack/build pipeline is not added.
- **Portal UI Conventions**: comply with existing notifications/error state patterns from [docs/Portal-UI-Conventions.md](Z../../docs/Portal-UI-Conventions.md) when displaying quota block.

## User scripts and check *(required)*

### User Story 1 - Open Chat Messages Write Off Monthly Quotas (Priority: P1)

As an account owner, I want the monthly message limit to be spent on real customer messages and responses.inside an open chat so that the tariff reflects the actual load of the chat runtime, not just sending links.

**Why is this a priority?**: This corrects the main meaning of the Messages per Month limit and prevents you from bypassing the quota through an active ChatWebApp.

**Independent verification**: assign the user a tariff with a small message limit, open a chat, send client messages and receive answers; check the growth of usage and block the next message after reaching the limit.

**Acceptance scenarios**:

1. **Dano.** The user has an active tariff and the remaining quota of `MonthlyMessages`, ** when** the client opens a new chat orsends a message in an open chat, **then** session/message is created only if the corresponding consumable chat eventAllowed by quota, usage increases by 1 per saved event and the chat continues.
2. **Dano.** The user has an active tariff and the remaining quota of `MonthlyMessages`, ** when** the system saves the AI response, opening/initialassistant question, completion message or operator message within the same open chat, **then**useIncrease by 1 for each transcript message saved.
3. **Dano.** The user has a quota for the client message, but does not have a quota for the full AI response, ** when** the clientsends a message, **then** the client message is saved, one mandatory AI reply can be saved beyondthe limit, after which the chat shows a notification about the exhaustion of the service limit and blocks the subsequentsending messages.
4. **Dano.** The `MonthlyMessages` limit has already been exhausted after the last authorized exchange, ** when** the client, AI or operator attempts tocreate the following message in an open chat, **then** the action is blocked until a new consumable message is savedAnd it comes back with no technical details.

---

### User History 2 - Attachments are accounted for as message expense and are not available on Free (Priority: P1)

As an account owner, I want chat attachments to be subject to a tariff: Free cannot accept new attachments, and on paid rates, each investment is counted in monthly usage.

**Why is this a priority?**: investments consume storage/runtime-Resources and now seed data includes `Attachments` for Free, which contradicts the BRD tariff table.

**Independent verification**: assign Free to the user and make sure that upload attachment is blocked; assign Basic/Gold, download the attachment and check the `MonthlyMessages` flow rate.

**Acceptance scenarios**:

1. **Dano.** user on Free, ** when** the client tries to download the attachment in an open chat, **then** upload is blocked by capacity `Attachments`.
2. **Dano.** a user on Basic or Gold and has a `MonthlyMessages` residue, ** when** the client downloads the attachment, **then** the attachment is saved and the use of `MonthlyMessages` is increased by 1.
3. **Dano.** A user on Basic or Gold has exhausted `MonthlyMessages`, ** when** the client downloads the attachment, **then** upload is blocked until attachment metadata/binary. is saved.

---

### User Story 3 - Sending chat links separate from chat messages (Priority: P2)

As an account owner, I want to see and diagnose sending chat links as a separate limit so that ‘Messages per month’ doesn’t mix with ‘Send a link to a customer’.

**Why is this a priority?**: The current `LinkMessageDeliveryService` uses `MonthlyMessages`, which is why the term "messages" is ambiguous and interferes with correct usage visibility.

**Independent verification**: Send a chat link via email/SMS and make sure the expense is reflected as sending a chat link, not as a message inside an open chat.

**Acceptance scenarios**:

1. **Dano.** The user sends a chat link from Portal, ** when** the sending is accepted by the delivery provider, **then** the expense is fixed by `MonthlyChatLinkSends` or the explicitly documented equivalent of sending the chat link.
2. **Dano.** The user sends a chat link, ** when** the documentation, tariff table or diagnostic naming is checked, **then** this expense is not called 'Messages per month' for an open chat.

---

### User Story 4 - SMS has capability and monthly quota (Priority: P2)

As a paid account owner, I want SMS to be available only within my rate, so that SMS costs are manageable.

**Why is this a priority?**: Capacity `SmsSending` says only “can/cannot”, but does not limit the number of paid SMS.

**Independent verification**: Assign Basic to the user, send 50 SMS, make sure 51 is blocked; assign Gold, send 200 SMS, make sure 201 is blocked.

**Acceptance scenarios**:

1. **Dano.** user on Free, ** when** he tries to send an SMS, ** then** the action is blocked by the capability of `SmsSending`.
2. **Dano.** user on Basic, ** when** he sends SMS, ** then** SMS is allowed up to 50 messages per calendar month of UTC and is blocked starting from the 51st.
3. **Dano.** a user on Gold, ** when** he sends SMS, ** then** SMS is allowed up to 200 messages per calendar month of UTC and is blocked starting from the 201st.

### Border cases

- If a single user action creates both a text message and an attachment record, each consumable event created is counted separately so that attachments do not bypass the limit.
- If a new client opens a chat and `MonthlyMessages` has already been exhausted before the session/opening message is created, no active session is created.opening/initial assistant message is not saved, the client sees a message about the exhaustion of the service limit.
- If opening a chat creates a template opening message or initial AI question, this is considered a saved open chat message and consumes `MonthlyMessages`.
- If the termination of the chat creates a completion message, this is considered a saved open chat message and consumes `MonthlyMessages`.
- If the client message is accepted by the last available quota unit, one mandatory AI response can be stored over and above.The chat must then go to the blocked state for new messages and show the user a quota notification.
- If AI/provider did not return a response or the response was not saved in transcript, the cost of an unsaved response is not debited.
- If the attachment upload has been validated but the file or metadata has been saved in error, `MonthlyMessages` will not be debited.
- If the SMS provider has rejected the sending before receiving the message, the SMS usage is not debited.
- If the SMS provider has accepted the shipment, the `MonthlySmsMessages` consumption increases by 1 regardless of the length of the text, the number of carrier segments or the subsequent delivery status.
- If an SMS link is sent through an existing flow of chat links, it must take into account the SMS quota and a separate limit/usage of sending a chat link without double debiting from `MonthlyMessages`.
- If before the release of FB-040 in the current UTC month already has usage events `MonthlyMessages` with `sourceType = LinkSend`, this expense remains only audit history and is not included in the new open-chat `MonthlyMessages`, nor in the new `MonthlyChatLinkSends`.
- If several parallel chat sessions are simultaneously at the limit, each has already accepted the last session.client message receives no more than one mandatory AI response and quota notification; all subsequent client/operator/attachment eventsThey are blocked without creating new usage events.
- If the tariff does not have a mandatory limit/capability, runtime returns configuration error and logs the diagnosed event without a stack trace for the user.
- Monthly periods are counted according to the UTC calendar month, as in FB-004.

## Requirements * (required)*

### Functional requirements

- **FR-001**: `MonthlyMessages` MUST mean the monthly limit of stored elements of communication within an open chat: client messages, assistant/system-generated messages, AI responses, operator messages and attachments.
- **FR-002**: Runtime open chat MUST check `MonthlyMessages` before saving each consumable chat message/attachment and debit usage only after successfully saving the consumable result.
- **FR-003**: Runtime MUST block the creation of a new consumable chat message/attachment when `MonthlyMessages` is exhausted, returning a secure user message.
- **FR-003a**: If the client message is the last message allowed before `MonthlyMessages` is exhausted, runtime MUSTAllow one mandatory AI reply over the limit, then mark the chat as blocked for further sendingMessages and return the UI signal to notify about the exhaustion of the service limit.
- **FR-003a.1**: Mandatory AI reply over the limit MUST be debited to `MonthlyMessages` as actually savedtranscript message; usage counter may exceed the effective limit only because of such mandatory AI responses for the user.received client messages.
- **FR-003a.2**: In parallel chat sessions runtime must concurrency-safe service already accepted boundary clientmessages by one AI reply/notification for each received message and block all subsequent client/operator/attachment events afterlimit exhaustion.
- **FR-003b**: If `MonthlyMessages` is exhausted before the start of a new client chat, runtime MUST NOT create a new active chat.session or save opening/initial Assistant Message; the client must receive a secure message of limit exhaustionusing the service.
- **FR-004**: The current flow `LinkMessageDeliveryService` MUST be renamed, reconfigured or documented as a `MonthlyChatLinkSends` chat link sending limit, not as a ‘Messages per month’ open chat.
- **FR-004a**: For the current UTC month at the time of release of FB-040, the existing `MonthlyMessages` consumption with `sourceType = LinkSend` MUST NOTtransfer to new meters; post-FB-040 `MonthlyMessages` and `MonthlyChatLinkSends` begin to count from scratch, and the old `QuotaUsageEvents` remainaudit history.
- **FR-005**: Sending a chat link via SMS MUST check two entitlement boundaries: availability of `SmsSending` and monthly SMS quantity limit `MonthlySmsMessages`.
- **FR-006**: For SMS, a separate monthly quota key/limit `MonthlySmsMessages` must be entered with baseline values: Free = 0/disabled, Basic = 50, Gold = 200.
- **FR-006a**: `MonthlySmsMessages` MUST be debited as 1 unit for one accepted provider/local delivery adapter SMSregardless of carrier segment count; shipments rejected prior to accepted/submitted state are not debited.
- **FR-007**: `PlanCapabilities.Attachments` for Free MUST be disabled in seed/current tariff data; Basic and Gold remain enabled.
- **FR-008**: Historical attachments and usage events MUST NOT be deleted when new Free attachments are disabled.
- **FR-009**: Tariff table and documentation must distinguish at least three categories: open chat messages (`MonthlyMessages`), sending chat links, SMS messages.
- **FR-010**: The implementation MUST NOT have a hardcode grid only on Free/Basic/Gold outside baseline seed/test data; runtime must read the limits and capabilities from the database.
- **FR-011**: With a temporary override/reset from FB-004, new quota keys MUST be supported by the same operating mechanism if they participate in runtime enforcement.
- **FR-012**: `MonthlyMessages` consumption MUST be idempotency-safe for streaming/retry scenarios: reprocessing one clientMessage id, assistant stream retry, or realtime notification should not create a repeat usage event.saved consumable message.

### Authorization and security

- **AUTH-001**: Ordinary users cannot manually change usage, tariff limits, SMS quota or investment capacity.
- **AUTH-002**: Rate management, reset/override and backfill remain an administrative operation through the existing service/database protected workflows FB-004.
- **AUTH-003: All state-changing chat, attachment, and link-send actions must go through server-side quota validation; client-side checks are not a source of truth.
- **AUTH-004**: Logs and diagnostics must not disclose SMS recipient, full chat transcripts, attachments, provider secrets, or extra PII.

### Data and models

- **Substances**: `Plan`, `PlanLimit`, `PlanCapability`, `UserPlanAssignment`, `QuotaUsageCounter`, `QuotaUsageEvent`, `QuotaAdjustment`; `ChatSession`, `ChatMessage`, `ChatSessionAttachment`, `ChatSessionAiRun`; link send attempts.
- **Changes to ApplicationDbContext/EF Core models**: It is possible to add a new quota key/limit to existing models; new EF migrations are not used.
- **Source of business data**: MS SQL via EF Core runtime data access in `Portal` and compatible access from `ChatWebApp`.
- **Business settings/tariffs/limits**: `MonthlyMessages`, `MonthlyChatLinkSends`, `MonthlySmsMessages`, `Attachments` capability and `SmsSending` capability are stored in the database.
- **File configuration**: is not used for business rules of tariffs/limits; only bootstrap/secrets/environment of existing delivery providers are allowed.

### Database and Database Project

- **Affected Database Project Objects**: `dbo.Plans`, `dbo.PlanLimits`, `dbo.PlanCapabilities`, `dbo.QuotaUsageCounters`, `dbo.QuotaUsageEvents`, `dbo.QuotaAdjustments`, post-deployment seed `Database/dbo/PostDeployment/SeedSettings.sql`.
- **Expected schema diff**: preferably without a new table; seed/data diff is required for Free `Attachments = 0`, the new `MonthlyChatLinkSends`and the new `MonthlySmsMessages`. If the existing scheme does not cover the source-level distinction, it is permissible to add only the minimum.reference/limit rows without EF migrations.
- **Transfer/backfill/cleanup of data**: Use transfer is not performed. Current-period `MonthlyMessages` usage events by `LinkMessageDeliveryService`remain audit history and are not counted in new meters; post-FB-040 `MonthlyMessages` and `MonthlyChatLinkSends` need documentedboundary date/time, from which both counters start from zero.
- **Risks of deleting/changing existing data**: disabling Free attachments does not remove old attachments; renaming/reassigning quota keys should not remove usage ledger/history.
- **Remote target database for sync**: The same remote target DB that is updated via Database project schema compare/sync; before sync you need backup/snapshot or a confirmed rollback plan.
- **Checking plan after schema sync**: check baseline Free/Basic/Gold capabilities/limits, no Free attachment entitlement, availability of SMS quantity limits, correct reading of new quota keys and preservation of historical usage/attachments.Z

## Observations and errors

- **Logated events**: chat message quota allowed/blocked/consumed, attachment quota allowed/blocked/consumed, SMS quota allowed/blocked/consumed, chat-link-send quota allowed/blocked/consumed, missing limit/capability, provider accepted/rejected without over-consuming usage.
- **Runtime service debug panel**: not required as part of a feature; only sanitized runtime messages without DB persistence are allowed for diagnosis.
- **User errors**: when the limit is exhausted, the user / customer sees an understandable message about the tariff limit without table names,quota internals, provider secrets or stack trace. In ChatWebApp after the last allowed AI response over the limitThe message should clearly explain that the service usage limit has been exhausted and sending new messages is not available.
- **Developer/operational errors**: missing quota key, missing PlanLimit/PlanCapability, inconsistent old/new source type mapping and failed consume must be logged through Serilog with internal ids and quota key.

## Success criteria * (required)*

### Measurable results

- **SC-001**: 100% of new client, AI/operator messages and new attachments are checked and debited`MonthlyMessages` when successfully saved, except for the agreed one mandatory AI response over the limit after the lastclient message.
- **SC-002**: A free user cannot download a new attachment to 100% verified chat upload scripts, and existing attachments remain available to the owner according to current access rules.
- **SC-003**: Basic users can send no more than 50 SMS per calendar month UTC, Gold users can send no more than 200 SMS; the next SMS is blocked before the provider sends.
- **SC-004**: Chat links are no longer displayed or documented as an 'Messages per month' expense of the publicThe current-period `LinkSend` usage before the release of FB-040 is not transferred to new meters and remains audit history.
- **SC-005**: Unsuccessful, blocked or unsaved messages / attachments/SMS do not increase the usage of counters/events.
- **SC-006**: After the last authorized exchange, where the AI response is stored above the limit, the client sees a notification of theExhaustion of the service usage limit, and sending new messages is blocked in 100% verified scenarios.
- **SC-007**: If the new client opens the owner’s chat with the already exhausted `MonthlyMessages`, active chat session and opening/initialThe assistant message is not created, and the client sees a message about the limit being exhausted in 100% of the scripts tested.
- **SC-008**: With multiple parallel chat sessions at the limit, each client message already receivedreceives no more than one AI reply/notification, usage reflects these stored AI responses, and new messages after exhaustionLimits are blocked in 100% verified scenarios.

## Verification plan

- **Minimum local inspection**: perform `dotnet build Portal.sln`; separately fix if Database.sqlproj requires inaccessible SSDT/MSBuild tooling.
- **Backend checks**: add/update tests for ChatWebApp/Portal session start quota block, client message consume, opening/initial/completionassistant message consume, AI reply consume, operator message consume, attachment consume/block, Free attachment disabledlink-send quota rename/source, Basic/Gold SMS quantity boundaries, failed provider/no-save scenarios, retry/idempotency scenarios and reset/overrideZnew keys.
- **UI checks**: no new screens; update Playwright UI tests where the user sees quota block in ChatWebApp/Portal orTariff cards/limit texts. Minimum check that after the last allowed AI response over the limit in the chatYou can see a notification about the expiration of the service limit, and sending a new message is not available. Playwright.UI tests must run the browser via `Portal.UiTests/UiBrowserLauncher.cs`.
- **Launching UI tests**: check the `GET http://localhost:64921/Chats`; if the Portal is not running, raise the `docker compose -f Util/docker-compose.yml up --build -d`, wait for the `/Chats`, run the relevant `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter <filter>`, then stop the compose stack if it was raised only for the test.
- **Testing `.env.example`**: This does not apply unless new ZZXPH0Z variables are added.
- **Database checks**: check Database project seed diff, schema compare/sync plan, post-sync rows in ZZXPH0ZZ/ZZXPH1ZZ, start of new onescurrent-period `LinkSend` usage, preservation of old usage/attachments and absence of EF migrations.
- **Feature Backlog closeout**: After successful checks, update `docs/Feature-Backlog.md` item `FB-040` to `[x]` and enable itchange to final commit; if item remains `[ ]`, specify blocker and do not call feature completed.

## Assumptions

- One saved `ChatMessage` transcript message or one successfully saved `ChatSessionAttachment` attachment consumes 1 unit of `MonthlyMessages`.
- One mandatory AI response after the last received client message can be saved and written off in excess of `MonthlyMessages`.The exception does not apply to subsequent client/operator messages, attachments or SMS.
- In parallel sessions, ultra-limited AI replies are only valid for client messages already accepted prior to blocking.Each client message receives a maximum of one mandatory AI response.
- If `MonthlyMessages` is exhausted before a new chat session is created, the exception for mandatory AI reply does not apply because there is no accepted client message that needs to be completed with a response.
- SMS quantity limit is calculated according to the calendar month of UTC and applies to SMS-sending before contacting an external provider.
- One received SMS-sending is considered one `MonthlySmsMessages` unit, regardless of the segment billing of the SMS-provider.
- If a chat link is sent via SMS, it checks `MonthlySmsMessages` and `MonthlyChatLinkSends`, but does not consume `MonthlyMessages` open chat.
- Historical usage events created before FB-040 through `LinkMessageDeliveryService` remain audit history and are not rewritten; current-period `LinkSend` consumption is not transferred to new meters.
