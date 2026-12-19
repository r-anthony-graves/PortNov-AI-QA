# Bugfix specification: FIX-069 Usage limit descriptions

**Feature Branch**: `FIX-069-usage-limit-descriptions`  
**Created.**: 2026-07-22  
**Status**: Completed  
**Input description**: On the Usage & Limits page, align the Usage & Limits section as part of the limit brief:the name of the limit and a brief explanation to it for the user on all limits; remove the repetition of the technical key in visibletext

## Purpose and boundaries

- **Purpose of the user script**: an authorized user opens `/Usage` and sees for eachsingle format: customer-facing name and short clear description without repeating technical key in small print.
- **Outside the region**: changing numerical limits, plans/tariffs, billing/checkout, quota consumption rules, ZZXPH1Z orderSemantics, threshold notification eligibility, routes, POST forms, authorization, Database schema, frontend pipeline.
- **User roles affected**: Authorized owner of the Portal account.
- **BRD compliance**: `docs/Product.Name-BRD.md`, sections on transparency of tariffs, limits and usage visibility.
- **backlog correspondence**: `docs/Feature-Backlog.md`: `ZFB-032: Usage visibility and limit notifications'; related quota foundations `FB-004`, `FB-040`; bugfix `FIX-069`.
- **Backlog closeout: not applicable to bugfix.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md` item `FIX-069`, status open to pre/post UI trace, focused backend tests, build/no-schema checks and final commit.
- **Git workflow**: dedicated branch `FIX-069-usage-limit-descriptions` is created prior to changing Bug Backlog/spec/tests/production- code; final commit is mandatory, expected `fix(FIX-069): usage limit descriptions` message.
- **MVP/US market/out-of-scope check**: The fix is included in the MVP as clarity polish for an already completed customer-facing usage page.

## Current defect

