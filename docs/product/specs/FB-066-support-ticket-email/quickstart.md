# Quickstart: FB-066 Email Ticket Support

## 1. Read The Feature Context

- `specs/FB-066-support-ticket-email/spec.md`
- `specs/FB-066-support-ticket-email/plan.md`
- `specs/FB-066-support-ticket-email/research.md`
- `specs/FB-066-support-ticket-email/data-model.md`
- `specs/FB-066-support-ticket-email/contracts/support-ticket-contract.md`
- UI references: `UILib/chat_view.html`, `UILib/notifications.html`

## 2. Implement In This Order

1. Add `dbo.SupportTickets` in `Database/dbo/Tables/SupportTickets.sql` and include it in `Database/Database.sqlproj`.
2. Seed active `ProviderSettings` row `SupportTicket.RecipientEmail = artem.oganesyan@gmail.com` in `Database/dbo/PostDeployment/SeedSettings.sql`.
3. Add EF model/DbSet/configuration for `SupportTicket`.
4. Add support-ticket draft/orchestration services next to `Portal/Services/SupportChat`.
5. Add support-ticket delivery request/result boundary and MVP email adapter over current `ILinkDeliveryProvider`.
6. Integrate support-ticket flow into `SupportChatStreamingService` while preserving non-ticket RAG behavior.
7. Update prompt/client copy only as needed; keep result messages inside existing support-widget.
8. Add backend and UI tests.

## 3. App Build

```powershell
dotnet build Portal/Portal.csproj --no-restore
```

Because this feature changes the `Database` project, do not use `dotnet build Portal.sln` as the full validation. Use Visual Studio MSBuild with SSDT, for example:

```powershell
MSBuild.exe Portal.sln /restore:false
```

## 4. Backend Tests

Targeted test filter:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter FB066
```

Expected coverage:
- explicit ticket intent starts collection flow
- non-ticket question continues FB-046 RAG path
- Identity login is included from authenticated user and cannot be overridden
- problem description, criticality and contact fields are extracted/validated server-side
- all fields in one message auto-send without final confirmation
- missing/invalid fields produce one targeted follow-up question
- plain-text email subject/body and recipient setting
- provider success maps to `Sent` and 24-hour confirmation copy
- provider failure/disabled/missing maps to `DeliveryFailed` and recoverable error copy
- 3-per-24-hours rate limit and `RateLimitedRejected`
- duplicate submit suppression
- safe logging/debug metadata without full PII body/contact

## 5. UI Tests

Before Playwright tests, check Portal readiness:

```powershell
Invoke-WebRequest http://localhost:64921/Chats
```

If Portal is not running, start the compose stack:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

Wait until `/Chats` responds, then run:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FB_066_support_ticket_email
```

If the compose stack was started only for these tests, stop it after the run:

```powershell
docker compose -f Util/docker-compose.yml down
```

UI assertions:
- support-widget opens on `/Chats`
- explicit ticket intent enters ticket collection flow
- missing-field prompts are visible in the widget
- all-fields-in-one-message path shows success confirmation with "no later than 24 hours" copy
- provider failure/rate-limit path shows recoverable later-try message and no success copy
- no direct browser call to an email gateway
- desktop/mobile layout has no incoherent overlap or text overflow
- test uses `Portal.UiTests/UiBrowserLauncher.cs`

## 6. Database Checks

Verify:
- `Database/dbo/Tables/SupportTickets.sql` exists and is included in `Database/Database.sqlproj`.
- `SupportTickets` has FK to `AspNetUsers`, status/criticality/contact constraints and required indexes.
- active `ProviderSettings` row `SupportTicket.RecipientEmail` is present after post-deploy.
- existing `SmtpEmail` provider settings and secret references are not changed unexpectedly.
- no SQL users/logins/server principals/role memberships are added to `Database.sqlproj`.
- smoke insert/status transitions work for `PendingDelivery -> Sent` and `PendingDelivery -> DeliveryFailed`.
- rolling 24-hour rate-limit query uses the owner/submitted/status index.

## 7. Manual Smoke

1. Log in to Portal and open `/Chats`.
2. Open Help & Technical support chat.
3. Send: `Please create a support ticket. Problem: upload fails with 500. Criticality high. Contact me by email at user@example.com.`
4. Confirm the widget shows the success message and 24-hour contact promise.
5. In LocalTest mode, inspect captured provider/test delivery if available and verify the plain-text body.
6. Simulate provider failure and confirm the widget shows only the recoverable error.
7. Send a normal support question and confirm existing RAG support response still works.

## 8. Closeout

After implementation and successful checks, update exactly this backlog item in `docs/Feature-Backlog.md`:

```text
FB-066: Email Ticket for Technical Support
```

Change `[ ]` to `[x]` before the final commit. If any required verification is blocked, leave it open and document the blocker in the final report.

## 9. Implementation Verification - 2026-07-22

- Backend tests: `dotnet test Portal.Tests/Portal.Tests.csproj --filter FB066` passed, 34/34.
- Support-chat RAG regression: `dotnet test Portal.Tests/Portal.Tests.csproj --filter FB046` passed, 22/22.
- App-only build: `dotnet build Portal/Portal.csproj --no-restore` passed.
- Database/full solution validation: `MSBuild.exe Portal.sln /restore:false` passed through Visual Studio MSBuild at `C:\Program Files\Microsoft Visual Studio\18\Enterprise\MSBuild\Current\Bin\MSBuild.exe`; first sandboxed attempt was blocked by AppData SDK path access, escalated run passed and produced `Database\bin\Debug\Database.dacpac`.
- Static UI test convention check: `rg "Chromium\.LaunchAsync" Portal.UiTests` found direct launches only in `Portal.UiTests/UiBrowserLauncher.cs` and the README guidance.
- Static PII/log review: reviewed `Portal/Services/SupportChat/SupportTicket*.cs`; logs/debug use field names, contact method, lengths, status, provider key and safe failure categories, not raw problem/contact/plain-text body.
- Env examples: `.env.example`, `Portal/.env.example` and `Util/.env.portal.example` unchanged.
- Database sync review: expected diff is additive `dbo.SupportTickets` plus `SupportTicket.RecipientEmail` seed; no SQL users/logins/server principals/role memberships were added.
- UI readiness: initial `http://localhost:64921/Chats` check failed because Portal was not running; started compose with `docker compose -f Util/docker-compose.yml up --build -d`, then `/Chats` returned HTTP 200.
- UI tests: `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FB_066_support_ticket_email` passed, 1/1.
- Compose cleanup: `docker compose -f Util/docker-compose.yml down` passed after UI tests.
- UI verification notes: FB-066 Playwright route-stub test verified support-widget ticket intent, missing-field prompt, server draft id reuse between turns, success 24-hour copy, recoverable failure copy and no direct browser call to an email gateway. FB-066 adds only a hidden input to the existing widget layout; no visible navigation, modal, page section or ChatWebApp UI was added.
