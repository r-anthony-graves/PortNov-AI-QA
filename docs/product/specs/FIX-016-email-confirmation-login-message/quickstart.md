# Quickstart: FIX-016 email confirmation login message

## Pre-fix UI evidence

- **Date.**: 2026-05-24
- **Readiness URL**: `http://localhost:64921/Chats`
- **Portal runtime**: Local `dotnet run` is preferred for this trace because the UI test generates valid Identity confirmation token and must share the DataProtection key ring with the Portal.
- **Team.**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_016_email_confirmation_login_message`
- **Results before correction**: Fail, 1/1. Assertion: After-login DOM contains `.portal-notification-message` with `Thank you for confirming your email`.
- **Diagnostic artifacts**: `Portal.UiTests/TestResults/FIX-016-email-confirmation-login-message/20260524-003648-ConfirmedEmail_DoesNotShowLegacyConfirmationNotificationAfterFirstLogin/`

## Post-fix verification

- **Backend regression**: 2026-05-24, `dotnet test Portal.Tests/Portal.Tests.csproj --filter ConfirmEmailBootstrapTests` - pass 4/4.
- **Build**: 2026-05-24, `dotnet build Portal/Portal.csproj` - succeeded, 0 warnings, 0 errors.
- **Post-fix UI regression**: 2026-05-24, `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_016_email_confirmation_login_message` - pass 1/1.
- **Post-fix diagnostic artifacts**: `Portal.UiTests/TestResults/FIX-016-email-confirmation-login-message/20260524-003948-ConfirmedEmail_DoesNotShowLegacyConfirmationNotificationAfterFirstLogin/`
- **Forbidden copy check**: `rg -n "Thank you for confirming your email|proceed to the login|whith your credentials|with your credentials" Portal Portal.Tests Portal.UiTests specs docs AGENTS.md` - production UI code no longer contains the forbidden success copy; remaining hits are spec/backlog/quickstart and UI-test forbidden assertion.
- **No-schema check**: PASS; Database project is unchanged.
- **Observability/security check**: PASS; confirmation token is not logged, existing bootstrap logs are saved, no new runtime debug/DB persistence.
- **Commit**: final commit `fix(FIX-016): email-confirmation-login-message` is created during closeout. Exact final hash is reported in the final response because adding this closeout line before the commit means the hash is not known yet.
