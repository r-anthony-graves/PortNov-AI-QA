# Quickstart: FIX-087 Pro Message Limit Seed

## Pre-Fix UI Trace

- **Status**: completed; failed for the expected tariff value mismatch after diagnostic stabilization.
- **Command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_087_pro_message_limit_seed`.
- **Result**: failed because Pro subscription card showed `50 messages Monthly Messages` instead of `3,000 messages Monthly Messages`.
- **Artifact**: `Portal.UiTests/TestResults/FIX087/20260726-175820-SubscriptionProCard_RendersBrdMonthlyMessageLimit`.

## Data Verification

- **Pre-fix local DB finding**: `Pro.MonthlyMessages = 50`; all other canonical Free/Pro/Business `PlanLimits` matched BRD; local DB contained accumulated test-generated tariff rows.
- **Post-fix local DB cleanup**: updated canonical Free/Pro/Business plan rows and 18 canonical `PlanLimits`; deleted 44 non-canonical plan rows, 52 non-canonical plan limits, 11 non-canonical capabilities, 1 non-canonical plan price and 18 non-canonical assignments.
- **Post-fix DB verification**: `Free.MonthlyMessages=250`, `Pro.MonthlyMessages=3000`, `Business.MonthlyMessages=25000`; `NonCanonicalPlanCount=0`.

## Post-Fix UI Trace

- **Status**: completed.
- **Command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_087_pro_message_limit_seed`.
- **Result**: passed, 1/1.
- **Artifact**: `Portal.UiTests/TestResults/FIX087/20260726-180540-SubscriptionProCard_RendersBrdMonthlyMessageLimit`.

## Backend And Build

- **Focused backend/source tests**: passed, 19/19 with `FullyQualifiedName=Portal.Tests.Quotas.QuotaSchemaTests.UiTestSeeds_DoNotOverwriteCanonicalMonthlyMessagesLimits|FullyQualifiedName~Portal.Tests.Settings.PlanLimitReaderTests`.
- **Wide filter note**: `FullyQualifiedName~QuotaSchemaTests|FullyQualifiedName~PlanLimitReaderTests` also matched an existing `FB022_ActiveChatQuotaSchemaTests` copy assertion and failed on the pre-existing `ActiveChats` description mismatch, unrelated to FIX-087.
- **Portal build**: passed, `dotnet build Portal/Portal.csproj --no-restore`.
- **Browser launch contract**: passed by inspection; new UI diagnostic uses `UiBrowserLauncher`, and `UiBrowserLauncher.cs` was unchanged.
- **No schema/env changes**: passed; no `Database`, `.env`, `.env.example` changes.
- **Whitespace**: git reports LF-to-CRLF normalization warnings for touched files only.

## Closeout

- **Branch**: `FIX-087-pro-message-limit-seed`.
- **Expected commit**: `fix(FIX-087): protect pro message limit seed`.
- **Commit**: pending.
