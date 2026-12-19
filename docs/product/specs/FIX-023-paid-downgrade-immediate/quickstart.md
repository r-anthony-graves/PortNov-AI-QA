# Quickstart: Paid downgrade applies immediately

## Preconditions

- Branch: `FIX-023-paid-downgrade-immediate`.
- Active spec directory: `specs/FIX-023-paid-downgrade-immediate`.
- Local Portal UI test URL: `http://localhost:64921/Chats`.

## Pre-Fix UI Evidence

Before changing production code, add `Portal.UiTests/FIX-023-paid-downgrade-immediate.cs` and run:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_023_paid_downgrade_immediate
```

Expected pre-fix result:
- fail or diagnostic trace showing Gold -> Basic remains scheduled/pending and/or Gold warning `Cancels on ...` blocks the Basic -> Free chain.

Actual pre-fix result:
- Backend pre-fix: `dotnet test Portal.Tests/Portal.Tests.csproj --filter "Feature=FIX023"` failed 4/4 as expected:
  - Gold -> Basic requested `PeriodEnd` instead of `AfterProviderConfirmation`;
  - `customer.subscription.updated` did not apply Basic;
  - legacy scheduled paid downgrade did not apply;
  - Gold -> Basic -> Free chain stayed blocked.
- UI pre-fix: `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "Feature=FIX023"` failed 1/1 as expected because Basic `Active` label was not rendered after provider confirmation.
- UI artifact: `Portal.UiTests/TestResults/FIX-023-paid-downgrade-immediate/20260524-205620-Provider_confirmed_gold_to_basic_downgrade_renders_basic_active_then_free_cancellation_state`.

## Backend Tests

Planned filter:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX023|FIX020|FIX021|FIX022|FB030|FIX017"
```

Expected coverage:
- Gold -> Basic uses provider-confirmed immediate paid subscription change.
- Confirmed Gold -> Basic applies Basic assignment and leaves no scheduled Gold cancellation.
- Basic -> Free after Gold -> Basic schedules period-end cancellation.
- Free -> paid and paid upgrade remain green.

Actual backend result:
- `dotnet test Portal.Tests/Portal.Tests.csproj --filter "Feature=FIX023"` passed 4/4.
- `dotnet test Portal.Tests/Portal.Tests.csproj --filter "Feature=FIX021|Feature=FIX022|Feature=FIX023"` passed 11/11.
- `dotnet test Portal.Tests/Portal.Tests.csproj --filter "Feature=FIX017|Feature=FIX020|Feature=FIX021|Feature=FIX022|Feature=FIX023|Feature=FB030"` passed 18/18.
- `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~FB030"` passed 17/17.

## Local Build

```powershell
dotnet build Portal/Portal.csproj --no-restore
```

Actual build result:
- `dotnet build Portal/Portal.csproj --no-restore -v minimal` passed with 0 warnings and 0 errors.

## UI Test Flow

1. Check readiness:

```powershell
try { (Invoke-WebRequest -UseBasicParsing http://localhost:64921/Chats -TimeoutSec 5).StatusCode } catch { $_.Exception.Message }
```

2. If Portal is not running, start compose:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

3. Wait for `/Chats` to respond.

4. Run:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_023_paid_downgrade_immediate
```

5. If compose was started only for this test, stop it:

```powershell
docker compose -f Util/docker-compose.yml down
```

## Post-Fix UI Evidence

Repeat the same UI filter after implementation. Expected result: pass.

Actual post-fix result:
- `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "Feature=FIX023"` passed 1/1.
- UI artifact: `Portal.UiTests/TestResults/FIX-023-paid-downgrade-immediate/20260524-210146-Provider_confirmed_gold_to_basic_downgrade_renders_basic_active_then_free_cancellation_state`.
- Related UI regression: `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "Feature=FIX021|Feature=FIX022"` passed 2/2.

## Risk / Observability Checks

- Confirm Free -> paid checkout remains unchanged.
- Confirm paid upgrade remains unchanged.
- Confirm paid-to-Free remains scheduled cancellation.
- Confirm Debug Panel details remain sanitized and do not include secrets/raw Stripe payloads/card data.
- Confirm no changes under `Database/` and no changes to `Portal/Data/ApplicationDbContext.cs`.

Actual closeout checks:
- Free -> paid checkout covered by `FB030_SelfServiceCheckoutTests` (`FullyQualifiedName~FB030` passed 17/17).
- Paid upgrade covered by `Feature=FIX020` in the expanded billing regression (18/18 passed).
- Paid-to-Free scheduled cancellation covered by `Feature=FIX021|Feature=FIX022|Feature=FIX023` and UI `Feature=FIX021|Feature=FIX022`.
- `rg "Chromium\\.LaunchAsync" Portal.UiTests` found direct launches only in `Portal.UiTests/UiBrowserLauncher.cs` and documentation, not feature-specific tests.
- `git diff -- Database Portal/Data/ApplicationDbContext.cs .env.example Portal/Program.cs Portal/appsettings.json Portal/appsettings.Development.json` returned no diff.
- Observability/security check: no new secrets, raw Stripe payload logging, or card-data logging added.

## Closeout

Do not close `FIX-023` in `docs/Bug-Backlog.md` until:
- pre-fix UI evidence is recorded;
- backend tests pass or blocker is documented;
- `dotnet build Portal/Portal.csproj` passes;
- post-fix UI regression passes;
- risk/security/no-schema checks are complete;
- final commit `fix(FIX-023): paid-downgrade-immediate` is created on the dedicated branch.

Actual final commit:
- `fix(FIX-023): paid-downgrade-immediate`.