- **Observable behavior**: on `/Usage` in the `Limit` column, each line shows `DisplayName`, then the technical key is small.font. Only a part of the lines has a brief description from `UsageLimitDisplaySettings`; the rest of the capabilities/limits show the title and key without the name.user explanation.
- **Expected behaviour**: Each `Limits` line shows the name of the limit/capability and a brief explanation for the user. Technical key (`MonthlyMessages`, `ChatBranding`, etc.) is not displayed as visible helper text in the cell.
- **Reproducibility**: always for plan rows where there is no active `UsageLimitDisplaySettings.Description`, and for all rows from the current Razor markup, because `row.Key` is output unconditionally.
- **Influence on the user/business**: The page looks technical and heterogeneous; the user is less aware of what is limiting the current plan.
- **Probable area of failure**: `Portal/Views/Usage/Index.cshtml` renders `row.Key`; `UsageLimitOverviewService` and `UsageLimitMetadata` do not guarantee customer-facing fallback descriptions; `Database/dbo/PostDeployment/SeedSettings.sql` and test seed contain only the first Usage display metadata rows.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-069-usage-limit-descriptions.cs`, filter `FullyQualifiedName~FIX_069_usage_limit_descriptions`, expected fail before production fix on assertions: visible technical keys exist in cells and at least one row lacks description text.

## UI, navigation and coordination

- **Pages affected**: `/Usage` (`Usage & Limits`).
- **Shapes affected**: behavior threshold notification form unchanged.
- **Affected tables/lists**: table `Limits` only, first column content.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: Owner approved list of descriptions before implementation.
- **Selected and agreed decision**: keep existing `table table-striped` and data attributes; render `DisplayName` + `Description`, do not render technical `Key` as visible text. Use the approved descriptions:
  - `Monthly chat messages`: Messages and attachments exchanged inside open chat sessions during the current monthly period.
  - `Monthly chat-link sends`: Chat link delivery sends initiated from Portal during the current monthly period.
  - `Monthly SMS messages`: SMS messages sent from Portal during the current monthly period.
  - `Active chat templates`: Non-archived chat templates currently available for chat links and sessions.
  - `Campaign contacts`: Contacts that can be included in campaign runs under the current plan.
  - `Campaign parallel threads`: Campaign chat sessions that can run at the same time.
  - `Attachments`: Allows customers to upload files in chat sessions.
  - `SMS sending`: Allows Portal to send chat links by SMS.
  - `Chat branding`: Allows custom branding to appear in customer chat experiences.
  - `Chat history`: Allows Portal users to view saved chat sessions and transcripts.
  - `Custom link`: Allows custom chat-link slugs instead of generated random links.
  - `Dialog export`: Allows downloading chat dialog exports from Portal.
  - `Event email notifications`: Allows Portal to send email notifications for configured chat events.
  - `Event webhooks`: Allows Portal to call configured webhook endpoints for chat events.
  - `Webhook export`: Allows export data to be delivered through webhook integrations.
- **UILib reference examples**: `UILib/table_basic.html` for static striped table; `UILib/metrics.html` for existing Usage page metrics density.
- **Component style**: `_Layout`, sidebar/topbar, `wrapper-content`, `ibox`, Bootstrap table, labels and progress mini are retained.
- **Portal UI Conventions**: notifications/forms/confirmation dialogs unchanged; tabs not applicable.

## User scenarios and verification

### User History 1 - Clear Limit Descriptions (Priority: P1)

The user opens Usage & Limits and sees that each line of table `Limits` contains a title and a short explanation in human language.

**Why is this a priority?**: This is a user-visible defect and a minimum secure slice.

**Independent verification**: open `/Usage` for a plan with all known limits/capabilities and assert each row has visible description of text while technical keys are absent from cell text.

**Acceptance scenarios**:

1. **Dano.** The user is on a plan with visible quantitative limits and capabilities, ** when** he opens `/Usage`, **then** each line of `Limits` shows a customer-facing display name and description.
2. **Dano.** a line with the key `MonthlyMessages` or `ChatBranding`, ** when** the user views the first column, **then** the technical key does not output visible text, but remains in `data-quota-key` for diagnostics/tests.

### Border cases

- Existing rows with DB-backed `UsageLimitDisplaySettings.Description` should keep that data unless it is blank; fallback applies only when description is missing.
- Unknown future limit/capability keys should still render a humanized display name and a generic safe description rather than exposing a blank description.
- Threshold notification eligibility and `Notification` column remain unchanged.
- Mobile table responsiveness remains unchanged and must not create horizontal overflow.

## Requirements

### Functional requirements

- **FR-001**: `/Usage` table first column MUST render `DisplayName` and customer-facing `Description` for every visible row.
- **FR-002**: `/Usage` table first column MUST NOT render technical quota/capability keys as visible small helper text.
- **FR-003**: Known limit/capability keys MUST have approved fallback display names and descriptions if active DB display metadata is missing.
- **FR-004**: Database seed/test data MUST include approved descriptions for known Usage display settings so new/synced environments render consistent copy.
- Fix MUST NOT change limit values, consumed/remaining calculations, capability enablement, sort order, visibility filtering or threshold notification eligibility.

### Authorization and security

- **AUTH-001**: `/Usage` remains authenticated-only.
- **AUTH-002**: Existing POST actions keep antiforgery/server-side validation unchanged.
- **AUTH-003**: Identity/user operations are unchanged.

### Data and models

- **Substances**: existing `UsageOverviewViewModel`, `UsageLimitDisplaySetting`, `Plan`, `PlanLimit`, `PlanCapability`, `QuotaUsageCounter`, `UsageLimitNotificationSubscription`.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: MS SQL through existing EF Core services and `UsageLimitDisplaySettings`.
- **Business settings/tariffs/limits**: update display metadata seed copy only; no plan/limit values or capability enablement changes.
- **File configuration**: No new env/config variables.

### Database and Database Project

- **Affected Database Project Objects**: `Database/dbo/PostDeployment/SeedSettings.sql` copy rows for `UsageLimitDisplaySettings`; no table/schema changes.
- **SQL security bindings**: not applicable; SQL users/logins/server principals/role memberships not added.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: Post-deploy MERGE updates display metadata in environments where seed runs.
- **Risks of deleting/changing existing data**: low; only customer-facing copy for known active display settings is updated.
- **Remote target database for sync**: Regular post-deploy seed applies on deployment.
- **Checking plan after schema sync**: It doesn't apply.

## Observations and errors

- **Logated events**: Existing hidden-item logging remains unchanged.
- **Runtime service debug panel**: not used.
- **User errors**: existing safe error/empty states unchanged.
- **Developer/operational errors**: no new runtime diagnostics required.

## Criteria for success

### Measurable results

- **SC-001**: Playwright UI test verifies known `Usage & Limits` rows render title + description and no visible technical key in first column.
- **SC-002**: Focused backend `Portal.Tests` Usage tests verify approved fallback descriptions for DB-backed and fallback metadata.
- **SC-003**: `dotnet build Portal/Portal.csproj --no-restore` succeeds and no schema/env-template files change except approved post-deploy copy seed.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore --output TestResults/FIX-069-build/out`.
- **Backend checks**: `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter UsageLimitOverviewServiceTests`.
- **UI checks**: `Portal.UiTests/FIX-069-usage-limit-descriptions.cs`; `UILib/table_basic.html`, `UILib/metrics.html`; row copy assertions and mobile overflow check.
- **Pre-fix UI Verification for Bugfix**: before production code change, run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_069_usage_limit_descriptions`; expected fail on visible technical keys/missing descriptions.
- **Post-fix UI Verification for Bugfix**: same filter must pass after view/metadata/seed changes; result recorded in `quickstart.md`.
- **Git branch/commit for bugfix**: final commit on `FIX-069-usage-limit-descriptions`, message `fix(FIX-069): usage limit descriptions`.
- **Launching UI tests**: standard order from `AGENTS.md`: check `http://localhost:64921/Chats`, compose fallback if needed, run through shared `UiBrowserLauncher`.
- **Testing `.env.example`**: It doesn't apply.
- **Database checks**: no schema changes; confirm no `Database/dbo/Tables`/`Database.sqlproj` changes and only post-deploy copy seed changed.
- **Feature Backlog Closeout: Not applicable to bugfix.

## Assumptions

- Approved copy remains English to match current Portal UI.
- Technical keys remain useful for DOM diagnostics and are kept in `data-quota-key`.
- Unknown future keys should not block rendering; a generic fallback description is acceptable until explicit display metadata is added.
