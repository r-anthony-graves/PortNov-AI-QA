# Feature Backlog: ChatBy.Link MVP

**Business requirements source**: [ChatBy.Link BRD](ChatBy.Link-BRD.md)
**Implementation process**: every backlog feature is documented as a separate
Spec Kit feature spec and follows `/speckit.specify` → `/speckit.clarify` →
`/speckit.plan` → `/speckit.tasks` → `/speckit.implement`.
**Bugs and unplanned fixes**: tracked separately in the
[Bug Backlog](Bug-Backlog.md) and implemented through `/speckit.fix` using the
independent `FIX-XXX` numbering scheme.

## Foundation

- [x] **FB-001: Solution foundation**
  Create the architectural foundation: `Portal`, a separate `ChatWebApp`, a shared
  `Database`, Docker support for `ChatWebApp`, and a shared MS SQL database.

- [x] **FB-002: Database-backed settings, plans, and limits**
  Store plans, limits, link-generation rules, provider settings, and runtime
  business settings in MS SQL through the `Database` project.

- [x] **FB-003: Authentication and account**
  Registration, email confirmation, email/password sign-in, Google OAuth, and
  account-linking rules through ASP.NET Core Identity.

- [x] **FB-004: Plans and quotas**
  Free/Pro/Business plans; limits for messages, active chats, attachments,
  campaigns, and parallel threads; runtime enforcement of those limits.

- [x] **FB-040: Chat and SMS message quotas**
  The `Messages per month` limit must apply to client, AI/operator, and attachment
  messages inside an open chat, not to chat-link delivery from Portal. The current
  quota path for sending links must be renamed/described as the chat-link send
  limit. Attachments are disabled on Free, while SMS on paid plans is limited not
  only by capability but also by a monthly numeric quota: Pro — 50 SMS, Business —
  200 SMS.

## User Profile and Settings

- [x] **FB-035: User profile settings**
  A `User Settings -> Profile` page where an authenticated user manages contact
  information: first name, last name, business name, mailing address, billing
  address, and whether the billing address matches the mailing address. Profile
  data is stored in the shared MS SQL database through `UserProfile`/the Database
  project and is accessible only to the account owner.

- [x] **FB-039: Current user's email in the nav header**
  In the shared `nav-header` sidebar of authenticated Portal pages, show the
  current user's email instead of the `Username` placeholder so users can
  immediately see which account they are using. The existing `User settings`
  profile dropdown, `Profile`/`Subscription` links, and logout flow must remain
  unchanged without altering the navigation contract.

## Chat Creation

> **Current MVP contract after FB-028**: AI chat configuration uses only the simple prompt flow (`Dialog instructions` + `Extraction rules`). Advanced mode, the required-field builder, strict collection state, and conditional branching have been removed from the MVP and must not be used as the basis for new features.

- [x] **FB-005: Chat-template configuration**
  Create and edit a chat: name, system prompt, conversation initiator, opening
  message, and completion message. Historical required fields and
  validation/criticality/retry controls were removed from the MVP in FB-028;
  new features must rely on prompt sections and simple structured state.

- [x] **FB-059: Markdown editor and prompt templates for Chat Templates**
  In `Chat Templates -> Template -> Template settings`, update the basic-field
  layout: place `Title` and `Dialog initiator` in the first row as `col-8` and
  `col-4`, and place `Opening message` and `Completion message` in one row as
  `col-6` and `col-6`. Use a Markdown editor for `System Prompt` based on
  `UILib/form_markdown.html`: default `View` mode, 300 px editor height, rename
  `Preview` to `View/Edit`, and remove link/image/code/quote actions from the
  toolbar. Add a DB-backed prompt-template dropdown to the left of the editor:
  each template stores Markdown text, domain/area, and description; after
  confirmation, selecting a template completely replaces the current system
  prompt, which the user may freely edit before saving.

- [x] **FB-060: System Templates and User Templates for System Prompt**
  In `Chat Templates -> Edit chat -> Template`, rename the current prompt-template
  catalog selector to `System Templates` and establish it as the shared system
  template catalog. Add an owner-scoped `User Templates` list below it: users can
  save the current `System Prompt` as a personal template using `Save current
  prompt` and a name entered in a modal form, select a personal template and load
  it through `Load to system prompt` after confirming complete replacement of the
  current `System Prompt`, and delete a personal template after confirmation.
  `Opening message` and `Completion message` must appear above the templates/System
  Prompt block, and the `System Prompt` editor must be 100 px taller than in FB-059.

- [x] **FB-061: Inline-help hints for Portal elements**
  The historical DB-backed implementation is superseded by `FB-063`; future
  changes must use `specs/inline-help.md`, not this storage/runtime approach.
  Add a DB-backed inline-help system for Portal UI elements: a primary circular
  question-mark button, 30% smaller than the `.btn-circle` example in
  `UILib/buttons.html`, appears next to a supported element; clicking it opens a
  `Popover on top` styled like the info alert in `UILib/notifications.html`.
  Help text and related-element information are stored in MS SQL through the
  `Database` project. The first element is `Chat Templates -> Template settings
  -> Title`, with the text `This title will be shown to the client at the top of
  chat window.`

