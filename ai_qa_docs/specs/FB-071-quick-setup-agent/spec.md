# Feature specification: Quick Setup Agent

**Feature Branch**: `FB-071-quick-setup-agent`  
**Created.**: 2026-08-13  
**Status**: Draft - ready for planning  
**Input description**: You need to add a quick setup section to the left menu after Dashboard; implement a chat interfacewith the design of a similar ChatWebApp, fixed height, with a text input field and without the possibility of joiningfiles; when opening, show an English message with a suggestion to describe the purpose of the chat or select a ready-made template;Template selection terminates further questions on template; with free description, the agent compiles a custom template on the template.existing templates as examples; if intent/template implies a calendar, the agent creates a calendar afterenter only the calendar name by the user; then save the Chat Template, create a default link and show the link;created template is available in the regular list of Chat Templates and edited by the same mechanism;quick setup dialog is cleared; for inference add `QuickSetupAgent__Model=gpt-oss:120b-cloud`, host/key current; dialogs are stored in the database completely foranalysis without PII replacement.

## Purpose and boundaries

- **Purpose of the user script**: Authorized user quickly receives working Chat Template and test chat linkwithout manual passage through the entire editor to assess the capabilities of the system and quickly reach the first testableAI chat.
- **Outside the region**: new public ChatWebApp runtime, attachments to Quick Setup, email/SMS link,custom link, password-protected link, advanced field builder/conditional branching, Google Calendar/external calendar integrationseparate management UI to analyze quick setup transcripts, edit the created template directly in Quick SetupAfter completion, save the wizard state draft when leaving the page.
- **User roles affected**: Authorized Portal user owning Chat Templates/Calendars/Chat Links; internal ownerA product/operator as a future consumer of stored quick setup dialogs for analysis. The end client of the chat linkreceives only the usual ChatWebApp from the created link.
- **BRD compliance**: `docs/Product.Name-BRD.md`, Sections 1 Brief Summary, 2 Description of the Problem, 3.1 Main User, 4 Reviewdecisions", 5.2.1 "Basic parameters", 5.2.2 "Reference and access settings", 5.2.3 "Data extraction rules", 5. 4."AI Dialogue Engine", 6.2 US-003 "Creating a Chat", US-004 "Configure Retrieval Rules", US-006 "Configure a Link" andCurrent calendar booking capabilities implemented after BRD through `FB-047`-`FB-054`.
- **backlog correspondence**: `docs/Feature-Backlog.md`, item `FB-071: Quick Setup agent`; feature complements completed `FB-005`, `FB-006`, `FB-024`, `FB-028`, `FB-047`, `FB-052`, `FB-053`, ZZZXPH10Z, ZZZZZZZXPH10Z, ZZZZXPH11Z and `FB-070`.
- **Backlog closeout**: After successful implementation, item `FB-071` in `docs/Feature-Backlog.md` should be updated to `[x]` until final commit; if blocker remains, item remains open and blocker is fixed.
- **Bug Backlog Compliance**: This is a backlog feature, not a bugfix.
- **Git workflow**: current feature branch `FB-071-quick-setup-agent` created mandatory pre-specify hook prior to the creation of spec/checklist artifacts.
- **MVP/US market/out-of-scope check**: feature included in MVP as time-to-first-template acceleration and core value demonstration for USmarket. It does not return remote advanced scripts to FB-028, nor does it add out-of-scope BRD elements like command scripts.accounts, native mobile app, direct billing/invoices, HIPAA workflow, Google Calendar or formal SLA.

## Clarifications

### Session 2026-08-13

- Q: Which saved templates should Quick Setup show and use as examples? → A: Only active System Templates.
- Q: How long should raw Quick Setup dialogs be retained for analysis? → A: Indefinitely as internal product-analysis history.
- Q: Should AI-generated custom templates require confirmation before artifact creation? → A: Always ask for confirmation before artifact creation, including selected System Templates.

## UI, navigation and coordination

