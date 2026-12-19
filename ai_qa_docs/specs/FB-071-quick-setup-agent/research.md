# Research: Quick Setup agent

## UI/navigation and ChatWebApp-like panel

**Decision**: Implement `Quick Setup` as a standalone authenticated `Portal` MVC page using `_Layout`, `_Navigation`, `_TopNavbar`, `wrapper wrapper-content` and one `ibox` containing a fixed-height chat panel. Adapt visual rules from `ChatWebApp/Pages/Link.cshtml` and `ChatWebApp/wwwroot/css/chat.css`: header, transcript, assistant/user bubbles, timestamps/labels, bottom composer. Omit all attachment form/input/button markup.

**Rationale**: The owner explicitly requested a sidebar item after `Dashboard`, fixed height, ChatWebApp-like styling and no attachments. `UILib/layouts.html` supports the sidebar layout; `UILib/chat_view.html` supports chat transcript/panel structure; `UILib/form_basic.html` and `UILib/form_wizard.html` support single-field and wizard-like progression; `UILib/notifications.html` plus `docs/Portal-UI-Conventions.md` define notification behavior.

**Alternatives considered**: Embedding in `Chat Templates` as a tab was rejected by spec. A modal/drawer was not chosen because page leave must reset visible dialog state and the owner asked for a left-menu section.

## System Templates as the only saved-template source

**Decision**: Load saved template options via `ISystemPromptTemplateCatalogService.GetActiveOptionsAsync()` and exclude `IUserPromptTemplateService`/`UserPromptTemplates` from Quick Setup selection and agent context.

**Rationale**: Clarification requires only active System Templates. Existing service already orders active `SystemPromptTemplates` by `DisplayOrder`, `Domain`, `Description` and provides body/label for UI and examples.

**Alternatives considered**: Showing user templates or combining system/user examples would contradict the accepted clarification and increase prompt privacy scope.

## Selected System Template flow

**Decision**: Treat template selection as deterministic setup input: copy selected System Template body into the draft `SystemPrompt`, derive title/opening/completion from template metadata/defaults, detect calendar intent from body/metadata, then show concise setup summary and require confirmation before artifacts.

**Rationale**: This honors "no further template-content questions" while preserving universal confirmation before artifact creation. It also avoids an unnecessary LiteLLM call for the fastest path.

**Alternatives considered**: Using LLM to rewrite selected templates was rejected because it can mutate curated system content and reintroduce template-content questions. Auto-creating artifacts on selection was rejected by clarification Option C.

## Custom-description generation

**Decision**: Use a dedicated `QuickSetupAgentClient` and `QuickSetupPromptBuilder` that send the full Quick Setup dialog plus active System Template examples to the existing LiteLLM-compatible `/v1/chat/completions` API. The response must be strict JSON parsed by `QuickSetupAgentResponseParser`.

**Rationale**: Existing `ILiteLlmStreamingClient` is optimized for runtime ChatWebApp streaming and uses the general model resolver. Quick Setup needs a model override, structured wizard state and non-streaming JSON response that can be validated before persisting artifacts.

**Alternatives considered**: Reusing `ILiteLlmStreamingClient` directly would ignore `QuickSetupAgent__Model` unless DI is split and would require reconstructing JSON from streamed chunks. Hand-rolling templates without inference would not satisfy custom natural-language setup.

## Generated prompt shape

**Decision**: Generated `SystemPrompt` must use the current simple prompt form with `### Dialog instructions ###` and `### Extraction rules ###`, compatible with `ChatPromptSectionParser`, `ChatPromptBuilder`, `ChatRuntimePromptContractBuilder` and `PromptFlowGateService`.

**Rationale**: Existing runtime tests and services rely on these markers for simple prompt orchestration and structured extraction. The spec explicitly forbids legacy advanced required-field builder/conditional branching.

**Alternatives considered**: Reintroducing advanced field-builder metadata would violate the MVP scope and completed FB-028 simplification.

## Inference configuration