- [x] **FB-063: Migrate inline help from the database to localized resources**
  Stop storing inline-help content in the database because hints are ordinary
  localizable UI copy: runtime updates without redeployment, data-driven
  enablement/disablement, owner/tenant/role-specific help, and a separate
  management UI are not required. Current hints exist only in `Chat Templates ->
  Edit -> Template` and must be moved to the standard `.NET` resource/localization
  mechanism with canonical keys for `Title`, `Dialog initiator`, `System Prompt`,
  `System Templates`, and `User Templates`.

  Scope includes careful removal of the current DB-backed vertical slice:
  `dbo.InlineHelpItems`, `Database/Scripts/SeedInlineHelpItems.sql`, the post-deploy
  include, `Database.sqlproj` entries, the EF entity/DbSet/configuration,
  `IInlineHelpCatalogService`/DI registration, controller hydration,
  `ChatTemplateEditorViewModel` inline-help dictionary/load-failed state,
  DB-backed backend tests, and DB-seeding logic from UI tests. The UI pattern
  remains unchanged: primary circular question button, Bootstrap popover on top,
  plain-text rendering, existing CSS/JS behavior, and no new frontend pipeline.

  Do not add a shared inline-help helper/component/service at this stage; local
  Razor duplication in `_Editor.cshtml` or nearby is acceptable. A missing
  resource must be handled explicitly: if the resource value is absent, empty,
  or `ResourceNotFound`, the help button for the element is not rendered and the
  user does not see a resource key such as `ChatTemplate.Title.HelpText`. Update
  or replace the Playwright UI tests so they verify the five migrated hints in
  `Chat Templates -> Edit -> Template`, popover text from resources, no database
  dependency for inline help, and no direct `playwright.Chromium.LaunchAsync(...)`
  outside `UiBrowserLauncher`.

- [x] **FB-006: Chat-link management**
  Random/custom links, uniqueness, single-use/reusable links, open limits,
  password protection, activation, and deactivation.

- [x] **FB-062: QR code for a chat link**
  In `Chat Templates -> Edit -> Links`, add a `QR code` action for every chat
  link in the `Actions` column/menu so a user can obtain a QR code pointing to
  the same public URL without changing the link, open statistics, or send history.

- [x] **FB-069: Permission checkbox for Send Link**
  In `Chat Templates -> Edit -> Links -> Send Link`, add an `I have permission to
  contact this recipient` checkbox at the bottom of the modal; `Send` remains
  disabled until it is selected. Limit the selected-template preview to a maximum
  height of 250 px and scroll within the preview area when the text does not fit.
  Server-side sending must reject requests without acknowledgment and store the
  acknowledgment audit timestamp in the delivery-attempt history.

- [x] **FB-071: Quick Setup agent**
  Add a `Quick Setup` section to the authenticated Portal's left menu immediately
  after `Dashboard`. It contains an attachment-free, ChatWebApp-style chat wizard:
  the user selects an existing template or describes the conversation goal; the
  agent creates a Chat Template through the same mechanism as the main `Chat
  Templates` UI, optionally creates a calendar with the user-specified name,
  generates a default chat link, and displays it for testing. Quick Setup agent
  conversations are stored in full in MS SQL for later analysis without PII
  redaction, while the wizard's UI state is cleared when the user leaves the page.

## Client Chat and AI

- [x] **FB-007: Basic client ChatWebApp**
  The client opens a link without registering, passes the password gate, sees a
  mobile chat UI, sends messages, and has the transcript persisted.

- [x] **FB-008: AI conversation engine**
  LiteLLM orchestration, streaming replies, transcript/state persistence, and
  completion detection. The historical scope for tracking required fields, the
  validation loop, criticality-based retries, and conditional branches was
  superseded by FB-028 and is no longer supported MVP scope.

- [x] **FB-024: Simplified AI-chat configuration**
  Make a system prompt with `Dialog instructions` and `Extraction rules` the
  primary way to configure simple chats. The historical optional Advanced tab
  and `Enable advanced features` were removed in FB-028.

- [x] **FB-027: Incremental structured-data collection**
  Update structured data after every client message, not only at completion: in
  simple mode, use LLM-assisted extraction based on `Extraction rules`, the
  transcript, and the previous business JSON. The historical advanced path via
  `ChatSessionFieldValues` was removed in FB-028. User-facing JSON must remain a
  clean business result without service fields such as `missingFields`,
  `nextQuestion`, or `isComplete`; those belong only to internal runtime state.

- [x] **FB-028: Remove advanced scenarios**
  Remove strict required fields, collection state, and conditional branching from
  the MVP; retain the simple prompt flow with `Dialog instructions` and
  `Extraction rules` as the only AI-chat configuration method. Before changes,
  agree on, add, and run a feature-specific simple-chat UI regression through
  the LLM prompt.

- [x] **FB-009: Chat attachments**
  Upload documents/photos, associate them with the session, enforce plan and size
  restrictions, and let the platform user view attachments.

