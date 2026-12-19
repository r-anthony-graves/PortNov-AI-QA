# Quickstart: FIX-026 Usage Free Plan Fallback

## Checks

### Pre-fix UI evidence

- Status: performed 2026-05-27 UTC, expected fail received.
- Team:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FIX_026_usage_free_plan_fallback"
```

- Result: failed 1/1. Assertion: ZZXPH0Z expected count `0`, actual `1`, i.e. `/Usage` showed empty/error state instead of `Free` for user without active assignment.
- Diagnostic artifacts: `Portal.UiTests/TestResults/FIX026/20260527-221659-UsagePage_FallsBackToFreePlanWithoutActiveAssignment/`
  - `trace.zip`
  - `failure.html`
  - `failure.png`
  - `usage-free-fallback.html`
  - `usage-free-fallback.png`

### Backend regression

- Status: performed 2026-05-27 UTC, pass.
- Team:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "UsageLimit|FIX026" -p:StaticWebAssetsEnabled=false
```

- Result: passed 21/21.
- Note: without `StaticWebAssetsEnabled=false`, the current local.NET SDK 10.0.204 falls on the build-only conflict of the same `favicon.ico` between `Portal` and `ChatWebApp`; this is not related to FIX-026.

### Post-fix UI regression

- Status: performed 2026-05-27 UTC, pass.
- Team:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FIX_026_usage_free_plan_fallback"
```

- Result: passed 1/1.
- Diagnostic artifacts: `Portal.UiTests/TestResults/FIX026/20260527-222210-UsagePage_FallsBackToFreePlanWithoutActiveAssignment/`
  - `trace.zip`
  - `usage-free-fallback.html`
  - `usage-free-fallback.png`

### Build

- Status: performed 2026-05-27 UTC, pass.
- Team:

```powershell
dotnet build Portal/Portal.csproj --no-restore -v minimal
```

- Result: build success, 0 warnings, 0 errors.

## Database checks

- Schema diff is not expected.
- Check that target DB contains active visible `Free` plan and Free rows for `MonthlyMessages`, `MonthlyChatLinkSends`, `MonthlySmsMessages`, `Attachments`, `SmsSending`.
- Database project seed already contains active visible `Free` and Free rows for these keys in `Database/dbo/PostDeployment/SeedSettings.sql`; FIX-026 does not change schema or seed SQL.
