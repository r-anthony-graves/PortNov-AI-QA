# Gold event email capability fallback

**Feature Branch**: `FIX-010-gold-event-email-capability`
**Created.**: 2026-05-17
**Status**: Closed
**Input description**: For the artem.oganesyan@Zgmail.com account with the Gold plan connected, the system writes: Email event notifications are not available on the current plan.

## Purpose and boundaries

- **Purpose of the user script**: The user on the Gold plan can configure email notifications in the `Events` chat template tab, even if the existing database has not yet received the new `PlanCapabilities.EventEmailNotifications` string from the post-deploy seed FB-012.
- **Outside the region**: New rates, billing flow, webhook delivery FB-013, change of UI / copyright, change of Database schema.
- **User roles affected**: Authorized owner of chat template.
- **BRD compliance**: `docs/Product.Name-BRD.md`, tariff differentiation and chat templates management in Portal.
- **backlog correspondence**: `docs/Feature-Backlog.md`, `ZFB-012: Email Notifications for Chat Template Events'.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md`, item `FIX-010`, closed status after pre/post verification, source of the report is the Gold account user verification.
- **Git workflow**: Dedicated branch `FIX-010-gold-event-email-capability` is created prior to changing Bug Backlog/spec/tests/production- code; final commit is mandatory in this branch.
- **MVP/US market/out-of-scope check**: The fix is included in the MVP as an access blocker to the already implemented paid-plan capability FB-012.

## Current defect

- **Observable behavior**: For Gold account, the `Events` tab shows `Email event notifications are not available on the current plan.` and blocks controls.
- **Expected behavior**: Gold plan allows FB-012 email event notifications. If the ability line is missing inThe system uses a secure baseline fallback for known plans: `Free=false`, `Basic=true`, `Gold=true`. IfThe ability string exists, its `IsEnabled` remains the source of truth.
- **Reproducibility**: Played on the database, where the user is assigned to `Plans.Code = Gold`, but for Gold is not yet active `PlanCapabilities.CapabilityKey = EventEmailNotifications`.
- **Influence on the user/business**: The Paid-plan user cannot enable the new FB-012 function.
- **Probable area of failure**: `Portal/Services/EventNotifications/EventNotificationSettingsService.cs` and `EventNotificationDispatcher.cs`, where capacity lookup requires an existing string `PlanCapabilities`.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-010-gold-event-email-capability.cs`, filter `FullyQualifiedName~FIX_010_gold_event_email_capability`; before correction, the test should fall because the seeded Gold user without the capability row sees the disabled message.

## UI, navigation and coordination

- **Pages affected**: `Chats/Edit/{id}?tab=events`.
- **Shapes affected**: Existing Events settings form.
- **Affected tables/lists**: Existing event catalog table in Events tab.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: No; the UI remains the same.
- **Selected and agreed decision**: Fix the backend capability decision so that the existing UI is unlocked for Gold.
- **Component style**: Existing tabs/ibox/Bootstrap is retained.
- **Portal UI Conventions**: Existing `Events` tab and notification stack are retained; no new UI patterns are available.

## User scenarios and verification

### User Story 1 - Gold account opens Events tab (Priority: P1)

The owner of the chat template with the Gold plan opens the `Events` tab and can enable email event notification.

**Why is this a priority?**: This is a direct paid-plan blocker for FB-012.

**Independent verification**: UI test creates a user with Gold assignment, temporarily deletes FB-012 capability row for Gold, opens `Chats/Edit/{id}?tab=events` and checks that there is no disabled message and save button enabled.

**Acceptance scenarios**:

1. **Dano.** The user is assigned to Gold and active capability row is missing, ** when** he opens the Events tab, **then** email event controls are available.
2. **Dano.** The user is assigned to a Free and Active Capacity Row is not available, **When** backend checks capability, **then** email event controls remain unavailable.
3. **Dano.** For Gold there is an explicit active capability row `IsEnabled = false`, ** when** backend checks capability, **then** an explicit shutdown retains priority over fallback.

### Border cases

- Existing `PlanCapabilities.EventEmailNotifications` with `IsEnabled=true/false` must remain the source of truth.
- Fallback applies only to known baseline plan codes `Free`, `Basic`, `Gold`.
- Dispatcher must use the same capability decision as Events tab/settings save.
- Logs should not disclose the user’s email.

## Requirements

### Functional requirements

- **FR-001**: The system MUST allow FB-012 for `Plans.Code = Gold` if an active `EventEmailNotifications` capability row is not available.
- **FR-002**: The system MUST allow FB-012 for `Plans.Code = Basic` if an active `EventEmailNotifications` capability row is not available.
- **FR-003**: The system MUST prohibit FB-012 for `Plans.Code = Free` if the active `EventEmailNotifications` capability row is not available.
- **FR-004**: If an active capacity row exists, the system MUST use its `IsEnabled` value without fallingback override.
- **FR-005**: Events tab/settings save and runtime dispatcher MUST use a single capability lookup solution.

### Authorization and security

- **AUTH-001**: Owner-scope checks in `ChatsController` and event services do not change.
- **AUTH-002**: State-changing POST actions remain antiforgery protected.
- **AUTH-003: The test user is created via Identity model/password hasher only in UI test seed.

### Data and models

- **Substances**: Existing `Plans`, `PlanCapabilities`, `UserPlanAssignments`.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: MS SQL/EF Core existing settings tables.
- **Business settings/tariffs/limits**: Runtime fallback for known baseline plan codes with missing capability string.
- **File configuration**: No new variables.

### Database and Database Project

- **Affected Database Project Objects**: No new facilities.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: Not required for code; post-deploy seed FB-012 is still the recommended way to fill in `PlanCapabilities`.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: Not applicable to FIX-010.
- **Checking plan after schema sync**: Check that Gold has an active `EventEmailNotifications = true` after the usual Database seed/sync, but runtime works without this string.

## Observations and errors

- **Logated events**: You can log plan code and capability key without user ZZXPH0Z
- **User errors**: Existing disabled message remains for Free/unknown/explicit disabled plans.
- **Developer/operational errors**: Backend/UI tests detect missing capability row regression.

## Criteria for success

- **SC-001**: Pre-fix UI test captures the current failure for Gold without `EventEmailNotifications` row.
- **SC-002**: Post-fix UI test passes and Events controls are available for Gold.
- **SC-003: Backend tests cover missing-row fallback and explicit disabled override.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj`.
- **Backend checks**: `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB012"|FIX010"`.
- **UI checks**: `Portal.UiTests/FIX-010-gold-event-email-capability.cs`, desktop Events tab scenario.
- **Pre-fix UI Verification for Bugfix**: Run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_010_gold_event_email_capability` before production fix; wait fail.
- **Post-fix UI Verification for Bugfix**: Repeat the same filter after fix; wait for pass.
- **Git branch/commit for bugfix**: After checks commit `fix(FIX-010): gold-event-email-capability`.
- **Launching UI tests**: According to the project standard: readiness `GET http://localhost:64921/Chats`, if necessary `docker compose -f Util/docker-compose.yml up --build -d`, then `dotnet test ... --filter FullyQualifiedName~FIX_010_gold_event_email_capability`, then stop compose if workflow has raised it.
- **Testing `.env.example`**: Not applicable.
- **Database checks**: Schema changes are not available; check/document the recommended seed row for Gold.

## Assumptions

- `Gold` and `Basic` are canonical baseline paid plan codes from `SeedSettings.sql`.
- Missing capability row means legacy/unsynced DB, not intentional shutdown; intentional shutdown means active row `IsEnabled=false`.
- The UI test can temporarily remove and restore the Gold capability row around the script.