- **Pages affected**: new authorized Portal page `Quick Setup`; existing `Chat Templates` index gets new entries onlyvia the common data/model path, without a separate visual mode; `Calendars` receives the created calendar through a conventionallist.
- **Shapes affected**: chat composer with one text input/textarea for messages; template selection controls insideThe `Calendar name` field appears only when the agent has determined calendar/appointment intent. Attachmentsinput/button is completely missing.
- **Affected tables/lists**: Start list of saved templates inside Quick Setup transcript is built from active templates only`SystemPromptTemplates`; owner-scoped `UserPromptTemplates` is not displayed or used as examples. The existing list of `Chat Templates` shouldShow the template created after a successful setup without a separate quick-setup filter.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: `Portal/Views/Shared/_Navigation.cshtml` adds `Quick Setup` immediately after `Dashboard` and before `Chat Templates`; topbar/profile/search does not change; new page breadcrumbs show `Home / Quick Setup`.
- **UI alternatives that require harmonization**: Nope. The owner clearly set a separate menu item after `Dashboard`, chat-like master in the style of ChatWebApp, fixed height and no attachments.
- **Selected and agreed decision**: a separate Portal page with embedded chat panel fixed height. When opening a pageThe new UI-dialog always starts: the assistant message is shown in English and below the inline list of selectable savedTemplates. Transcript scrolls inside a panel; panel doesn't grow in a long dialog. If the user leavesa page or opens another section, the UI-state is cleared and a new dialog begins the next time it opens.The past transcript is stored in the database for analysis.
- **UILib reference examples**: checked by `UILib/layouts.html` for basic left side navigation layout, `UILib/chat_view.html` for INSPINIA chatpanel/transcript/composer patterns, `UILib/form_basic.html` for single-field form validation and input/button grouping, `UILib/form_wizard.html` for wizard-likeprogression, `UILib/notifications.html` for non-blocking info/error states. Main visual source for messages/composer - current`ChatWebApp/Pages/Link.cshtml` and `ChatWebApp/wwwroot/css/chat.css`.
- **Component style**: existing `_Layout`, `_Navigation`, `_TopNavbar`, `wrapper wrapper-content`, `ibox`, Bootstrap grid/forms/buttons, FontAwesome icons and Portal shared notification stack. Chat panel visually repeats ChatWebApp: header, transcript area.left/right message bubbles, muted timestamps/labels, bottom composer, stable send button. Attachment form and `+` button fromChatWebApp must not be rendered in Quick Setup.
- **Portal UI Conventions**: `docs/Portal-UI-Conventions.md` is complied with. State-changing actions use CSRF/server-side validation. Operation success/errorZmessages use ZZXPH1ZZ/ZZXPH2ZZ notification stack where a page-level notification is required; native ZZXPH3ZZ/ZZXPH4ZZ is not used.Quick Setup artifact confirmation is rendered as an in-chat assistant summary/confirmation action, not a shared destructiveconfirmation dialog. New tabs, destructive confirmation dialogs and page-width banners are not added.

## User scenarios and verification

### User Story 1 - Open Quick Setup and select ready-made template (Priority: P1)

The user opens a new sidebar item `Quick Setup`, sees the chat-like wizard, reads the start message and selects one.from saved templates, so that the system immediately creates a working Chat Template and default link without additional questions aboutTemplate content.

**Why is this a priority?**: A quick path through existing templates demonstrates the value of a product with minimal friction.

**Independent verification**: open `Quick Setup`, select template from rendered saved template list, waitcomplete and verify that the created Chat Template appears in the normal `Chat Templates` list and the link shown opensChatWebApp.

**Acceptance scenarios**:

1. **Dano.** Authorized user is in Portal, ** when** he opens sidebar item `Quick Setup`, **then** itemThe page opens with an empty transcript except initial assistant message and savedtemplate list.
2. **Dano.** Active saved templates exist, **when** Quick Setup page loads, **then** assistant message contains the text `In this wizard, you can quickly configure a Chat Template and explore what the system can do. Please describe the purpose of the chat, or choose one of the ready-made templates below.` and the template list is shown immediately below it.
3. **Dano.** User selects saved template, **when** selection is submitted, **then** selected templateAs selected, agent does not ask additional template-content questions, and proceeds to calendar-name stepWhen required or to a concise setup summary and confirmation step before artifact creation.
4. **Dano.** Selected template does not imply calendar usage, ** when** user confirms artifact creation from the setup summary, **then** user sees the created public chat link and can open it to test the chat.

---

### User History 2 - Describe the desired chat and get custom template (Priority: P1)

The user, instead of choosing template, describes the purpose of the dialogue, and the agent sets only the necessary clarifications.custom Chat Template using existing templates as examples of expected prompt quality and structure.

**Why is this a priority?**: The main value of a quick setup is to turn a natural description into a ready-made prompt-based chat template.