- [x] **FB-025: Display attachments in ChatWebApp messages**
  Display client-sent attachments directly in the ChatWebApp message list with
  an attached-file icon and delivery status: pending, a green check mark on
  success, or a red exclamation mark on failure. Remove the legacy
  `Uploaded [filename]` text below the message input.

- [x] **FB-065: Client-chat branding**
  Add a `Branding` tab to `Chat Templates -> Edit`; it is always visible among
  the editor tabs. A user with the `ChatBranding` capability can upload a square
  PNG/JPEG/GIF logo displayed at 50×50 px in ChatWebApp, set background colors
  for the chat header, message area, and entire window, and reset all branding
  settings. If the current plan does not allow `ChatBranding`, the tab remains
  viewable, but its controls are disabled and a blue banner is shown following
  the Webhooks pattern.

- [x] **FB-068: Pre-chat notice for AI-assisted chat**
  Before the actual ChatWebApp conversation begins, the end client must see a
  separate centered screen styled like the current `ChatWebApp/Pages/Index.cshtml`:
  the heading `You are entering AI-assisted chat`, chat name, disclosure that
  information is shared with the link owner and processed by service providers,
  links to the Terms of Service and Privacy Policy, and an `Enter Chat` button.
  The screen appears before the transcript/composer/initial AI flow but does not
  change the existing password gate, blocked/completed/unavailable states,
  transcript storage, attachments, quotas, link resolution, or AI runtime.

- [ ] **FB-023: Personalized chats**
  Pass client context into a chat session through an API, link parameters, or
  another agreed mechanism: client name, external identifiers, and additional
  attributes for personalized greetings, the system prompt, and AI responses.
  MVP scenario: when a client enters the chat, the bot addresses them by name if
  the name was transferred and stored safely in session context. Requires
  clarification of the input format, allowed fields, PII storage rules, precedence
  among API/context/link values, and behavior for missing or untrusted context.

## Dashboard and Session Management

- [x] **FB-010: Session dashboard**
  Lists of chats and sessions, statuses, session details, transcript, collected
  fields, and basic filters.

- [x] **FB-011: Hybrid operator mode**
  Real-time message view, pause bot, manual operator messages, resume bot,
  parallel AI/operator messages, and no edit/delete.

- [x] **FB-026: Real-time attachments in Portal Sessions**
  After a client successfully sends a file from ChatWebApp, the attachment must
  appear in the Portal Sessions list/detail without a reload. Recommended approach:
  a separate internal `ClientAttachmentUploaded` event from ChatWebApp to Portal,
  a DB-backed attachment DTO with an owner-scope check, a SignalR event for the
  Portal UI, appending the attachment to the `Attachments` block, updating the
  attachment count in the Sessions list, and a Playwright UI test in a
  feature-specific Portal.UiTests file.

- [x] **FB-055: Automatic Abandoned status for inactive chat sessions**
  An Active chat session must automatically transition to `AbandonedPlaceholder`
  when at least `ChatEvents/AbandonedTimeout` minutes have passed since
  `LastActivityUtc`. The timeout is stored in runtime settings in minutes; the
  baseline MVP value is 5. Final statuses are not transitioned again, and sessions
  in the `Needs attention` UI state (`AiState = FailedRecoverable`) are not marked
  abandoned. On the first `Active -> AbandonedPlaceholder` transition, the
  existing `ChatAbandoned / Inactivity Timeout` event is sent exactly once per
  session. An end client who re-enters an abandoned session cannot reactivate the
  conversation and sees a separate ChatWebApp page/state: `Unable to enter chat`.

- [x] **FB-057: Contacts**
  Add a separate `Contacts` section to Portal's left menu immediately after
  `Chat Templates`. On top of the current conversation, the system extracts the
  end client's full name, phone, email, and address, but creates/updates a contact
  only when a phone number or email is found in the current session. Deduplication
  is limited to the current account and normalized phone/email values: on a match,
  the existing contact is enriched with discovered information and linked to the
  session; otherwise a new contact is created. Contacts displays a table with
  `Name`, `Contacts (all found)`, `Updated date`, `Sessions`, and `Delete`;
  `Sessions` opens `Chat Sessions` filtered by the selected contact, while
  `Delete` removes only the contact record and session associations, not the chat
  sessions themselves.

- [x] **FB-064: Local timestamp display and timezone-safe booking**
  All user-facing timestamps in Portal and ChatWebApp must be stored and
  transferred as UTC instants but displayed in the current user's or end client's
  browser time zone with an explicit suffix/offset. Date filters on Dashboard,
  Sessions, and Dialog Export must operate on the browser's local calendar days;
  export files must add local timestamp columns for the exporting user's browser
  time zone while preserving UTC columns. Webhook payloads remain UTC-only.
  Calendar/appointment booking must not use browser time as the business time
  zone: allowed hours, slots, capacity, and conflicts are calculated in the
  business/calendar `Calendar.TimeZoneId`. Visitor phrases such as `tomorrow at
  10` are interpreted in visitor browser time and, before confirmation, shown
  together with business time only when visitor/browser time differs, preventing
  users in another time zone from creating conflicts or hidden shifts.

