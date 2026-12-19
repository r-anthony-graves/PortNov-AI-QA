# Quickstart: Attribution and conversion tracking

## Implementation checkpoints

1. Add Database schema objects for `AccountAttributions`, `AcquisitionConversionEvents`, `AcquisitionConversionDispatchAttempts` and the internal acquisition report/query.
2. Update `Database.sqlproj` with only application schema objects; do not add SQL users/logins/server principals/role memberships.
3. Seed DB-backed `ProviderSettings`/`RuntimeSettings` for retention, proxy values (`AccountRegisteredProxyValue = 1.00`, `FirstChatTemplateCreatedProxyValue = 5.00`, `ProxyCurrency = USD`), destination enablement, conversion action identifiers and secret references without overwriting active owner-managed values.
4. Add EF Core models, DbSets and fluent mappings in `Portal/Data/ApplicationDbContext.cs`; do not add EF migrations.
5. Add attribution middleware and register it in `Portal/Program.cs` after routing and before auth/endpoints.
6. Add acquisition services for cookie state, account binding, conversion recording, value policy, destination settings, dispatch attempts and hosted retry.
7. Hook email/password registration after Identity user creation, successful confirmation email send and accepted flow; do not fire from `/ConfirmEmail`.
8. Hook external OAuth registration at the equivalent accepted new-account path.
9. Hook first Chat Template conversion after successful first template save/commit in `ActiveChatQuotaService` with account-level dedupe.
10. Hook subscription purchase conversion from trusted billing state in `StripeWebhookProcessor` after succeeded paid `BillingPayment`.
11. Add optional destination clients for GA4 MP, server-side GTM and Google Ads Data Manager behind disabled-by-default settings.
12. Update `Portal/.env.example` with safe placeholders for any direct external destination secrets.
13. Add backend tests and route-level UI tests if cookie/browser behavior is covered end-to-end.
14. After successful implementation and verification, update only `FB-070` in `docs/Feature-Backlog.md` from `[ ]` to `[x]`.

## Build checks

```powershell
dotnet build Portal/Portal.csproj --no-restore
```

If `Database.sqlproj` or full solution validation is required, use Visual Studio MSBuild with SSDT:

```powershell
MSBuild.exe Portal.sln /restore:false
```

Do not use `dotnet build Portal.sln` as the full `.sqlproj` validation.

## Implementation validation results

Recorded on 2026-08-11 local time:

- `dotnet test Portal.Tests/Portal.Tests.csproj --filter FB070`: PASS, 34 passed, 0 failed.
- `dotnet test Portal.Tests/Portal.Tests.csproj --filter CleanupUserDataByLoginScriptTests`: PASS, 1 passed, 0 failed.
- `dotnet build Portal/Portal.csproj --no-restore`: PASS, 0 warnings, 0 errors.
- `C:\Program Files\Microsoft Visual Studio\18\Enterprise\MSBuild\Current\Bin\MSBuild.exe Portal.sln /restore:false`: PASS, 0 warnings, 0 errors, including `Database.sqlproj`/DACPAC validation through SSDT. `dotnet build Portal.sln` was intentionally not used for full `.sqlproj` validation.
- Static Playwright check: `Chromium.LaunchAsync` appears only in `Portal.UiTests/UiBrowserLauncher.cs`.
- Static UI scope check: no diffs in shared layout/navigation Razor files or register/login `.cshtml` files.
- Static DB security check: no SQL users/logins/server principals/role memberships in the FB-070 DB objects or sqlproj includes.
- Static env/secret check: `.env.example`, `Portal/.env.example`, `ChatWebApp/.env.example` and `Util/.env.portal.example` contain only placeholders and no real analytics/Ads credentials.
- `http://localhost:64921/Chats` readiness: initially unavailable; `docker compose -f Util/docker-compose.yml up --build -d` could not start because Docker Desktop daemon was not running. Local fallback used: `ASPNETCORE_URLS=http://localhost:64921 ASPNETCORE_ENVIRONMENT=Development dotnet run --project Portal/Portal.csproj --no-launch-profile`; readiness returned HTTP 200.
- `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB070`: PASS, 1 passed, 0 failed.
- Cleanup: compose stack was not started; temporary local Portal process was stopped and `/Chats` became unavailable again.
- Manual smoke coverage: live email/Stripe/provider smoke was not executed in the local context. The quickstart scenario was covered by focused backend tests for registration, external login, first template, duplicate suppression, trusted paid billing conversion, disabled destinations and report/query behavior, plus the route-level browser cookie/no-visible-field UI test above.

## Backend tests