**Independent verification**: enter a free description, pass a short custom flow, check generated `SystemPrompt` in created Chat Template and verify it follows simple prompt flow with `Dialog instructions` and `Extraction rules`.

**Acceptance scenarios**:

1. **Dano.** The user writes the purpose of the chat instead of choosing a template, ** when ** agent has enough information to createa useful template, **then** agent generates a custom Chat Template with title, system prompt, dialog initiator,opening message and completion message.
2. **Dano.** User description is incomplete, **when** agent needs more detail, **then** agent asks concise follow- upquestions focused on goal, target respondent, information to collect, tone and completion behavior, without exposinginternal prompt-engineering instructions.
3. **Dano.** active System Templates exist, **when ** custom template is generated, **then ** generated prompt follows thethe same desired output style as active System Templates and uses the MVP simple prompt flow, not legacy advanced fields orconditional branching.
4. **Dano.** agent generated a custom template draft, ** when** the draft is ready for artifact creation, **then** usersees a concise generated summary and must confirm creation before any Chat Template, Calendar or Chat Link is created.
5. **Dano.** custom setup completes after user confirmation, ** when** user opens the created template in `Chat Templates -> Edit`,All generated values are editable through the existing editor without special quick-setup-only behavior.

---

### User Story 3 - Create a calendar-backed template (Priority: P1)

If selected template or custom intention involves appointments, booking, scheduling, events or calendar usage,The agent reports that a calendar will be created, asks only for the name of the calendar, then shows a setup summary for the calendar.confirmation and after confirmation creates a calendar, links it to Chat Template and explains that the settingsavailable at `Calendars`.

**Why is this a priority?**: Calendar flow is already an important supported scenario, but a quick setup should keep it simple.

**Independent verification**: select or describe the appointment-booking scenario, specify the calendar name, confirm the setup summary, then check the created Calendar, `ChatTemplateCalendarSetting`, generated Chat Template and link.

**Acceptance scenarios**:

1. *Dano.** selected template or user intent clearly implies calendar booking, ** when** agent reaches calendar step,Agent says that a calendar will be created for working with events and asks the user only for the calendarname.
2. **Dano.** user submits valid calendar name, ** when** agent prepares finalization, ** then** user sees a concise setup summary and must confirm before any Calendar, Chat Template or Chat Link is created.
3. **Dano.** user confirms calendar-backed setup summary, ** when** setup completes, **then** a new active calendar iscreated with default calendar parameters, assigned to the created Chat Template and agent tells the user that thecalendar will be created and its parameters can be changed in `Calendars`.
4. **Dano.** calendar name is empty or invalid, ** when** user submits it, **then** agent asks for a valid name and nocalendar/template/link is finalized until a valid calendar name is provided and the user confirms artifact creation.
5. **Dano.** calendar-backed setup successes, when** user opens `Calendars`, then** created calendar is visible under the same owner account and can be edited through the existing Calendars UI.

---

### User Story 4 - Save full dialog for analysis, but reset UI when leaving (Priority: P2)

The system stores a full quick setup dialog in the database for subsequent analysis, but does not restore it to the user after leaving the page.

**Why is this a priority?**: The owner receives material to improve agent quality, and the user does not return to the semi-state of the master.

**Independent verification**: Pass the partial and completed Quick Setup dialogs, leave the page and return, check the new empty UI-dialog and persisted raw transcript records with completed/abandoned status.

**Acceptance scenarios**:

1. **Dano.** The user sent messages in Quick Setup, ** when** messages are accepted, ** when** every user and assistant message is persisted in full body text without PII replacement, masking or redaction.
2. **Dano.** The user leaves Quick Setup before completion, ** when** he returns to the later section, **then** theUI starts a fresh dialog with the initial assistant message and template list; previous transcript is not restored inUI.
3. **Dano.** setup completes successfully, ** when** final link is shown, **then** persisted conversation is marked completed and links to created template/link/calendar artifact ids for later analysis.

### Border cases