## Events, Notifications, and Export

FB-012 and FB-013 use one chat-template event catalog and one subscription model:
for a selected event, a notification can be sent by email or webhook. Event data
is supplied through placeholders in a configurable email body or configurable
webhook POST body.

- [x] **FB-012: Email notifications for chat-template events**
  Add an `Events` tab, a shared event catalog, and an email delivery channel to
  the Chat Templates editor. The template owner selects events, supplies one or
  more email addresses, and configures the email body through event-data
  placeholders such as chat/session metadata, collected data, and timestamps.
  Each address becomes active only after mandatory subscription confirmation
  using a one-time code sent to the added address. Shared FB-012/FB-013 catalog:
  `Chat Completed` (required MVP event), `Chat Started`, `Chat Abandoned /
  Inactivity Timeout`, `Attachment Uploaded`, `Operator Attention Needed`, and
  `Chat Failed`. FB-012 covers email delivery, address-confirmation statuses, and
  user notifications in Portal; export, SMS, and webhook delivery are excluded.

- [x] **FB-013: Webhooks for chat-template events**
  In the same `Events` tab, add a webhook delivery channel for the same events in
  the shared FB-012/FB-013 catalog. The template owner configures one or more
  webhook endpoints and the POST body through event-data placeholders to send the
  required chat/session metadata, collected data, timestamps, and other permitted
  parameters. The minimum MVP webhook event is `Chat Completed`; the payload is
  sent as a JSON POST, and the system stores delivery status and performs retries.
  Email notifications remain in FB-012; dialog export and SMS are excluded.

- [x] **FB-036: Dialog export**
  Add a dedicated left-menu item and Portal page for exporting dialogs. At a
  minimum, users filter dialogs by chat template, status, activity/completion
  period, and session text/identifier, then export the selected set as JSON, CSV,
  XLSX, or PDF. Export is not an action inside Chat Templates `Events` and is not
  combined with email/webhook delivery.

- [x] **FB-014: Send links to clients**
  Email/SMS templates for sending a link to one client, default templates, and
  message quota accounting.

- [x] **FB-043: Branded email templates**
  Standardize all identified HTML email communications in Portal on
  `UILib/email_templates/chatby.html`: registration/email confirmation, forgot
  password, `Default email invitation`, chat-event email notifications, recipient
  confirmation for chat-event notifications, and usage-limit alerts. SMS
  templates and webhook JSON body templates remain out of scope; user-authored
  custom templates must not be overwritten destructively.

## User Support

- [x] **FB-045: Technical-support chat**
  Add a floating small-chat technical-support component to authenticated Portal
  pages based on `UILib/chat_view.html`: the launcher and chat window are located
  in the lower-left corner; the user can send a message, and the MVP stub always
  responds `Message received`. A real support bot, token streaming, conversation
  storage, attachments, and operator inbox remain out of scope.

- [x] **FB-046: RAG technical-support bot**
  Connect the existing JS support-chat widget to a Portal backend that calls an
  OpenAI-compatible LiteLLM endpoint with RAG through `pgvector-local`. Configure
  the bot endpoint using a separate non-secret parameter,
  `Bot__BaseUrl=http://192.168.0.234:4000`, with fallback to the current
  `LiteLlm__BaseUrl`; configure the model as `Bot__Model=support`. The browser
  does not call LiteLLM directly: the message and a safe HTML snapshot of the
  current page go to Portal; Portal adds the system prompt, constructs a request
  containing `model`, `messages`, `tools`, and `current_page`, then returns the
  model response to the existing floating widget. A separate support page,
  operator inbox, attachments, conversation persistence, and SLA are out of scope.

- [x] **FB-066: Technical-support email ticket**
  In the existing Help & Technical support chat, recognize the user's intent to
  create a ticket; collect the issue description, user login, severity, preferred
  contact method, and contact email/phone; then send a plain-text ticket to
  `artem.oganesyan@gmail.com` through the current email gateway. The MVP does not
  use templates, branding, a separate page, an operator inbox, or a persistent
  ticket registry, but the delivery boundary must allow another transport later.
  After successful delivery, the user sees confirmation that they will be
  contacted within 24 hours; on failure, they are asked to try again later.

- [x] **FB-067: Onboarding tour**
  Add an onboarding tour for newly registered users to authenticated Portal pages
  based on `UILib/tour.html`: after sign-in, the first step points to the `Chat
  Templates` sidebar item; on the `Chat Templates` page, the next hint points to
  `New template`; on the `Create` page, the tour highlights `Title`, `Dialog
  initiator`/Bot selection, and `Opening message`, with an example of a good
  greeting. Store tour content as localizable UI copy in resources, while the
  per-user display state and global `End Tour` dismissal are stored separately
  from the hint text.

## Calendars and Appointment Booking

- [x] **FB-047: Calendars and appointment booking through AI chat**
  Add a `Calendars` item to Portal's left menu with a list of user calendars, a
  calendar view, a settings tab, and manual event creation. Add a `Calendars` tab
  to `Chat Templates -> Edit Chat`, where the template owner selects no more than
  one calendar and sets the event name for automatic booking. When a calendar is
  selected, the AI chat receives availability context, helps the end client choose
  a free time, and, after confirmation, creates an event with notes collected from
  the conversation and structured business JSON. Google Calendar integration,
  external calendars, reminders, and payments remain out of scope.

