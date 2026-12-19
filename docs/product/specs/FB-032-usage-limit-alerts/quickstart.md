# Quickstart: FB-032 Usage Visibility and Limit Notifications

## 1. Preconditions

- Branch: `FB-032-usage-limit-alerts`
- Active feature pointer: `.specify/feature.json` -> `specs/FB-032-usage-limit-alerts`
- No EF migrations: all schema changes must be in `Database`.

## 2. Build

```powershell
dotnet build Portal.sln
```

If `Database.sqlproj` requires unavailable SSDT/MSBuild tooling, record the blocker and still run applicable `Portal`/`Portal.Tests` checks.

Actual verification on 2026-05-27:

- `dotnet build Portal/Portal.csproj` - passed, 0 warnings/errors.
- `dotnet build Portal.UiTests/Portal.UiTests.csproj` - passed, 0 warnings/errors.
- `dotnet build Portal.sln` - executed, blocked in dotnet CLI by existing environment/project issues:
  - `Database.sqlproj` imports SSDT target `Microsoft.Data.Tools.Schema.SqlTasks.targets`, unavailable to dotnet CLI without Visual Studio/MSBuild SSDT tooling.
  - `ChatWebApp` and `Portal` expose the same `favicon.ico` static web asset target path in solution build.

## 3. Database Schema Checks

Expected new or changed Database objects:

- `dbo.UsageLimitDisplaySettings`
- `dbo.UsageLimitNotificationSubscriptions`
- `dbo.UsageLimitNotificationDeliveries`
- Seed rows in `Database/dbo/PostDeployment/SeedSettings.sql` for known quota/capability display settings.

Required schema verification:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~Usage|FullyQualifiedName~Quota|FullyQualifiedName~Database"
```

Actual verification on 2026-05-27:

- `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~Usage|FullyQualifiedName~Quota" -p:StaticWebAssetsEnabled=false` - passed, 76 tests.
- The broader `...~Database` filter was executed and hit an existing non-FB-032 failure in `FB013_EventWebhookSchemaTests.DatabaseProject_ContainsWebhookTablesAndSeedRows` expecting `[Channel] IN (1, 2)` while the checked SQL contains equivalent expanded `OR` constraints.
- FB-032 database coverage is included in `Portal.Tests/Usage/UsageLimitSchemaTests.cs` and passed in the `Usage|Quota` run.

Manual schema compare/sync checklist:

- Verify no existing `QuotaUsageCounters` or `QuotaUsageEvents` rows are deleted or rewritten.
- Verify display settings seed rows exist for `MonthlyMessages`, `MonthlyChatLinkSends`, `MonthlySmsMessages`, `Attachments`, `SmsSending`.
- Verify `MonthlyMessages`, `MonthlyChatLinkSends`, `MonthlySmsMessages` support threshold notifications.
- Verify `Attachments` and `SmsSending` are visible but do not support threshold notifications.
- Verify unique active subscription index on `OwnerUserId + QuotaKey`.
- Verify delivery uniqueness on `OwnerUserId + QuotaKey + ThresholdPercent + PeriodStartUtc + PeriodEndUtc`.

Remote target sync:

- Use the standard Portal Database project schema compare/sync target.
- Confirm backup/snapshot or rollback plan before sync.
- After sync, query display settings and delivery/subscription indexes.
- Remote schema compare/sync was not executed in this local implementation run; Database project files and post-deploy seed were updated for the standard sync process. No logic deletes or rewrites existing `QuotaUsageCounters`/`QuotaUsageEvents`.

## 4. Backend Tests

Add/cover:

- Usage overview reads current plan and current-period `QuotaUsageCounters`.
- Missing usage counter renders consumed `0`.
- Hidden display setting filters limit/capability from overview, form options and notification text.
- Missing display setting falls back to visible display with no threshold support.
- Capability rows render enabled/disabled and are not threshold selectable.
- Zero-limit and unlimited/null cases are not threshold selectable.
- Multi-select form creates/updates one active subscription per selected eligible quota.
- CSRF/ownership validation prevents foreign subscription disable/update.
- Confirmed account email is required for active email subscription.
- Threshold evaluator sends at most one delivery per user/quota/threshold/period.
- Duplicate/parallel evaluator calls suppress duplicate email through DB uniqueness.
- Failed or skipped email delivery updates audit and does not rollback quota usage.
- Hidden or newly ineligible quota subscriptions do not send email.

