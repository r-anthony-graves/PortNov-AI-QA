# Quickstart: FB-022 Application of quotas to chat templates

## Preconditions

- Branch: `FB-022-chat-template-quotas`.
- Feature pointer: `.specify/feature.json` -> `specs/FB-022-chat-template-quotas`.
- EF migrations are not used.
- No changes to `.env.example` are expected.

## Actual run 2026-06-02

- `dotnet build Portal.sln --no-restore -v minimal`: application projects built, then `Database.sqlproj` failed in `dotnet CLI` because SSDT target `Microsoft.Data.Tools.Schema.SqlTasks.targets` is not available in this environment.
- Fallback `dotnet build Portal/Portal.csproj --no-restore -v minimal`: passed, 0 warnings, 0 errors.
- `dotnet build Portal.UiTests/Portal.UiTests.csproj --no-restore -v minimal`: passed, 0 warnings, 0 errors.
- `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB022|QuotaDecision|QuotaConsume|UsageLimit|ChatTemplate|ChatLinkActiveChats|ChatRuntimeFreeFallback" -p:StaticWebAssetsEnabled=false --no-restore`: passed, 76/76.
- `GET http://localhost:64921/Chats`: initially not ready; `docker compose -f Util/docker-compose.yml up --build -d` started Portal and ChatWebApp; readiness then returned 200.
- `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FB_022_chat_template_quotas --no-restore`: passed, 6/6.
- `docker compose -f Util/docker-compose.yml down`: completed after UI tests.

## Build

```powershell
dotnet build Portal.sln
```

If `Database.sqlproj` tooling is not available in a local context, perform Portal build and fix the SSDT limitation:

```powershell
dotnet build Portal/Portal.csproj --no-restore -v minimal
```

## Backend Tests

Expected focused backend coverage:

- active template count uses `ChatTemplates.IsArchived = false`;
- Free/Basic/Gold limits block at 3/10/50;
- active links do not affect `ActiveChats`;
- archive decreases live count;
- missing assignment uses default active Free fallback;
- missing Free fallback blocks as configuration error;
- missing/negative `ActiveChats` limit blocks as configuration error;
- no `QuotaUsageCounters`/`QuotaUsageEvents` are written for `ActiveChats`;
- hidden display setting does not disable enforcement;
- `ActiveChats` is not threshold eligible and crafted subscription request is rejected;
- downgrade/legacy over-limit blocks only new creation;
- concurrent create attempts cannot exceed the last slot.

The recommended team:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB022|ActiveChat|UsageLimit|ChatTemplate" -p:StaticWebAssetsEnabled=false
```

## UI Tests

Add feature-specific tests in:

```text
Portal.UiTests/FB-022-chat-template-quotas.cs
```

Mandatory scenarios:

- `/Chats` shows quota summary for current plan.
- `/Chats` disables `New template` when active count reaches limit.
- `/Chats/Create` shows editable form when under limit.
- direct `/Chats/Create` shows blocked state when over limit.
- POST/create within limit redirects to `/Chats/Edit/{id}`.
- POST/create over limit does not create a template.
- archive/delete frees a slot and re-enables create.
- `/Usage` shows `ActiveChats` consumed/limit/remaining from live count.
- `/Usage` does not offer `ActiveChats` as threshold subscription option.
- desktop and mobile layouts have no overlapping text/buttons.

Standard run flow:

```powershell
$ready = $false
try {
    $response = Invoke-WebRequest -Uri http://localhost:64921/Chats -UseBasicParsing -TimeoutSec 5
    $ready = $response.StatusCode -lt 500
} catch {
    $ready = $false
}
```

If Portal is not running:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

Wait for `/Chats`, then start:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB_022_chat_template_quotas"
```

If the compose was raised for the test only:

```powershell
docker compose -f Util/docker-compose.yml down
```

All new Playwright tests must use `Portal.UiTests/UiBrowserLauncher.cs`.

## Database Checks

Schema:

- Expected schema diff: none.
- Confirm no EF migrations were added.
- Confirm no new persisted tables/columns for FB-022.

Post-deployment seed/data:

- `Database/dbo/PostDeployment/SeedSettings.sql` contains `PlanLimits.ActiveChats` for Free/Basic/Gold with values 3/10/50.
- Add or verify `UsageLimitDisplaySettings` row for `ItemType = 'Limit'`, `ItemKey = 'ActiveChats'`, `IsCustomerVisible = 1`, `SupportsThresholdNotifications = 0`.

Smoke SQL after sync:

```sql
SELECT p.Code, l.LimitKey, l.NumericValue, l.Unit
FROM dbo.PlanLimits l
JOIN dbo.Plans p ON p.Id = l.PlanId
WHERE l.LimitKey = N'ActiveChats'
ORDER BY p.SortOrder;

SELECT COUNT(*) AS ActiveTemplateCount
FROM dbo.ChatTemplates
WHERE OwnerUserId = @OwnerUserId
  AND IsArchived = 0;
```

## Manual acceptance

1. Use or seed a Free user.
2. Create one chat template.
3. Create one active link under that template.
4. Open `/Usage`.
5. Verify `ActiveChats` displays `1 / 3` and remaining `2`.
6. Create templates until Free reaches `3 / 3`.
7. Verify `/Chats` disables `New template`.
8. Open `/Chats/Create` directly and verify blocked state.
9. Archive one template and verify create becomes available again.

## Closeout

After implementation and successful inspections:

1. Update exactly `FB-022` in `docs/Feature-Backlog.md` from `[ ]` to `[x]`.
2. Confirm no open `FB-022` line remains.
3. Include spec, plan, tasks, tests, production changes and backlog closeout in the final commit.

If a blocker occurs, leave `FB-022` open and describe the blocker in the final report.
