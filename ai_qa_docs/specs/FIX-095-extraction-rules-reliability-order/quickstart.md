# Quickstart: FIX-095 Extraction rules reliability order

## Pre-fix UI Diagnostic

- **Date**: 2026-08-14
- **Command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_095_extraction_rules_reliability_order --logger "trx;LogFileName=FIX-095-prefix.trx"`
- **Result**: failed as pre-fix evidence: `Reliability rules should appear before Machine-readable server declarations:`.
- **Artifact**: `Portal.UiTests/TestResults/FIX-095-prefix.trx`

## Database Pre-check

- **Remote `test` DB**: pre-check found `SystemPromptTemplates=12`, `ChatTemplates=8`, `UserPromptTemplates=0`, `QuickSetupConversationsSnapshot=9` rows with `Reliability rules`.
- **Bad-order counts**: pre-check found `SystemPromptTemplates=12`, `ChatTemplates=8 after structured / 7 after machine`, `QuickSetupConversationsSnapshot=9`.

## Post-fix UI Diagnostic

- **Date**: 2026-08-14
- **Command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_095_extraction_rules_reliability_order --logger "trx;LogFileName=FIX-095-postfix.trx"`
- **Result**: passed `1/1`.
- **Artifact**: `Portal.UiTests/TestResults/FIX-095-postfix.trx`

## Backend And Build Checks

- **Focused backend tests**: `dotnet test Portal.Tests/Portal.Tests.csproj --filter FullyQualifiedName~FIX095 --logger "trx;LogFileName=FIX-095-backend.trx"` passed `1/1`; artifact `Portal.Tests/TestResults/FIX-095-backend.trx`.
- **Builds**:
  - `dotnet build Portal/Portal.csproj --no-restore -v minimal` passed with `0 warnings/0 errors`.
  - `dotnet build Portal.UiTests/Portal.UiTests.csproj --no-restore -v minimal` passed with `0 warnings/0 errors`.
- **DB verification**:
  - Local UI DB cleanup committed: `SystemPromptTemplates=11`, bad-order rows `0`.
  - Remote `test` DB cleanup committed: `SystemPromptTemplates=12`, `ChatTemplates=8`, `QuickSetupConversationsSnapshot=9`, `UserPromptTemplates=0`; final bad-order rows `0`.
- **No-schema check**: no Database project changes planned.

## Branch And Commit

- **Branch**: `FIX-095-extraction-rules-reliability-order`
- **Expected commit**: `fix(FIX-095): order extraction reliability rules`
- **Commit**: pending