**Decision**: Add `QuickSetupAgent__Model` to environment examples and implement `QuickSetupAgentSettingsResolver` that reads existing `LiteLlm__BaseUrl` and `LiteLlm__ApiKey`, uses `QuickSetupAgent__Model` when present, and falls back to existing `LiteLlm__Model` for non-test environments.

**Rationale**: The user requested `QuickSetupAgent__Model=gpt-oss:120b-cloud` for testing while host/key stay current. Model name is bootstrap runtime config like existing LiteLLM settings and not a secret.

**Alternatives considered**: Adding a new Quick Setup base URL/API key was rejected by spec. Hard failing when model override is missing was rejected because spec requires safe documented fallback.

## Calendar intent and calendar name flow

**Decision**: Calendar intent is true only for clear appointment/booking/scheduling/event/availability/reservation language from selected System Template body or custom draft. When true, the assistant asks in English only for `Calendar name`, validates via existing Calendar settings validation, then shows setup summary confirmation before creation.

**Rationale**: This aligns with current calendar functionality while keeping Quick Setup simple. `CalendarSettingsService.BuildCreateModel()` provides defaults and validation; `ChatTemplateCalendarSettingsService.SaveAsync()` provides existing assignment behavior and requires event title.

**Alternatives considered**: Asking for timezone, availability window, event title or booking rules was rejected because the spec says the user should only provide calendar name and later edit parameters in `Calendars`.

## Artifact finalization and transaction behavior

**Decision**: Finalization happens only after explicit in-chat confirmation and is idempotent per conversation. It uses existing artifact services in one transaction where possible: quota-safe template creation, default link-message templates, optional Calendar creation with defaults, optional `ChatTemplateCalendarSetting`, and one default random reusable active Chat Link. If any required step fails, the transaction rolls back, the conversation is marked `Failed`/`Blocked`, and no completed link is shown.

**Rationale**: This prevents orphan Quick Setup output and guarantees that "successful" means template/calendar/link references are coherent. Existing services should be made transaction-aware if needed rather than duplicating their business rules.

**Alternatives considered**: Sequential independent commits would be simpler but could leave partial artifacts after link/calendar failure. Duplicating Chat Template/Link/Calendar persistence in Quick Setup was rejected because the spec requires one mechanism with the main UI.

## Conversation persistence and reset

**Decision**: On every fresh `GET /QuickSetup`, abandon previous non-terminal Quick Setup conversations for the same owner and create a new visible conversation with the initial assistant message and current System Template list. Persist every accepted user and assistant message body raw, plus metadata/status/artifact ids, indefinitely.

**Rationale**: GET-based reset is deterministic and testable; it does not rely on unreliable browser unload events. Persisted analysis data is separate from UI state and not used for resume.

**Alternatives considered**: Session/cookie-backed resume was rejected by spec. Relying only on `beforeunload`/`sendBeacon` was rejected as insufficiently reliable.

## Security, privacy and logs

**Decision**: Quick Setup endpoints are `[Authorize]`, state-changing routes use antiforgery and owner scoping, and logs use conversation id, owner id, status, artifact ids, model name and safe failure codes only. Raw message bodies are stored in the dedicated DB transcript tables but not duplicated in Serilog, telemetry or service debug panel.

**Rationale**: The spec explicitly requires raw transcript retention without PII replacement, but the constitution still forbids accidental secret/PII leakage into logs.

**Alternatives considered**: PII masking/anonymization was rejected by accepted requirement. Exposing analysis transcripts to ordinary users is out of scope.

## Database/schema process

**Decision**: Add only `dbo.QuickSetupConversations` and `dbo.QuickSetupConversationMessages` to the `Database` project, plus matching EF Core models/DbSets/configuration. No EF migrations and no SQL users/logins/role memberships.

**Rationale**: Quick Setup transcript data is new business analysis data and must be modeled in MS SQL through the Database project. The expected diff is additive and does not require backfill.

**Alternatives considered**: Storing transcripts in JSON files, logs or browser storage was rejected because DB persistence is required and logs must not contain raw bodies.