- No saved templates are active or the catalog cannot be loaded: initial message still appears; template list area shows a safe empty/unavailable state and invites the user to describe the chat goal.
- User sends an empty/whitespace message: composer validation asks for text and does not call inference.
- User double-clicks a template option or send button: only one active turn is processed and duplicate artifact creation is prevented.
- User declines or does not confirm a generated setup summary for either custom-description flow or selected System Template flow: no Chat Template, Calendar or Chat Link is created, and the dialog remains available for revision or restart.
- Agent response is interrupted or inference fails: user sees a recoverable message and can retry without losing already persisted transcript messages.
- Chat Template quota blocks creation: agent explains the quota/block reason using safe user copy, does not create link/calendar, and marks the quick setup conversation failed or blocked.
- Default link generation conflicts or selected chat link server is unavailable: system retries/handles according to existing link generation rules; no public URL is shown until a valid active link exists.
- Selected template/custom intent implies calendar but calendar creation fails: setup does not show a test link as complete; user gets a recoverable error and persisted conversation captures failure metadata.
- Calendar name duplicates an existing user calendar name: system follows existing Calendars validation/allowed behavior; if duplicate names are allowed, creation succeeds, otherwise agent asks for another name.
- User leaves page while a turn is streaming/running: UI state is abandoned for that page visit; server should avoid completing visible artifacts without a completed finalization step, or must persist a failed/abandoned status if finalization cannot be confirmed.
- Created template is archived/deleted later through normal UI: quick setup transcript remains analysis history and is not mutated except artifact status may be inferred from current data.
- Raw transcript may contain PII or confidential business information by design: analysis access must be restricted, and logs/external telemetry must not duplicate raw transcript bodies.
- Mobile/narrow viewport: fixed-height chat panel remains usable, transcript scrolls inside the panel, composer remains visible, text/buttons do not overlap.

## Requirements

### Functional requirements

- **FR-001**: The system MUST add the authorized Portal section `Quick Setup` to the left menu immediately after `Dashboard` and before `Chat Templates`.
- **FR-002**: Quick Setup page MUST render a chat-like panel with fixed page height, internal transcript scrolling,bottom text composer and no attachment controls, file inputs, drag/drop upload or attachment endpoints.
- **FR-003: On every fresh opening of Quick Setup page, system MUST start a new UI dialog and render the initial assistant message exactly: `In this wizard, you can quickly configure a Chat Template and explore what the system can do. Please describe the purpose of the chat, or choose one of the ready-made templates below.`
- *FR-004**: Initial assistant content MUST include a selectable list of active saved templates from the `SystemPromptTemplates`catalog only; current user's `UserPromptTemplates` MUST NOT be shown in Quick Setup or used as examples.
- **FR-005**: If a user selects a saved template, system MUST set it as selected for the quick setup flow and MUST NOTask further questions about template content; only non-template artifact steps such as calendar name when requiredfollowed by final artifact-creation confirmation, may occur before creation.
- **FR-006**: If the selected saved template does not imply calendar usage, Quick Setup MUST show a concise setupsummary and explicit user confirmation before creating a Chat Template from that selected template andContinuing to default link creation.
- **FR-007**: If the user types requirements instead of selecting a saved template, Quick Setup agent MUST compose acustom Chat Template from the dialog, using active System Templates as examples of the expected output quality,structure and style.
- **FR-008**: Generated custom `SystemPrompt` MUST use the supported MVP simple prompt flow with clear `Dialog instructions` and `Extraction rules`;it MUST NOT reintroduce legacy advanced required-field builder, strict collection state or conditional branching.
- FR-008a: Before artifact creation in any Quick Setup flow, including selected System Templates andSHOULD show a concise generated setup summary and require explicit userconfirmation before creating Chat Template, Calendar or Chat Link artifacts.
- **FR-008b**: Selected System Template flow confirmation MUST NOT ask template-content questions; the confirmation step is limited to approving artifact creation from the selected template, calendar name if required and default link parameters.
- **FR-009**: Generated or selected template finalization MUST produce standard Chat Template fields: `Title`,`SystemPrompt`, `DialogInitiator`, `OpeningMessage` and `CompletionMessage`, with values satisfying the same validation rules as the existing ChatTemplates editor.
- **FR-010**: Quick Setup artifact creation MUST use the same Chat Template creation rules, quota enforcement, defaultnotification template creation and persistence path as the main `Chat Templates` UI; no agent-only template table, schema oralternate edit mechanism is allowed.
- **FR-011**: Created Chat Templates MUST appear in the existing `Chat Templates` list for the same owner and remain fully editable by the existing create/edit UI.
- **FR-012**: Quick Setup MUST create exactly one default active chat link after successful Chat Template creation,using existing link generation rules and default parameters: random identifier, reusable use, no open limit, nopassword protection, default active server/base URL and active status.
- **FR-013**: Final assistant response MUST display the public URL of the created default link as a clickable link so the user can open and test ChatWebApp.
- **FR-014**: Quick Setup MUST determine calendar intent from selected template metadata/body or custom dialog when theclearly scenario includes appointment, booking, scheduling, event, availability, reservation or equivalent calendarlanguage.
- **FR-015**: When calendar intent is detected, agent MUST inform the user in English that a calendar will be created for events and ask only for `Calendar name`.
- **FR-016**: After a valid calendar name is provided and the user confirms the setup summary, system MUST create a newactive Calendar for the owner using the current Calendars default parameters, then assign that calendar to the createdChat Template through the existing calendar assignment model.
- FR-017: For calendar-backed Quick Setup, the agent MUST tell the user that the calendar will be created and that its parameters can be changed in `Calendars`.
- FR-018: Calendar-backed template assignment MUST provide a default event title derived from the generated ChatTemplate title, because the user must not be asked for event-title configuration during Quick Setup.
- FR-019: If the user leaves Quick Setup page, navigates away, reloads from a clean GET or opens another Portalsection, visible quick setup dialog state MUST be clear; subsequent opening starts again from the initial assistantmessage and saved template list.
- **FR-020: System MUST persist complete quick setup conversations in MS SQL indefinitely as internalproduct-analysis history, including every user message, assistant message, selected template references, model name,turn timing, final status and created artifact ids where applicable.
- **FR-021**: Persisted quick setup conversation messages MUST store full raw message body without PII replacement, masking, redaction or summarization.
- **FR-022**: Persisted quick setup transcripts are analysis data only and MUST NOT appear in ordinary Portal user-facing lists or be used to resume the user's Quick Setup UI session.
- **FR-023**: Quick Setup inference MUST use the existing LiteLLM host/base URL and API key configuration while reading the new model override variable `QuickSetupAgent__Model`.
- **FR-024**: `.env` examples for Portal local and compose testing MUST include `QuickSetupAgent__Model=gpt-oss:120b-cloud` as a non-secret model override; no new Quick Setup host/key secret is introduced.
- **FR-025**: If `QuickSetupAgent__Model` is absent, implementation MUST have a safe documented fallback to the current Portal AI model setting, but test configuration must use `gpt-oss:120b-cloud`.
- **FR-026**: Quick Setup MUST keep user-facing copy in English for MVP US-market consistency.