- [x] **FB-048: Change request — typed appointment draft and LLM-first extraction**
  Rework the runtime appointment flow so conversation understanding and appointment
  data extraction use LLM-assisted extraction into a strongly typed appointment
  draft, while the deterministic coordinator is responsible only for validating
  business rules and creating the event. The draft stores separate `service`,
  `localDate`, `localStartTime`, `contactPhone`, `clientName`, `email`, `notes`,
  and `missingFields` fields plus provenance/updated turn for every field; it must
  not be derived through a generic scan of string values in business JSON. On
  every client message, the LLM updates the draft from the transcript, previous
  draft, and prompt sections; the coordinator then validates allowed services,
  prompt-defined required appointment fields, booking horizon, allowed weekdays,
  excluded dates, capacity, duplicate booking, and confirmation-before-add. A
  date/time selected from suggested slots must not overwrite the service or other
  intake fields; stale/invalid values must be restored from the last valid
  draft/transcript or trigger a clarifying question instead of a deterministic
  rejection such as `we don't offer 07/01`. Scope includes the draft schema/DTO,
  merge rules, prompt/schema validation for LLM extraction, coordinator fallback
  for ambiguous turns, and regression tests for allowed-service chats, suggested
  slot selection, required phone/name/email fields, and calendar-rule failures.
  Existing calendar appointment/runtime-state data does not require migration;
  implementation may clear current calendar data, appointment state, and related
  test/runtime records if that simplifies transition to the typed draft model.
  Final event creation remains deterministic-only: the LLM cannot declare a slot
  available or create a calendar event without successful coordinator validation.

- [x] **FB-050: Change request — parallel StructuredData collection in calendar chats**
  For chat templates with an active assigned calendar, run both extraction flows
  on every client message before calendar-coordinator validation: update
  `AppointmentDraft` and update `StructuredData`. For chat templates without an
  active calendar, the appointment-draft flow must not run; these chats continue
  to use only the normal `StructuredData` collection path. `AppointmentDraft`
  remains the sole source of truth for deterministic booking: event creation,
  availability, booking horizon, allowed services, required appointment fields,
  confirmation, and duplicate-booking checks are based only on the appointment
  draft and calendar rules. `StructuredDataState` is used separately as the
  business projection for Portal `Collected fields`, export/webhooks/visibility,
  and does not affect booking readiness or availability. The added cost and
  latency of two LLM extraction calls for a calendar chat are acceptable; do not
  add conditional logic for disabling the second extraction flow at this stage.

  The implementation must allow the two data projections to remain independent:
  values in `AppointmentDraft` and `StructuredDataState.BusinessDataJson` may
  differ, are not synchronized by copying, and require no conflict resolution.
  If `AppointmentDraft` updates successfully while `StructuredData` extraction
  fails, booking continues; the structured-extraction error remains in the
  debug/diagnostic trace. If the coordinator returns a server-authored response
  after extraction (`NeedsMoreInformation`, `Unavailable`, `NeedsConfirmation`,
  `Booked`, and so on), the LLM response is still bypassed, but a
  `collectedFieldsChanged` real-time event must be sent when structured data
  changes so the Portal UI updates the existing `Collected fields` block.

  `StructuredData` must collect only fields explicitly listed in
  `### Extraction rules ###`; appointment data must not be added to `Collected
  fields` unless requested by those rules. `StructuredDataState.IsComplete` must
  not affect calendar booking. Portal UI is unchanged by this request: `Collected
  fields` continues to show only `StructuredDataState.BusinessDataJson`, without
  a separate appointment-draft view. Scope includes regression tests for a
  calendar chat whose prompt has extraction rules, where the coordinator returns
  a server-authored response, structured fields appear/update in Portal, and a
  structured-extraction failure does not block successful appointment booking.