Recommended focused filters:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter FB070
```

Coverage should include:

- allowlisted query parsing and value sanitization;
- 90-day retention/expiration;
- first-touch preserved and last-touch updated;
- registration binding for email/password and external OAuth where feasible;
- `account_registered` event creation and duplicate suppression;
- `first_chat_template_created` first-only behavior and concurrency guard;
- `subscription_purchased` from trusted succeeded payment and actual amount;
- disabled external destinations;
- retryable/permanent dispatch failures;
- hashed-email enhanced-conversion privacy gates: disabled by default, enabled only by DB setting, no raw/normalized email leakage;
- report/query calculations and zero-denominator behavior;
- absence of raw email/secrets in payload/log summaries.

## Route-level UI tests

No visible UI changes are planned. Add `Portal.UiTests/FB-070-attribution-conversion-tracking.cs` only for browser-level attribution preservation/no-leak checks if implementation needs real browser cookie/redirect coverage, including register, login and post-registration/onboarding routes.

Standard run flow:

```powershell
try {
    Invoke-WebRequest -UseBasicParsing http://localhost:64921/Chats | Out-Null
} catch {
    docker compose -f Util/docker-compose.yml up --build -d
}
```

Then wait for `GET http://localhost:64921/Chats` to respond and run:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB070
```

If compose was started only for this test run:

```powershell
docker compose -f Util/docker-compose.yml down
```

All feature-specific Playwright tests must use `Portal.UiTests/UiBrowserLauncher.cs`.

## Environment placeholders

If direct external dispatch clients are implemented, update `Portal/.env.example` with placeholders only:

```dotenv
ConversionTracking__GA4__ApiSecret=<ga4-measurement-protocol-api-secret>
ConversionTracking__ServerSideGtm__AuthHeaderValue=<server-side-gtm-auth-header-value>
ConversionTracking__Google__CredentialsJson=<google-api-credentials-json-or-secret-reference-value>
```

Tracked files must not contain real conversion ids, API secrets, OAuth refresh tokens, service account secrets or customer-specific credentials.

## Database validation

Before schema sync:

- inspect `Database/Database.sqlproj` and confirm only new application schema objects were added;
- confirm no EF migrations were added;
- confirm no SQL users/logins/server principals/role memberships are included;
- confirm unique constraints and indexes match [data-model.md](data-model.md);
- confirm `ProviderSettings` seeds do not overwrite existing active owner-managed values.

After schema sync to the selected target DB:

- verify `dbo.AccountAttributions` exists with FK/reference to `AspNetUsers` and unique account index;
- verify `dbo.AcquisitionConversionEvents` exists with unique event id and event-specific dedupe indexes;
- verify `dbo.AcquisitionConversionDispatchAttempts` exists with dispatch pickup indexes;
- verify report view/query returns rows for seeded attributed conversions;
- insert/select a test attributed account and duplicate conversion attempt to confirm dedupe;
- verify Identity, `UserProfile`, `ChatTemplates`, `BillingSubscriptions` and `BillingPayments` remain intact.

## Acquisition report smoke query

Use `dbo.AcquisitionConversionFunnelByAttribution` for the internal default last-touch dataset.

Expected dimensions:

- `LastUtmSource`, `LastUtmMedium`, `LastUtmCampaign`, `LastGclid`
- `FirstUtmSource`, `FirstUtmMedium`, `FirstUtmCampaign`, `FirstGclid`, `FirstCapturedAtUtc`
- `Currency`

Expected measures:

- `Registrations`
- `FirstChatTemplates`
- `Subscriptions`
- `RevenueValue`
- `RegistrationToTemplateRate`
- `TemplateToSubscriptionRate`

Validation notes:

- `RevenueValue` includes only `subscription_purchased` rows where `IsProxyValue = 0`.
- Missing last-touch campaign/source/medium values are grouped as `unknown`.
- Funnel rates return `0` for zero denominators.
- The view intentionally excludes `EmailDomain`, `PayloadJson`, dispatch response summaries and cookie/raw secret fields.

## Manual smoke scenario

1. Open `/Identity/Account/Register?utm_source=google&utm_medium=cpc&utm_campaign=fb070-smoke&gclid=test-gclid`.
2. Complete registration with a valid test email flow.
3. Navigate through the post-registration/onboarding route and confirm no visible attribution fields or layout regression.
4. Confirm an `AccountAttributions` row is bound to the new user/account with first-touch and last-touch fields.
5. Confirm exactly one `account_registered` event exists.
6. Create the first Chat Template and confirm exactly one `first_chat_template_created` event exists for the account.
7. Create a second Chat Template and confirm no second activation event exists.
8. Process a trusted paid billing event and confirm exactly one `subscription_purchased` event exists with actual paid amount/currency.
9. Disable external destinations and confirm user flows still complete while internal events remain queryable.
10. Run the internal acquisition report/query and confirm default last-touch campaign counts, funnel rates and revenue.

## Closeout

After implementation and successful verification:

- update exactly the `FB-070` row in `docs/Feature-Backlog.md` from `[ ]` to `[x]`;
- include generated/updated tests and Database schema objects in the implementation commit;
- if any blocker remains, keep `FB-070` open and document the blocker instead of marking the feature complete.