Suggested command:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~Usage|FullyQualifiedName~Quota"
```

## 5. UI Tests

Before running UI tests:

```powershell
Invoke-WebRequest -UseBasicParsing http://localhost:64921/Chats
```

If Portal is not running:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

Wait until `/Chats` responds, then run:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB032|FullyQualifiedName~UsageLimit"
```

Actual command used:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB032|FullyQualifiedName~UsageLimit"
```

Actual verification on 2026-05-27:

- `/Chats` initially refused connection, so `docker compose -f Util/docker-compose.yml up --build -d` was used.
- `/Chats` returned `200`.
- UI tests passed, 3 tests.
- The compose stack was stopped with `docker compose -f Util/docker-compose.yml down`.
- Feature-specific UI tests use `Portal.UiTests/UiBrowserLauncher.cs`; `rg -n "Chromium\\.LaunchAsync" Portal.UiTests` shows direct launches only in the shared launcher and README guidance.

If compose was started only for this test run:

```powershell
docker compose -f Util/docker-compose.yml down
```

UI scenarios:

- Sidebar contains `Usage & Limits` after `Dialog Export` with `fa-pie-chart`.
- `/Usage` shows current plan and visible quantitative rows.
- Progress widgets/table show limit, consumed, remaining, percent and current period.
- Capabilities show enabled/disabled and no consumed quota.
- Hidden rows are absent from page and threshold form.
- Form allows selecting multiple eligible limits and one threshold percent.
- Invalid threshold, no selected limits and crafted hidden/capability keys show validation errors.
- Disable subscription POST removes it from active list.
- Desktop and mobile viewports have no overlapping text/buttons.
- Portal notification stack shows success/error messages after POST redirects.

All new Playwright tests must launch browser through `Portal.UiTests/UiBrowserLauncher.cs`.

## 6. Email/Config Check

FB-032 reuses existing email sender configuration. No new `.env.example` variables are expected.

Verify:

- No real SMTP secrets are added to tracked files.
- If SMTP is absent, delivery audit records skipped/failed status and usage consume still succeeds.
- If SMTP/local email mode is configured, email content contains plan, display name, threshold, consumed/limit/percent and `/Usage` link only.

Actual verification on 2026-05-27:

- No new `.env.example`, `Portal/appsettings*.json` or `Util/docker-compose.yml` settings were added for FB-032.
- Secret scan found only pre-existing placeholder comments for FB-029 Stripe secrets in `.env.example`.
- Email content tests passed and assert no transcript or attachment content is included.

## 7. Observability Check

Verify sanitized logs for:

- Usage overview loaded/failed.
- Subscription created/updated/disabled.
- Threshold crossed.
- Email delivery sent/failed/skipped.
- Duplicate delivery suppressed.
- Hidden/ineligible subscription skipped.

Logs must not include transcripts, attachment contents, SMS recipient data, provider secrets or connection strings.

Actual verification on 2026-05-27:

- Usage services log event names and identifiers only; no transcript, attachment content, SMS recipient, provider secret or connection string values are logged.
- Delivery audit stores masked email, rendered subject preview/body preview and status/failure category only.
- `Portal/Services/Usage`, `Portal/Controllers/UsageController.cs` and `Portal/Views/Usage/Index.cshtml` do not hardcode Free/Basic/Gold plan behavior; plan-specific values remain in seed/test data.

## 8. Closeout

After implementation and successful verification:

1. Update only the `FB-032` row in `docs/Feature-Backlog.md` from `[ ]` to `[x]`.
2. Confirm `docs/Feature-Backlog.md` no longer contains open `FB-032`.
3. Commit all FB-032 changes on `FB-032-usage-limit-alerts`.

If any blocker remains, keep `FB-032` as `[ ]`, document the blocker here and in the final report, and do not describe the feature as complete.