### Authorization and security

- **AUTH-001**: Quick Setup page, message send/finalization endpoints and created artifacts are available only to authenticated Portal users through existing ASP.NET Core Identity authorization.
- **AUTH-002**: State-changing operations for sending a Quick Setup message, selecting a template, creating Chat Template, creating Calendar and creating Chat Link require server-side validation, owner scoping and CSRF/antiforgery protection appropriate for Portal POST/AJAX requests.
- **AUTH-003**: Created Chat Templates, Calendars, ChatTemplateCalendarSettings, Chat Links and persisted Quick Setup dialogs MUST be scoped to the current Identity user and must not be readable or mutable across users.
- **AUTH-004**: Registration/login/password handling remains standard ASP.NET Core Identity; this feature must not add custom password hashing, custom auth state or role-management behavior.
- **AUTH-005**: Raw quick setup transcript persistence without PII redaction and without automatic retention expiry is an explicit product requirement. Access to analysis transcripts must be internal/owner-approved and not exposed to ordinary users by default.
- **AUTH-006**: Serilog logs, metrics and runtime debug messages MUST NOT duplicate full raw quick setup message bodies, secrets, API keys, link passwords or excessive PII; logs should use conversation id, owner id, artifact ids, status and safe failure categories.
- **AUTH-007**: Agent prompt/context must not include secrets. Only active System Templates may be provided as examples; owner-scoped User Templates are excluded from Quick Setup prompt/context.

### Data and models

