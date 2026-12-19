# Quickstart: FIX-019 email confirmation registration toast

## Pre-fix UI evidence

- **Date.**: 2026-05-24
- **Readiness URL**: `http://localhost:64921/Chats`
- **Portal runtime**: Local `dotnet run` is preferred for this trace because the UI test generates valid Identity confirmation token and must share the DataProtection key ring with the Portal.
- **Local runtime for trace**: The current Portal on `64921` used an incompatible DataProtection key ring for the test-generated token, so the local Portal on `http://localhost:64922` with `PORTAL_UI_FIX019_BASE_URL=http://localhost:64922` was launched for the target trace.
- **Team.**: `$env:PORTAL_UI_FIX019_BASE_URL='http://localhost:64922'; dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_019_email_confirmation_registration_toast`
- **Results before correction**: fail, 1/1. Assertion: `Confirmation success message was not visible on the confirmation page.`
- **Diagnostic artifacts**: `Portal.UiTests/TestResults/FIX-019-email-confirmation-registration-toast/20260524-041502-ConfirmedEmail_ShowsSuccessMessageOnConfirmationPageOnly/`

## Post-fix verification

- **Backend regression**: 2026-05-24, `dotnet test Portal.Tests/Portal.Tests.csproj --filter ConfirmEmailBootstrapTests` - pass 4/4. First attempt was blocked by local `Portal.exe` lock from the pre-fix runtime; repeated after stopping that runtime.
- **Build**: 2026-05-24, `dotnet build Portal/Portal.csproj` - succeeded, 0 warnings, 0 errors.
- **Post-fix UI regression**: 2026-05-24, `$env:PORTAL_UI_FIX019_BASE_URL='http://localhost:64922'; dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_019_email_confirmation_registration_toast` - pass 1/1.
- **Post-fix diagnostic artifacts**: `Portal.UiTests/TestResults/FIX-019-email-confirmation-registration-toast/20260524-041825-ConfirmedEmail_ShowsSuccessMessageOnConfirmationPageOnly/`
- **Adjacent FIX-016 regression**: 2026-05-24, run against `http://localhost:64922` with environment loaded from `portal-ui.local.runsettings` and `PORTAL_UI_BASE_URL` overridden - pass 1/1.
- **Adjacent FIX-016 diagnostic artifacts**: `Portal.UiTests/TestResults/FIX-016-email-confirmation-login-message/20260524-041910-ConfirmedEmail_DoesNotShowLegacyConfirmationNotificationAfterFirstLogin/`
- **Playwright launcher check**: `rg -n "Chromium\.LaunchAsync" Portal.UiTests` - direct calls remain only in `Portal.UiTests/UiBrowserLauncher.cs`; README mentions the rule.
- **No-schema check**: PASS; `git diff --name-only -- Database Portal/Data Portal/Models` has no output.
- **Observability/security check**: PASS; confirmation token is not logged, existing bootstrap logs remain, no new runtime debug/DB persistence, no secrets/config changes.
- **Runtime cleanup**: local Portal runtime on `64922` stopped after UI tests.
- **Commit**: final commit `fix(FIX-019): email-confirmation-registration-toast` is created during closeout. Exact final hash is reported in the final response because adding this closeout line before the commit means the hash is not known yet.