- [x] **FB-051: Change request — composite completion gate for structured data and appointments**
  Rework runtime completion detection so chat-session completion considers every
  enabled flow rather than only `StructuredDataState.IsComplete`. The system
  treats structured flow as enabled when the chat template has explicit
  `### Extraction rules ###`; the flow is complete only when
  `StructuredDataState.Status == Completed` and `StructuredDataState.IsComplete`
  is `true`. Appointment flow is enabled only when the chat template has an active
  calendar assignment; appointment intent alone, without an assigned calendar,
  must not block normal completion of a structured-only chat because the server
  has nothing to confirm or record in a calendar.

  The completion gate completes a chat only when at least one supported flow is
  enabled and every enabled flow succeeds: a structured-only chat completes after
  all structured fields are collected; an appointment-only chat completes after
  successful booking; a mixed structured+appointment chat remains open until both
  flows complete. The only acceptable appointment success is
  `ChatSessionAppointmentDraft.Status == Booked`; `DuplicateBooking` also counts
  as success because the coordinator must move the draft to `Booked` when an
  active calendar event already exists for the session. When
  `RequireConfirmationBeforeAdd` is enabled, `NeedsConfirmation`/
  `AwaitingConfirmation` are intermediate states and do not complete the chat;
  completion is allowed only after client confirmation and successful
  server-owned booking.

  Do not complete a chat while appointment status is `Collecting`,
  `ReadyForValidation`, `AwaitingConfirmation`, `Blocked`, or `Failed`, or when
  the coordinator returns `NeedsMoreInformation`, `NeedsConfirmation`,
  `Unavailable`, `OutsideBookingHorizon`, or `InvalidCalendar`. The chat remains
  open so the client can provide missing information, confirm the appointment,
  or select another slot/date. If the appointment is booked but structured fields
  are incomplete, continue collecting missing structured information instead of
  showing `This chat is complete`. Conversely, when structured fields are complete
  but the appointment is not booked/confirmed, keep the chat open until booking
  succeeds.

  Replace the simple structured-only `CompletionDetectionService` with a composite
  decision used in both the normal LLM-response branch and the server-authored
  calendar branch. Server-authored calendar replies must no longer always return
  `IsSessionCompleted = false`: after `Booked` or `DuplicateBooking`, apply the
  same composite gate and, if every enabled flow is complete, set the session to
  `Completed`, send the completion message when present, create the summary, and
  dispatch `ChatCompleted`. The completion reason must distinguish at least
  structured-only, appointment-only, and combined structured+appointment
  completion so debug/analytics retain the reason for closing the session.

  Scope includes backend regression tests for all modes: structured-only completion
  remains compatible with current behavior; a calendar-only chat completes after
  `Booked`; `NeedsConfirmation` and `AwaitingConfirmation` do not complete a chat;
  `StructuredDataState.IsComplete == true` does not complete a mixed chat before
  appointment booking; appointment `Booked` does not complete a mixed chat before
  structured completion; and a combined chat completes only after both conditions.
  For UI, add or update `Portal.UiTests` to verify that ChatWebApp does not show
  `This chat is complete` before both flows finish and shows completion only after
  composite success; tests must use the shared `Portal.UiTests/UiBrowserLauncher.cs`.

- [x] **FB-052: Change request — prompt-derived flow gate for structured data and appointments**
  Runtime must derive active flows and required structured fields from
  `### Extraction rules ###` without binding to specific field names such as
  `age`, `weight`, or `height`. If those rules explicitly require structured-data
  collection, enable structured flow, store a generic collection structure for
  the current session, and deterministically track missing required business
  fields. Store the structure as an owner-defined business JSON scaffold plus
  missing-fields state; fields in a general output shape do not block the flow
  unless the prompt declares them required with wording such as required/must
  provide/collect following fields. `Dialog instructions` may define style and
  question order but are not a source of blocking structured fields.

  Appointment flow is enabled only with an active calendar assignment and either
  booking intent in the prompt/template or an explicit appointment request from
  the user in the transcript. In that case the system uses the calendar mechanism,
  but mixed-flow turns first collect missing required structured fields. Until
  those fields are collected, the coordinator must not proceed to final
  confirmation/booking; instead, ask the client about exactly one missing generic
  business field per turn. If structured flow is complete while appointment flow
  remains active and unbooked, the chat stays open until a calendar appointment
  succeeds. If only appointment flow is enabled, without required structured
  collection, the chat may complete after successful booking under FB-051.

  Scope includes prompt-derived flow planning/evaluation, a prompt contract for
  following the algorithm across dialog/structured-extraction/calendar guidance,
  generic required-field enforcement before calendar confirmation/booking,
  independence of `StructuredDataState` and `AppointmentDraft`, a safe debug trace
  for flow flags and missing required fields, backend regressions for arbitrary
  field names and mixed-flow ordering, and a ChatWebApp UI regression preventing
  early completed state. New Portal UI controls/pages, a new frontend pipeline,
  field-specific hardcoding, and external calendar integrations are out of scope.

- [x] **FB-053: Change request — single-prompt orchestration for AI chat and appointment booking**
  Runtime must restore one Portal-authored prompt as the behavioral source of
  truth for the user-facing AI chat: the model, not a server-generated calendar
  branch, writes responses to the end client, follows `Dialog instructions`,
  maintains structured JSON state, and requests deterministic server actions for
  calendar validation/booking. Separate LLM worker prompts for field/calendar
  extraction must not replace agent behavior; this change may temporarily replace
  them with a single model contract where the primary LLM call returns a
  user-facing message, state update, and requested server action.

  The server remains the source of truth for calendar availability, allowed
  services, booking horizon, excluded dates, capacity, confirmation policy,
  duplicate booking, and final event creation. Before the model responds, the
  server supplies bounded context with current JSON state, calendar constraints,
  available slot IDs, and the latest server-validation results. The model may
  offer only server-supplied slots and select `selected_slot_id`/request action,
  but may not declare a slot available/booked/confirmed without a server-validation
  result.

  Scope includes eliminating business-facing server-generated appointment replies
  such as generic missing-field messages; a unified prompt/runtime contract for
  `assistant_message + state_update + requested_server_action`; mapping between
  owner-defined JSON fields and appointment-draft fields; the slot-context
  contract; a deterministic server-action loop; safe debug trace of prompt/context/
  action decisions; backend regressions; and ChatWebApp UI end-to-end tests. New
  Portal UI controls/pages, a new prompt builder, external calendar integrations,
  Google Calendar, payments, reminders, a medical-advice engine, and a frontend
  pipeline are out of scope.

