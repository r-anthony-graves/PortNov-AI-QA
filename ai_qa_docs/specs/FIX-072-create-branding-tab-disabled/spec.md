# Bugfix specification: FIX-072 Create branding tab disabled

**Feature Branch**: `FIX-072-create-branding-tab-disabled`
**Created.**: 2026-07-22
**Status**: Draft
**Input description**: “In Create chat template now all tabs are disabled before saving the first one, but Branding is somehow enabled; you need to do as with others.”

## Purpose and boundaries

- **Purpose of the user script**: On `Chat Templates -> Create`, all additional tabs, including `Branding`, are not available until the template is first saved.
- **Outside the region**: Changing branding capability/paywall behavior for saved templates, logo loading, color fields, reset branding, routes/controllers, Database schema, localization resources, frontend pipeline.
- **User roles affected**: An authorized Portal user creating a new chat template.
- **BRD compliance**: `docs/Product.Name-BRD.md`, self-service setup chat templates.
- **backlog correspondence**: `docs/Feature-Backlog.md`: `ZFB-065: Branding client chat`; historical tab guard `FIX-054`.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md` item `FIX-072`, status open to pre/post trace, focused tests, build and final commit.
- **Git workflow**: dedicated branch `FIX-072-create-branding-tab-disabled` is created prior to changing Bug Backlog/spec/tests/production- code; final commit is mandatory, expected `fix(FIX-072): create branding tab disabled` message.

## Current defect

- **Observable behavior**: On `/Chats/Create`, the Links, Notifications, Events, Calendars and Webhooks tabs have a disabled state until the first save, but `Branding` remains enabled and clickable.
- **Expected behaviour**: `Branding` on unsaved Create page has the same disabled class, `aria-disabled=true` and `data-chat-template-tab-disabled=true`; click and `?tab=branding` do not open tab until saved.
- **Reproducibility**: Open `/Chats/Create` by an authorized user and press `Branding`.
- **Influence on the user/business**: The user can get into settings tab tied to template id, which does not yet exist; this violates the single guard editor flow.
- **Probable area of failure**: `Portal/Views/Chats/_EditorTabs.cshtml` applies ZZXPH1ZZ/disabled data attributes to all additional tabs except `Branding`.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-072-create-branding-tab-disabled.cs`, filter `FullyQualifiedName~FIX_072_create_branding_tab_disabled`, expected fail before production fix on the absence of disabled attributes/class at Branding tab.

## UI, navigation and coordination

- **Pages affected**: `/Chats/Create`, `/Chats/Create?tab=branding`; adjacent `/Chats/Edit/{id}?tab=branding`.
- **Shapes affected**: Create chat template editor tabs; branding form remains unchanged.
- **UI alternatives that require harmonization**: No; the owner explicitly demanded to make Branding disabled like the other tabs.
- **Decision chosen**: reuse existing additional-tab disabled contract from `_EditorTabs.cshtml` and `_EditorScripts.cshtml` for `Branding`.
- **UILib reference examples**: existing tab shell remains the project-specific editor pattern; no new UI controls.
- **Portal UI Conventions**: no modal/confirmation/notification changes.

## User scenarios and verification

### User History 1 - Branding not available until saved (Priority: P1)

The user opens the chat template creation and sees that `Branding` is disabled just like other additional tabs; the click or `?tab=branding` attempt leaves the `Template` tab active.

**Independent verification**: Playwright opens `/Chats/Create`, asserts `Branding` tab has disabled class/attributes and cannot activate, then opens `/Chats/Create?tab=branding` and confirms Template tab remains active.

**Acceptance scenarios**:

1. **Dano.** The new template has not yet been saved, ** when** the user watches tabs, **then** `Branding` is displayed disabled with `aria-disabled=true`.
2. **Dano.** The new template has not yet been saved, ** when ** the user presses `Branding`, ** then ** active tab remains `Template`.
3. **Dano.** The user opens `/Chats/Create?tab=branding`, ** when** page loads, **then** active tab remains `Template` and URL normalizes to `?tab=template`.
4. **Dano.** saved template edit page, ** when** the user opens `?tab=branding`, **then** `Branding` remains available as specified by `FB-065`.

## Requirements

- **FR-001**: `Branding` tab on unsaved Create page MUST use the same disabled class and data attributes as other additional tabs.
- **FR-002**: Existing disabled-tab click/query-string guard MUST block `Branding` before saving.
- **FR-003**: `Branding` tab on saved Edit page MUST remain enabled and continue to use existing branding form/save behavior.
- **FR-004**: Branding capability-disabled banner/controls for saved templates MUST remain unchanged.
- **FR-005**: Fix MUST NOT change Database schema, routes/controllers, localization resources or frontend dependencies.

## Criteria for success

- **SC-001**: Pre-fix UI trace reproduces enabled Branding tab on `/Chats/Create`.
- **SC-002**: Post-fix UI trace passes and proves Branding is disabled before save and available after save.
- **SC-003**: Relevant tab/branding tests and `dotnet build Portal/Portal.csproj --no-restore` pass; no Database/env-template changes.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore --output TestResults/FIX-072-build/out`.
- **Backend checks**: `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter "FB065"|ChatTemplate|FIX054"`.
- **UI checks**: new `Portal.UiTests/FIX-072-create-branding-tab-disabled.cs`; adjacent `FIX-054` tab guard and `FB-065` branding UI tests where feasible.
- **Pre-fix UI Verification for Bugfix**: run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_072_create_branding_tab_disabled`; expected fail before Razor fix.
- **Post-fix UI Verification for Bugfix**: same filter must pass after fix.
- **Git branch/commit for bugfix**: final commit on `FIX-072-create-branding-tab-disabled`, message `fix(FIX-072): create branding tab disabled`.

## Assumptions

- Means `ChatTemplateEditorViewModel.Id` is null/empty on Create.
- Saved template `Branding` visibility from `FB-065` remains correct even when plan capability disables controls inside the tab.
