# Quickstart: FIX-018 payment provider redirection confirmation

## Pre-fix UI evidence

- **Date.**: 2026-05-24
- **Readiness URL**: `http://localhost:64921/Chats`
- **Team.**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_018_payment_provider_redirection_confirmation`
- **Results before correction**: fail, 1/1. Assertion: `#portal-confirmation-title` contains `Confirm plan change` instead of `Payment provider redirection`; free-to-paid dialog still uses generic/empty confirmation copy.
- **Diagnostic artifacts**: `Portal.UiTests/TestResults/FIX-018-payment-provider-redirection-confirmation/20260524-033519-Paid_plan_selection_explains_stripe_redirection_before_checkout/`

## Post-fix verification

- **Backend regression**: 2026-05-24, `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB030|FIX018"` - pass 17/17 after adding Basic -> Gold paid-upgrade confirmation coverage.
- **Build**: 2026-05-24, `dotnet build Portal/Portal.csproj` - succeeded, 0 warnings, 0 errors.
- **Post-fix UI regression**: 2026-05-24, `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_018_payment_provider_redirection_confirmation` - pass 2/2 after adding Free -> paid and Basic -> Gold coverage.
- **Post-fix diagnostic artifacts**: `Portal.UiTests/TestResults/FIX-018-payment-provider-redirection-confirmation/20260524-035321-Paid_plan_selection_explains_stripe_redirection_before_checkout/` and `Portal.UiTests/TestResults/FIX-018-payment-provider-redirection-confirmation/20260524-035331-Paid_upgrade_explains_stripe_redirection_before_checkout/`
- **Compose cleanup**: `docker compose -f Util/docker-compose.yml down` - completed after UI tests because stack was started only for this trace.
- **No-schema check**: PASS; Database project is unchanged.
- **Observability/security check**: PASS; no new logs, secrets, config values or runtime debug persistence; UI copy is static text only.
- **Commit**: final commit `fix(FIX-018): payment-provider-redirection-confirmation` is created during closeout. Exact final hash is reported in the final response because adding this closeout line before the commit means the hash is not known yet.
