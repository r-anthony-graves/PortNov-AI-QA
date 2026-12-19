# FIX-027 Chat Template Save Silent Failure

**Feature Branch**: `FIX-027-chat-template-save-silent-failure`  
**Created.**: 2026-05-27  
**Status**: Complete  
**Input description**: The chat template is no longer saved, there are no error messages in the interface; the POST /Chats/Create log returns ViewResult Create HTTP 200.

## Purpose and boundaries

- **Purpose of the user script**: The authorized user must save the valid chat template from `/Chats/Create` and `/Chats/Edit` without silent failure from unrelated tab view models.
- **Outside the region**: Changing Webhooks/Events functionality, new navigation, new UI framework, DB schema changes, changing tariffs/capabilities.
- **User roles affected**: Authorized owner of the Portal account.
- **BRD compliance**: `docs/Product.Name-BRD.md`, scenarios for setting up AI chat and creating chat links/templates.
- **backlog correspondence**: `docs/Feature-Backlog.md`: `ZFB-005: Configure chat template; indirectly ZZXPH1ZZ/ZZXPH2ZZ because their tabs render in editor shell.
- **Backlog closeout**: Not applicable to bugfix.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md` item `FIX-027`, status open, source of report - project owner and container log; associated `FB-005`.
- **Git workflow**: dedicated branch `FIX-027-chat-template-save-silent-failure` created prior to the change of Bug Backlog/spec/tests/production- code; final commit mandatory, expected message `fix(FIX-027): chat template save silent failure`.
- **MVP/US market/out-of-scope check**: It is included in MVP as a blocker for the basic configuration of chat templates.

## Current defect * (required for bugfix/FIX-XXX) *

