# FIX-075 Tour tip action row and compact Links URL actions

** Branch**: `FIX-075-tour-links-actions` | **Date**: 2026-07-23 | ** Specification**: `specs/FIX-075-tour-links-actions/spec.md`

## Technical Approach

- Add a focused Playwright diagnostic that exercises the real Portal Create tour and Chat Template Links tab through `UiBrowserLauncher`.
- Change `portal-onboarding-tour.js` so multi-step actions are composed as one row: `Prev`, `OK`, `Next`; keep a centered `OK`-only row for single-step tips.
- Adjust `style.css` for the one-row multi-step action layout while preserving the small centered single-step behavior.
- Replace the standalone Links URL anchor with an icon-only open anchor button next to the existing copy button.
- Update adjacent UI tests whose previous assertions encoded the older two-row or duplicate-link contract.

## Risks

- Tour CSS changes can affect mobile popover fit; post-fix UI test should inspect geometry.
- Links markup changes must keep copy behavior unchanged and avoid hiding the URL from users who need to select/copy it manually.
- Existing `FIX-073` and `FB-067` tests must be synchronized because their old expectations conflict with the owner follow-up.

## Validation

- Pre-fix: `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_075_tour_links_actions`.
- Post-fix: same focused UI filter.
- Adjacent checks: `FB_067_onboarding_tour`, `FIX_073_onboarding_tour_popover_polish`, `FIX_074_chat_template_tour_polish`, and `FB_062_chat_link_qr_code` if time permits.
- Build: `dotnet build Portal/Portal.csproj --no-restore --output TestResults/FIX-075-build/out`.
- No schema/env changes: scan `Database`, `*.sql`, and env templates in `git diff --name-only`.