- **Substances**: `QuickSetupConversation` with owner, status, selected source/template ids, model name, started/completed/abandoned timestamps, created ChatTemplate/ChatLink/Calendar ids, failure metadata and indefinite-retention analysis purpose; `QuickSetupConversationMessage` with conversation id, sequence, sender role, raw body, created timestamp and optional turn metadata; generated `ChatTemplate`; optional generated `Calendar`; `ChatTemplateCalendarSetting`; generated default `ChatLink`.
- **Changes to ApplicationDbContext/EF Core models**: add runtime EF models/DbSet/configuration for quick setup conversations/messages and relationships toIdentity user and created artifacts. Existing `ChatTemplate`, `Calendar`, `ChatTemplateCalendarSetting` and `ChatLink` models remain canonicalartifact models. EF migrations are prohibited.
- **Source of business data**: MS SQL via EF Core runtime access in `Portal`; saved template source for Quick Setup is active `SystemPromptTemplates` only; created artifacts use existing `ChatTemplates`, `Calendars`, `ChatTemplateCalendarSettings` and `ChatLinks`.
- **Business settings/tariffs/limits**: Chat Template quota and link generation rules remain DB-backed existing business settings. Quick Setup does not introduce new tariff or quota settings.
- **File configuration**: add non-secret model override `QuickSetupAgent__Model=gpt-oss:120b-cloud` to `Portal/.env.example` and `Util/.env.portal.example` for testing. Continue using existing `LiteLlm__BaseUrl` and `LiteLlm__ApiKey`; no real secrets are committed.

### Database and Database Project

- **Affected Database Project Objects**: additive tables expected as `dbo.QuickSetupConversations` and `dbo.QuickSetupConversationMessages` or equivalent owner-approved names; foreign keys/references to `AspNetUsers`, optional nullable references to `ChatTemplates`, `ChatLinks` and `Calendars`; no SQL users/logins/server principals.
- **SQL security bindings**: SQL users/logins/server principals/role memberships are environment-specific and are not included in `Database.sqlproj`, DACPAC or schema sync.
- **Expected schema diff**: additive quick setup transcript tables with owner id, status, selected template reference fields, model name, artifact ids, timestamps, raw message body, sequence/order constraints, and indexes for owner/status/created date and analysis queries by model/status/template source.
- **Transfer/backfill/cleanup of data**: historical Quick Setup dialogs do not exist before release; no backfill is required. Existing Chat Templates, Calendars and Chat Links are not migrated. No automatic purge/anonymization job is planned for quick setup transcripts.
- **Risks of deleting/changing existing data**: no destructive changes expected. Main risk is indefinite storage of raw PII-containing transcript text by design, so access boundaries, log boundaries and operational data-handling expectations must be verified.
- **Remote target database for sync**: standard development/test/release MS SQL target selected by deployment owner for Portal Database project schema compare/sync; production sync requires normal owner confirmation/backup practice.
- **Checking plan after schema sync**: verify quick setup transcript tables, constraints and indexes exist; verify insert/select of completed and abandoned conversations with full raw message bodies; verify created artifact ids can reference existing tables; verify no environment-specific SQL users/logins/role memberships were included.

## Observations and errors

- **Logated events**: quick setup page opened, conversation started, template catalog loaded/unavailable, template selected, custom generation started/completed/failed, calendar intent detected, calendar name accepted/rejected, artifacts created, default link created, conversation completed/abandoned/failed, duplicate finalization ignored. Logs include safe ids/status/source/model and exclude raw message body, API keys and secrets.
- **Runtime service debug panel**: not used as a mandatory part of FB-071. If planning chooses to emit runtimedebug panel entries, messages must be sanitized summaries only and must not persist raw transcript outside theDedicated quick setup DB tables.
- **User errors**: validation and recoverable failures appear as assistant messages in the transcript or Portal notification stack without breaking page layout; examples include empty message, unavailable template catalog, inference timeout, quota block, calendar name validation and link creation failure.
- **Developer/operational errors**: model configuration missing, LiteLLM non-success, invalid model response, JSON/prompt parse failure, DB persistence failure, artifact transaction failure, duplicate request/idempotency conflict and schema mismatch are logged with correlation/conversation ids and safe failure categories.

## Criteria for success

### Measurable results