- **Observable behavior**: When `POST /Chats/Create`, the user remains on the Create page without visible error/notification; the container log shows the execution of `ViewResult Create` and HTTP 200 instead of saving.
- **Expected behaviour**: The valid template is stored in `ChatTemplates`, then redirected to `/Chats/Edit/{id}` with standard Portal notification `Chat template saved.`.
- **Reproducibility**: Reproduced for valid template settings after server-side tab view models with nested required input model.
- **Influence on the user/business**: a blocker to create new AI chat templates; the user does not understand the reason because the error is not visible in the active form.
- **Probable area of failure**: MVC validation for `ChatTemplateEditorViewModel` recursively validates presentation-only tabs (`LinksTab`, `ClientNotificationTemplatesTab`, `EventsTab`, `WebhooksTab`), including empty `WebhooksTab.EndpointInput.DisplayName/EndpointUrl`.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-027-chat-template-save-silent-failure.cs`, filter `FullyQualifiedName~FIX_027_chat_template_save_silent_failure`; before correction, the test must fix the absence of redirect on `/Chats/Edit/` after valid submit.

## UI, navigation and coordination * (required for UI changes) *

- **Pages affected**: `/Chats/Create`, `/Chats/Edit/{id}`.
- **Shapes affected**: Template settings form in tab `Template`.
- **Affected tables/lists**: Nope.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: The patch does not change layout or visible controls.
- **Selected and agreed decision**: Save the current tabbed editor UI, fix server-side validation boundary.
- **UILib reference examples**: `UILib/form_basic.html`, `UILib/tabs.html`, `UILib/notifications.html`; existing Portal patterns are retained.
- **Component style**: `_EditorTabs`, `_Editor`, Bootstrap/INSPINIA `ibox`, Font Awesome save icon remain.
- **Portal UI Conventions**: standard redirect-after-POST notification via `TempData["StatusMessage"]`; tabs pattern remains in ZZXPH1ZZ/ZZXPH2ZZ.

## User scripts and check *(required)*

### User history 1 - Valid template is saved (Priority: P1)

The authorized user fills in the mandatory fields of the new template and clicks Save.

**Why is this a priority?**: Chat template is the basic entry point for a product.

**Independent verification**: open `/Chats/Create`, fill in `Title`, `SystemPrompt`, `OpeningMessage` for bot-initiated template, press Save, check redirect on `/Chats/Edit/{id}` and the presence of a string in `ChatTemplates`.

**Acceptance scenarios**:

1. **Dano.** The valid form Create, ** when** the user clicks Save, **then** the template is saved and the user lands on Edit.
2. **Dano.** The editor page contains Links/Events/Webhooks tabs, ** when ** Template tab is saved, ** then ** empty forms of other tabs are not involved in validation of this operation.

### Border cases

- Bot-initiated template without `OpeningMessage` must still show field-level validation on `OpeningMessage`.
- `Title` and `SystemPrompt` remain mandatory and trim.
- Webhook endpoint form must still require `DisplayName` and `EndpointUrl` when POST on `SaveWebhookEndpoint`.
- The Edit existing template must use the same validation boundary.

## Requirements * (required)*

### Functional requirements

- **FR-001**: Template ZZXPH0Z validation MUST take into account template settings and class-level rule fields for bot opening message.
- **FR-002**: Presentation-only tab view models inside `ChatTemplateEditorViewModel` MUST NOT block template save.
- **FR-003**: Webhook endpoint POST MUST keep its own validation for endpoint fields.
- **FR-004**: If successful, the system MUST leave the existing redirect/notification contract.

### Authorization and security

- **AUTH-001**: `/Chats/Create` and `/Chats/Edit/{id}` remain available only to authorized users.
- **AUTH-002: POST actions retain antiforgery validation.
- **AUTH-003**: Ownership check for Edit/Delete is unchanged.

### Data and models

- **Substances**: existing `ChatTemplate` and editor view models.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: MS SQL via EF Core.
- **Business settings/tariffs/limits**: No change.
- **File configuration**: No new env/config variables.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: No need.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: No need.
- **Checking plan after schema sync**: It doesn't apply.

## Observations and errors

- **Logated events**: existing `Chat template created/updated` logs must reappear for successful save.
- **Runtime service debug panel**: not required.
- **User errors**: field-level validation for real template fields remains visible; unrelated tab validation should not create invisible errors.
- **Developer/operational errors**: The backend regression is the MVC object validation boundary.

## Success criteria * (required)*

### Measurable results

- **SC-001**: Pre-fix UI test drops on no redirect on `/Chats/Edit/`.
- **SC-002**: Post-fix UI test passes and finds stored `ChatTemplates.Title`.
- **SC-003: Backend validation test passes and confirms that nested tabs are not validated in template editor model.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore -v minimal`.
- **Backend checks**: `dotnet test Portal.Tests/Portal.Tests.csproj --filter' ChatTemplate|FIX027" -p:StaticWebAssetsEnabled=false`.
- **UI checks**: `Portal.UiTests/FIX-027-chat-template-save-silent-failure.cs`, desktop Create flow through shared `UiBrowserLauncher`.
- **Pre-fix UI Verification for Bugfix**: run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FIX_027_chat_template_save_silent_failure"` before production-code changes; expected fail/diagnostic.
- **Post-fix UI Verification for Bugfix**: the same filter must pass after correction; evidence write in `quickstart.md`.
- **Git branch/commit for bugfix**: The work is performed in `FIX-027-chat-template-save-silent-failure`; the final commit is `fix(FIX-027): chat template save silent failure`.
- **Launching UI tests**: standard order from `AGENTS.md`: check `http://localhost:64921/Chats`, if necessary raise `docker compose -f Util/docker-compose.yml up --build -d`, then UI filter, stop compose if it was raised only for the test.
- **Testing `.env.example`**: It doesn't apply.
- **Database checks**: schema diff is not expected.
- **Feature Backlog Closeout: Not applicable to bugfix.

## Assumptions

- The user log corresponds to the invalid `ModelState` prior to saving because action returned Create view without insert.
- Webhooks tab remains a separate form/action pair, so its endpoint input validation should not be executed at template save.