- [x] **FB-054: Month view for appointments in Calendars**
  Add a separate `Month` tab in Portal `Calendars` to display the selected
  calendar as a monthly calendar view based on `UILib/calendar.html` (`App Views
  -> Calendar`, `Striped Table` block), with appointments shown on their respective
  days. Existing `View`, `Settings`, and `Add event` tabs remain; `Month` is a
  read-only view of the current owner's existing `CalendarEvent` records. It must
  support month navigation and display manual and AI-created appointments, an
  empty month, cancelled events, and overloaded days correctly, without changing
  appointment-booking runtime, the Database schema, external calendar integrations,
  Google Calendar, reminders, or the frontend pipeline.

- [x] **FB-058: Public ICS link for Calendars**
  In `Calendars -> Calendar -> Settings`, add a `Public Link` block following the
  existing `Settings` and `Excluded dates` style. The calendar owner specifies a
  URL-safe publication name without spaces, selects a 30/60/90-day publication
  period, generates and saves an access token, and copies a public read-only ICS
  link in the format `[Server__BaseUrl]/calendars/[calendar_name]?token=...` for
  external calendar applications. Add `Server__BaseUrl` to `.env` examples as the
  non-secret base URL of the current Portal server. Scope excludes two-way sync,
  the Google Calendar API, event creation/modification from external applications,
  reminders, and a new frontend pipeline.

## Campaigns

- [ ] **FB-015: Basic campaigns**
  Campaign draft/run/pause/cancel, import/manual contacts, deduplication,
  delivery channels, and campaign limits.

- [ ] **FB-016: Campaign scheduling and concurrency**
  Scheduled start, time zone, maximum parallel sessions, processing queue, and
  progress tracking.

- [ ] **FB-017: Campaign reports**
  Completion rate, sent/opened/completed/skipped, time to first response, and a
  campaign summary report.

## Observability and Analytics

- [x] **FB-018: Business metrics for Grafana**
  Implement backend-only delivery of PII-safe business metrics from `Portal` and
  `ChatWebApp` to an internal metrics endpoint for Grafana. Configure the endpoint
  using the `.env` parameter `Metrics__EndpointUrl`; no API key is required because
  the components are on an internal network. Browser clients do not send metrics
  directly and do not receive `Metrics__EndpointUrl`. The metric list, payload
  format, labels, and frontend-event boundaries are defined in
  `metrics-requirements.md`.

- [x] **FB-038: Runtime debug panel for service messages**
  A runtime-only debug panel in Portal's existing footer, available only to
  authenticated users whose login/email matches a pattern from `.env`. Different
  Portal functions can add sanitized service messages through a shared in-memory
  mechanism without database storage and without replacing structured Serilog/ELK
  events.

- [x] **FB-049: Detailed conversation log in Chat Session Debug Panel**
  Store a persistent, session-scoped debug log for new Chat Session runtime turns
  and show it in a read-only Debug Panel on the session-details page without
  online/live updates. The log includes system and user messages, final system
  prompts, LLM run metadata, prompt-based extraction details, appointment-draft/
  coordinator diagnostics, and other deterministic parsing/validation decisions,
  with safe secret redaction and owner/debug-gated access.

- [x] **FB-019: Analytics dashboard**
  Completion rate, drop-off by question, average/median completion time, active
  chats, and most active chats/users.

- [x] **FB-056: Dashboard Abandoned sessions KPI**
  Replace the `Median time` KPI on Dashboard with `Abandoned sessions`. The primary
  metric is the percentage of abandoned sessions in the selected period; the
  secondary metric is the count of abandoned sessions out of all started sessions,
  in the same display format as `Completion rate`. Top KPI order: `Completion
  rate`, `Abandoned sessions`, `Active chats`, `Average time`. Scope is limited to
  Dashboard; the abandoned-session lifecycle remains covered by completed FB-055.

- [x] **FB-070: Attribution and conversion tracking**
  Capture paid-traffic attribution parameters when a visitor enters
  `app.chatby.link`, retain them through registration, and associate them with the
  new account. Send and deduplicate application-side conversion events
  `account_registered`, `first_chat_template_created`, and `subscription_purchased`
  to the internal audit/reporting layer and configured server-side analytics/
  conversion integrations so Google Ads can optimize for actual registrations,
  product activation, and paid subscription value instead of weak engagement events.

## Billing and Payments

Shared implementation guidance for **FB-029–FB-033**: Portal stores an internal
billing model with `ProviderKey`, normalized statuses, and audit/idempotency records,
but does not introduce a generic multi-provider payment-gateway abstraction in the
MVP. The concrete MVP payment-provider implementation is **Stripe**: Stripe-specific
integration points (Checkout Sessions, hosted checkout, post-payment webhook events,
and test payments) must follow the [Stripe integration reference](StripeDoc.md) and
be connected as a concrete Stripe billing module with DB-backed feature flags/settings
for enablement, disablement, and staged rollout.

