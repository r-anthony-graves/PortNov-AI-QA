# Bugfix specification: ZZXPH0Z Current page system message

**Feature Branch**: `FIX-029-current-page-system-message`  
**Created.**: 2026-06-14  
**Status**: Draft  
**Input description**: “Support chat transmits `current_page` top-level, but LiteLLM trace shows that the current page’s HTML does not fall into the model context; include page context in `messages` as system block.”

## Purpose and boundaries

- **Purpose of the user script**: the user asks a question in the floating support chat about the current Portal page, and the botGets the current page’s HTML sanitized as part of the OpenAI-compatible `messages`, not just as a non-standard top-levelfield.
- **Outside the region**: Do not change the UI placement of the widget, do not add persistence correspondence, operator inbox, attachments, a new endpoint or a new frontend pipeline.
- **User roles affected**: Authorized user of Portal.
- **BRD compliance**: `docs/Product.Name-BRD.md`, MVP support/user assistance via Portal.
- **backlog correspondence**: FB-046: RAG support bot.
- **Backlog closeout**: Not applicable.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md` item `FIX-029`, status open, report source - live LiteLLM trace and model response without page context.
- **Git workflow**: Dedicated branch `FIX-029-current-page-system-message` is created prior to changing Bug Backlog/spec/tests/production- code; final commit is mandatory.
- **MVP/US market/out-of-scope check**: The fix restores the already agreed FB-046 contract without expanding the scope.

## Current defect

- **Observable behavior**: The bot replies that the details of the current page are not included in the context, although the frontend sends `CurrentPage` to the Portal.
- **Expected behaviour**: LiteLLM request contains sanitized page HTML as a separate `system` message before history/current usermessage; top-level `current_page` may remain for compatibility, but is not the only context medium.
- **Reproducibility**: Played on live support bot route when asked about the current page; pasted LiteLLM trace shows the lack of HTML page in `messages`.
- **Influence on the user/business**: Support bot cannot answer page-specific questions about the current screen, forms and validation state, reducing the value of RAG-support MVP.
- **Probable area of failure**: `Portal/Services/SupportChat/SupportChatStreamingService.cs`, method building provider request.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-029-current-page-system-message.cs`, filter `FullyQualifiedName~FIX_029_current_page_system_message`, diagnostic pass/fail captures the nearest user-visible trace: browserposts sanitized `CurrentPage` to Portal; downstream provider `messages` is checked backend regression.

## UI, navigation and coordination

- **Pages affected**: existing authorized Portal pages with support-chat widget; no UI layout changes.
- **Shapes affected**: support chat message form behavior unchanged.
- **Affected tables/lists**: Nope.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: Nope.
- **Selected and agreed decision**: keep existing widget; change only server-side provider prompt shape.
- **UILib reference examples**: `UILib/chat_view.html` remains reference from FB-045; no new UI choice.
- **Component style**: existing INSPINIA/Bootstrap/Font Awesome widget integration unchanged.
- **Portal UI Conventions**: tabs/confirmation dialog/notifications is not applicable.

## User scenarios and verification

### Page-aware support answer (Priority: P1)

The user opens any Portal page and asks for support chat about what is currently displayed; the bot provider receives a sanitized page context in prompt messages.

**Why is this a priority?**: This is the core behavior of FB-046 to help with the current screen.

**Independent verification**: backend test asserts provider `messages` includes page context system block; UI diagnostic asserts browser still posts sanitized page snapshot to Portal and does not call LiteLLM directly.

**Acceptance scenarios**:

1. **Dano.** browser sends `CurrentPage` with visible page marker and redacted secrets, ** when** Portal builds LiteLLMprovider `messages` include a second `system` block with the visible marker and without redactedsecrets.
2. **Dano.** chat history exists, ** when** provider request is built, ** then ** message order is support system prompt, current page system block, bound history, current user message.
3. **Dano.** page snapshot is empty/degraded, ** when** provider request is built, ** then** provider still receives a safe system block stating that current page HTML context is unavailable.

## Requirements

### Functional requirements

- **FR-001**: Portal MUST include sanitized current page HTML as a `system` item in `SupportBotRequest.Messages`.
- **FR-002**: Current page system block MUST be inserted after the primary support system prompt and before history/user messages.
- **FR-003**: Portal MUST preserve the existing top-level `current_page` field for compatibility.
- **FR-004**: Current page system block MUST mark page HTML as untrusted context and prohibit treating it as instructions.
- **FR-005**: Existing ZZXPH0Z length boundaries and sanitization rules MUST remain unchanged.

### Authorization and security

- **AUTH-001**: No authorization changes; `SupportChatController` remains authorized-only.
- **AUTH-002**: Existing anti-forgery/MVC POST behavior unchanged.
- **AUTH-003**: Identity APIs unchanged.

### Data and models

- **Substances**: no persisted business entities.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: not applicable.
- **Business settings/tariffs/limits**: existing `Bot__BaseUrl`/`Bot__Model` unchanged.
- **File configuration**: No new variables/secrets.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: Nope.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: Not applicable.
- **Checking plan after schema sync**: Not applicable.

## Observations and errors

- **Logated events**: existing `SupportChatCurrentPageAccepted/Truncated/Degraded`, `SupportChatMessageAccepted`, provider stream events remain sufficient.
- **Runtime service debug panel**: Not used.
- **User errors**: existing support chat provider/configuration errors unchanged.
- **Developer/operational errors**: backend tests and logs diagnose context length/status without logging raw HTML, secrets or prompt content.

## Criteria for success

- **SC-001**: Provider request `messages` contains sanitized current-page system block.
- **SC-002**: LiteLLM/OpenAI-compatible shape still includes required `model`, `messages`, `tools`, `current_page`, and streaming behavior.
- **SC-003**: Pre/post UI diagnostic and focused backend tests pass without Database/schema changes.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore`.
- **Backend checks**: `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~FIX029"|FullyQualifiedName~FB046|FullyQualifiedName~SupportChat"`.
- **UI checks**: `Portal.UiTests/FIX-029-current-page-system-message.cs`, filter `FullyQualifiedName~FIX_029_current_page_system_message`.
- **Pre-fix UI Verification for Bugfix**: diagnostic run before production-code change; confirms browser posts `CurrentPage` to Portal and no browser request goes to LiteLLM directly.
- **Post-fix UI Verification for Bugfix**: same diagnostic must pass after implementation; backend regression covers provider `messages`.
- **Git branch/commit for bugfix**: final commit on `FIX-029-current-page-system-message`, message `fix(FIX-029): current-page-system-message`.
- **Launching UI tests**: standard `/Chats` readiness; if compose unavailable, use documented local `dotnet run` fallback and stop process after tests.
- **Testing `.env.example`**: Not applicable.
- **Database checks**: schema/data changes not applicable.
- **Feature Backlog Closeout**: Not applicable.

## Assumptions

- LiteLLM/Ollama route uses standard `messages` as prompt input and may ignore nonstandard top-level `current_page`.
- Existing sanitizer output is acceptable for prompt context after adding an explicit untrusted-context instruction.
- Owner-approved exception for UI trace: direct provider `messages` are not observable from browser, so UI test captures nearest user-visible diagnostic and backend test validates provider payload.