- **SC-001**: 100% tested authenticated users see `Quick Setup` immediately after `Dashboard` in the left menu and can open the page from that item.
- **SC-002**: 100% fresh Quick Setup page openings show the required English initial message and saved template list before the user sends any message.
- **SC-003**: In template-selection tests, selecting a non-calendar template shows a concise setup summary, creates no artifacts before confirmation, and after confirmation creates a standard Chat Template and one clickable test link without any additional template-content question.
- **SC-004**: In custom-description tests, agent shows a concise generated setup summary, creates no artifacts before confirmation, and after confirmation produces a prompt-based Chat Template that follows the current simple prompt flow and is editable in the existing Chat Templates editor.
- **SC-005**: In calendar-intent tests, the user is asked only for calendar name before the setup summary, no artifacts are created before confirmation, and successful completion creates a Calendar, assigns it to the Chat Template and shows a test link.
- **SC-006**: 100% successful Quick Setup outputs create Chat Templates that appear in the normal Chat Templates list and can be updated through the normal editor.
- **SC-007**: Leaving and reopening Quick Setup starts a fresh visible dialog in 100% of UI tests, while the previous raw transcript remains available in persisted analysis records.
- **SC-008**: The chat panel keeps a stable height and usable composer across desktop and mobile checks, with no attachment controls and no incoherent text/control overlap.
- **SC-009**: Representative saved-template happy paths complete in one user selection plus one confirmation after page open, and representative custom-description happy paths complete within five user messages plus one confirmation.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore`; because Database project changes are expected, use Visual Studio MSBuild with SSDT for DB/full solution validation, for example `MSBuild.exe Portal.sln /restore:false`. `dotnet build Portal.sln` is not a full `.sqlproj` validation.
- **Backend checks**: add/update `Portal.Tests` for Quick Setup prompt/template selection behavior, custom template generation contract, calendar intent detection, calendar-name validation, default artifact creation, quota blocking, idempotent duplicate finalization, use of `QuickSetupAgent__Model`, raw transcript persistence, no UI resume from persisted transcript and owner-scoped access.
- **UI checks**: add Playwright UI tests in `Portal.UiTests/FB-071-quick-setup-agent.cs` for sidebar order, initial message/template list, selecting a template, custom description happy path, calendar-name flow, generated link rendering/opening, page-leave reset, fixed-height transcript scroll, no attachment controls, desktop/mobile layout and no direct `playwright.Chromium.LaunchAsync(...)` outside `UiBrowserLauncher`.
- **Pre-fix UI Verification for Bugfix**: It doesn't apply.
- **Post-fix UI Verification for Bugfix**: It doesn't apply.
- **Git branch/commit for bugfix**: It doesn't apply.
- **Running UI tests**: check `GET http://localhost:64921/Chats`; if Portal is not running, raise the `docker compose -f Util/docker-compose.yml up --build -d` stack, wait for `/Chats`, run the dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettingsZ --filter "FullyQualifiedName~FB 071"|FullyQualifiedName~QuickSetup" then stop the compose stack if it was raised for the test only. New/modified Playwright tests must run the browser through a common ‘ZPortal.UiTests/UiBrowserLauncher.cs’.
- **Testing `.env.example`**: verify `Portal/.env.example` and `Util/.env.portal.example` contain `QuickSetupAgent__Model=gpt-oss:120b-cloud` as a non-secret testing override, and no new Quick Setup API key/base URL secret placeholders are added.
- **Database checks**: Visual Studio MSBuild/SSDT build for `Database.sqlproj` or full solution; schema compare/sync plan showing only additive quick setup transcript objects; post-sync insert/select for raw conversation messages and artifact references; confirm environment-specific SQL users/logins/server principals/role memberships are absent.
- **Feature Backlog closeout**: after successful implementation and verification update only item `FB-071` in `docs/Feature-Backlog.md` from `[ ]` to `[x]` and include this change in final commit; if blocked, keep `[ ]` and report blocker.

## Assumptions

- `Quick Setup` is an authenticated Portal page, not a replacement for the public ChatWebApp.
- Existing saved templates means active `SystemPromptTemplates` only; owner-scoped `UserPromptTemplates` are intentionally excluded from Quick Setup selection and examples.
- A selected saved template provides the system prompt body; title/opening/completion can be generated or defaulted from template metadata because the user explicitly should not receive more template-content questions after selection.
- All Quick Setup flows require user confirmation of a concise generated setup summary before artifact creation, including selected System Templates and custom-description flows.
- Calendar intent should require clear scheduling/booking/event language in the selected template or user dialog; ambiguous generic "follow up later" language alone should not force calendar creation.
- Calendar default parameters follow current Calendars create defaults and can be changed later in `Calendars`.
- Default link uses the same default server/base URL and random identifier behavior as the existing Links tab.
- Persisted quick setup transcripts intentionally retain raw user/assistant text, including possible PII, indefinitely for internal product analysis. This is distinct from logs/metrics, which remain sanitized.
- UI dialog reset on page leave is a product behavior; it does not delete persisted analysis records.