- [x] **FB-029: Billing foundation and payment provider**
  A basic billing model over existing plans and user assignments: customer/
  subscription/payment status, provider-aware records with `ProviderKey`, a concrete
  Stripe billing module ([Stripe integration reference](StripeDoc.md)), feature
  flags/provider settings for enabling Stripe flows, database storage of payment/
  billing metadata, safe webhook-event processing, and structured logging without
  secrets or unnecessary PII. Pro/Business prices remain managed business data and
  are not hardcoded.

- [x] **FB-030: Plan selection and self-service checkout**
  Users can select Free/Pro/Business, move from Free to a paid plan through checkout,
  and initiate an upgrade/downgrade. The system updates plan assignment only after
  the payment provider confirms billing status; the MVP checkout flow must use the
  concrete Stripe Checkout module gated by billing feature flags
  ([Stripe Checkout reference](StripeDoc.md#stripe-hosted-page)). Payment errors are
  shown in a clear user-facing message.

- [ ] **FB-031: Billing account page and subscription management**
  In the account area, users see their current plan, billing status, subscription
  period, available subscription-management actions, and a link to the provider-
  hosted customer portal/payment management. For the MVP, provider-hosted actions
  must lead to a Stripe-backed management flow through the concrete Stripe billing
  module and reference the [Stripe integration reference](StripeDoc.md) in
  spec/plan/tasks. UI must use existing Portal conventions: tabs, confirmation
  dialog, and notifications.

- [x] **FB-032: Usage visibility and limit notifications**
  Users see message consumption relative to the plan limit and receive notifications
  as the limit approaches. Data comes from the existing FB-004 quota runtime; the
  billing UI does not maintain a separate usage counter or duplicate quota rules.
  Billing status that affects paid-usage availability comes from normalized billing
  state, synchronized by the Stripe module in the MVP.

- [ ] **FB-041: Limit order in the Subscription card**
  In plan cards on `User Settings -> Subscription`, the order of `Limits` rows is
  controlled by the plan limit's `ListOrder` and displayed consistently for
  Free/Pro/Business: Monthly messages, Active Chats, Monthly Chat Link Sends,
  Monthly Sms Messages, Campaign Contacts, Campaign Parallel Threads.

- [x] **FB-042: Rename plans to Free/Pro/Business**
  Rename the legacy Free/Basic/Gold MVP plan lineup to Free/Pro/Business,
  respectively, while preserving existing limits, capabilities, prices, billing
  mappings, and user assignments. Review and update runtime logic, seed SQL, active
  documentation, backend/UI tests, and all Portal UI/copy that relies on the old names.

- [ ] **FB-033: Payment lifecycle enforcement**
  The system correctly handles subscription active, past_due, canceled, unpaid,
  and payment failed: it applies agreed grace behavior, blocks only paid capabilities
  when necessary, retains event history for audit, and does not delete user chats,
  sessions, usage history, or attachments. Map Stripe webhook/checkout lifecycle
  events to normalized billing events according to the
  [Stripe post-payment events reference](StripeDoc.md#handle-post-payment-events).

- [ ] **FB-034: Invoices/receipts and direct billing post-MVP**
  Post-MVP invoicing, receipts/invoices, tax details, and commercial billing
  information. Excluded from minimum subscription checkout because the BRD places
  direct billing/invoicing outside the MVP.

- [ ] **FB-037: Billing-event recovery and reconciliation**
  A separate flow for safely reprocessing and reconciling failed/unmatched billing
  events after configuration/data issues are corrected. Problem: FB-029 stores
  webhook events, idempotency records, and sanitized diagnostics, but does not store
  raw Stripe payloads and must not replay events automatically without a selected
  recovery mechanism. Cases requiring separate clarification: a Stripe webhook
  arrives before the local customer/subscription record; an event cannot be processed
  because a plan price mapping or secret reference is missing; a DB/concurrency
  failure leaves the event in failed/unmatched status; an operator must safely retry
  processing through Stripe event refetch/reconcile or another agreed mechanism,
  without raw-payload persistence, exposing secrets/PII, or changing billing state twice.

## Security and Compliance

- [ ] **FB-020: Security and compliance hardening**
  CCPA checks, PII boundaries, secrets policy, authorization audit, retention rules,
  TLS assumptions, and an operational checklist.

- [x] **FB-021: Remove legacy secrets from code and configuration**
  Remove hardcoded credentials from `Portal/Program.cs` and passwords/connection
  strings from tracked `Portal/appsettings*.json`; move values to user secrets,
  environment variables, or an agreed secret store; update bootstrap validation;
  and verify that logs do not expose secrets.

- [x] **FB-022: Apply quotas to chat templates**
  Apply FB-004 runtime quota enforcement to chat-template creation and active state:
  check the active-chat limit, show a user-facing blocked state, log quota blocks,
  and test boundary scenarios.
