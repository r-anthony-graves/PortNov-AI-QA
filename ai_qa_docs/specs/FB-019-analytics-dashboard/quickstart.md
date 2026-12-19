# Quickstart: Analytical Dashboard

## Build

```powershell
dotnet build Portal.sln
```

## Backend Tests

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter FB019
```

Expected coverage:

- owner isolation;
- completion rate cohort;
- active/stale active sessions;
- average/median completion time;
- drop-off grouping;
- top active templates and anonymous sessions;
- empty/unknown states.

## UI Test Readiness

Check that Portal is available:

```powershell
Invoke-WebRequest -Uri http://localhost:64921/Chats -UseBasicParsing
```

If Portal is not running and Docker/compose is available:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

Then wait until `http://localhost:64921/Chats` responds.

## UI Tests

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB019
```

Feature-specific tests must live in:

```text
Portal.UiTests/FB-019-analytics-dashboard.cs
```

The tests must launch the browser only through:

```text
Portal.UiTests/UiBrowserLauncher.cs
```

If the compose stack was started only for UI tests, stop it after the run:

```powershell
docker compose -f Util/docker-compose.yml down
```

## UI Reference Check

Before implementation review, verify the Razor layout against:

```text
UILib/metrics.html
UILib/dashboard_2.html
UILib/widgets.html
docs/Portal-UI-Conventions.md
```

Required visual checks:

- existing `Dashboard` page remains the first screen after login;
- no new sidebar item is added;
- KPI cards and lower widgets use Portal/INSPINIA visual language;
- desktop and mobile have no horizontal overflow or overlapping text;
- empty states look intentional.

Manual KPI checklist against `UILib/metrics.html`:

- four KPI cards remain in the first dashboard band after the filter;
- card title, value, icon and subtitle fit within each card at desktop and mobile widths;
- unknown values use `--` with muted tone instead of error banners;
- custom period validation appears near the filter and does not push the page into horizontal overflow.

Manual drop-off checklist against `UILib/dashboard_2.html`:

- drop-off rows use compact count, label, share percent and mini progress styling;
- unknown drop-off step is labeled safely as `Unknown step`;
- assistant message body is not displayed in the widget;
- empty state is contained inside the widget.

## Configuration Check

No new external integrations, connection strings, secrets or bootstrap env vars are planned. `.env.example` should remain unchanged unless implementation introduces a new runtime dependency, which would require updating spec/plan first.

## Database Check

No Database schema diff is planned for the initial implementation. If implementation profiling proves that an additive index is required, update `Database`, `ApplicationDbContext`, this plan and tasks before applying schema changes.

## Implementation Verification Results

Date: 2026-05-18.

- `dotnet build Portal/Portal.csproj --no-restore`: passed.
- `dotnet build Portal.UiTests/Portal.UiTests.csproj --no-restore`: passed.
- `dotnet test Portal.Tests/Portal.Tests.csproj --filter FB019 --no-restore`: passed, 10/10.
- `docker compose -f Util/docker-compose.yml up --build -d`: passed; `/Chats` returned HTTP 200.
- `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB019 --no-restore`: passed outside sandbox, 3/3. The sandboxed run cannot initialize Playwright because the Node driver receives `EPERM` while reading the user profile path.
- `docker compose -f Util/docker-compose.yml down`: completed after UI tests.
- `dotnet build Portal.sln --no-restore`: blocked by local SQL project tooling. `Database/Database.sqlproj` imports missing SSDT target `Microsoft.Data.Tools.Schema.SqlTasks.targets`; application projects compile successfully.
- `.env.example`: unchanged; no new external integrations were introduced.
- `Database/` and `Portal/Data/ApplicationDbContext.cs`: no FB-019 schema diff.
- New dashboard logs/UI were reviewed for secrets, connection strings, transcript body, raw collected JSON and PII exposure.
