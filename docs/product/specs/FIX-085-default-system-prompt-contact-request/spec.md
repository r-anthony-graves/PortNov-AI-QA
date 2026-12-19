# bugfix specification: FIX-085 Default System Prompt from Contact request

**Feature Branch**: `FIX-085-default-system-prompt-contact-request`
**Created.**: 2026-07-26
**Status**: Draft
**Input description**: "System Prompt is the same one that is currently saved in General - Contact Request"

## Purpose and boundaries

- **Purpose of the user script**: The user creating the new chat template immediately receives System Prompt with the same text as the current `General - Contact request` system template.
- **Outside the region**: change catalog selector behavior, user template CRUD, save/validation flow, prompt template schema/seed content, runtime AI orchestration, inline help, onboarding, tabs, env configuration
- **User roles affected**: Authorized user of Portal.
- **BRD compliance**: `docs/Product.Name-BRD.md`, setting up AI chat and prompt-based intake for MVP.
- **backlog correspondence**: `docs/Feature-Backlog.md` items `FB-005`, `FB-059`, `FB-060`; bugfix tracked as `FIX-085`.
- **Backlog closeout**: not applicable to backlog feature
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md` item `FIX-085`, status open until pre/post UI trace and checks complete.
- **Git workflow**: dedicated branch `FIX-085-default-system-prompt-contact-request` created before backlog/spec/tests/production changes; final commit `fix(FIX-085): default system prompt contact request` is required.
- **MVP/US market/out-of-scope check**: in-scope MVP prompt setup polish; no market-specific regulated behavior change.

## Current defect

- **Observable behavior**: `ChatsController.Create` initializes `SystemPrompt` from `ChatTemplateDefaults.SystemPrompt`, whose hardcoded text differs from the seeded system template `General - Contact request`.
- **Expected behaviour**: `Chat Templates -> Create` opens with `SystemPrompt` equal to the current `General - Contact request` template body from `Database/Scripts/SeedSystemPromptTemplates.sql`.
- **Reproducibility**: always on the create page when the user is allowed to create a chat template.
- **Influence on the user/business**: first-time templates start from a different intake script than the canonical general contact request prompt in the System Templates catalog.
- **Probable area of failure**: `Portal/Services/Chats/ChatTemplateDefaults.cs` and tests that assert default prompt content.
- **Pre-fix UI evidence**: add `Portal.UiTests/FIX-085-default-system-prompt-contact-request.cs`; filter `FullyQualifiedName~FIX_085_default_system_prompt_contact_request`; expected fail because create page textarea still contains the older hardcoded default.

## UI, navigation and coordination

- **Pages affected**: `Chat Templates -> Create`.
- **Shapes affected**: Chat Template editor form, `System Prompt` field default value only.
- **Affected tables/lists**: Nope.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: Owner requested exact source prompt.
- **Selected and agreed decision**: set the default prompt constant to the same body currently seeded as `General - Contact request`.
- **UILib reference examples**: no new UI pattern; existing editor pattern from `UILib/form_markdown.html` remains unchanged.
- **Component style**: existing Razor/Bootstrap Markdown editor and INSPINIA layout are reused without visual changes.
- **Portal UI Conventions**: no tabs/confirmation/notification changes.

## User scenarios and verification

### User history 1 - Contact request default prompt (Priority: P1)

Chat template and sees the general contact request prompt prefilled in System Prompt.

**Why is this a priority?**: This is the only requested behavior change.

**Independent verification**: open `/Chats/Create` as a user allowed to create templates and assert `textarea[name='SystemPrompt']` equals the `General - Contact request` body.

**Acceptance scenarios**:

1. **Dano.** Authorized Portal user has created quota, ** when** user opens `/Chats/Create`, **then** System Prompt equals the current `General - Contact request` body.
2. **Dano.** user edits the prefilled System Prompt before saving, ** when ** template is saved, ** then ** Portal persists the edited prompt, not a template id or hidden catalog selection.

### Border cases

- Create page quota-blocked state must remain unchanged.
- Catalog lookup failures must not prevent the hardcoded default prompt from rendering.
- Existing system template selector and user templates list must remain optional UI helpers, not implicit persistence of the selected default.

## Requirements

### Functional requirements

- **FR-001**: Portal MUST set `ChatTemplateDefaults.SystemPrompt` to the exact body of the seeded `General - Contact request` system template.
- **FR-002**: `Chat Templates -> Create` MUST prefill `SystemPrompt` with this default before any manual user edits.
- **FR-003**: Create/Edit POST flows MUST continue to persist the final user-edited prompt string.
- **FR-004**: System Templates catalog seed, selector ordering and user template behavior MUST remain unchanged.

### Authorization and security

- **AUTH-001**: no new roles/policies; create page remains authenticated and owner-scoped through existing controller flow.
- **AUTH-002**: no new POST/state-changing action.
- **AUTH-003**: no Identity API changes.

### Data and models

- **Substances**: existing `ChatTemplate` and `SystemPromptTemplate`.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: default prompt is code constant; system catalog body remains seeded SQL data.
- **Business settings/tariffs/limits**: no quota behavior change.
- **File configuration**: Nope.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **SQL security bindings: not applicable.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: No need.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: It doesn't apply.
- **Checking plan after schema sync**: It doesn't apply.

## Observations and errors

- **Logated events**: existing create/update logs remain sufficient; prompt body is not added to logs.
- **Runtime service debug panel**: not used.
- **User errors**: no new user-facing errors.
- **Developer/operational errors**: focused tests verify default/seed alignment.

## Criteria for success

- **SC-001**: Create page System Prompt equals the `General - Contact request` body.
- **SC-002**: Focused UI test fails pre-fix and passes post-fix.
- **SC-003**: Focused backend tests and Portal build pass; no Database schema/env changes are introduced.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore`.
- **Backend checks**: `Portal.Tests` focused tests for `ChatTemplateDefaults` and system prompt template seed alignment.
- **UI checks**: `Portal.UiTests/FIX-085-default-system-prompt-contact-request.cs`, desktop viewport via `UiBrowserLauncher`.
- **Pre-fix UI Verification for Bugfix**: run focused FIX-085 UI test before production code changes; expected fail on old default prompt.
- **Post-fix UI Verification for Bugfix**: rerun same focused UI test after fix and record pass in `quickstart.md`.
- **Git branch/commit for bugfix**: branch `FIX-085-default-system-prompt-contact-request`; final commit `fix(FIX-085): default system prompt contact request`.
- **Launching UI tests**: check `http://localhost:64921/Chats`; if needed run `docker compose -f Util/docker-compose.yml up --build -d`; then `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_085_default_system_prompt_contact_request`.
- **Testing `.env.example`**: It doesn't apply.
- **Database checks**: no schema change; diff scan only.
- **Feature Backlog Closeout: Not applicable.

## Assumptions

- The owner's `General - Contact request` refers to `Domain = General`, `Description = Contact request` in `Database/Scripts/SeedSystemPromptTemplates.sql`.
- The default should be literal current body text, not a runtime database lookup, to keep create page available even if the catalog temporarily fails to load.
