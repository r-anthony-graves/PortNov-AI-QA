# Quickstart: FB-014 Sending links to customers

## Prerequisites

- Current branch: `FB-014-send-link-templates`.
- Active feature pointer: `.specify/feature.json` -> `specs/FB-014-send-link-templates`.
- Portal local database reachable through `ConnectionStrings__DefaultConnection`.
- For UI tests, Portal reachable at `http://localhost:64921/Chats`.

## Build

```powershell
dotnet build Portal.sln
```

If `Database.sqlproj` tooling is unavailable, record the SSDT/MSBuild limitation and run the closest available project build:

```powershell
dotnet build Portal/Portal.csproj --no-restore
```

Validated on 2026-05-16:

- `dotnet build Portal.sln --no-restore` was attempted and reached all .NET projects, but `Database/Database.sqlproj` failed under `dotnet` CLI because local SSDT MSBuild targets are not installed.
- `dotnet build Portal/Portal.csproj --no-restore` passed.
- `dotnet build Portal.UiTests/Portal.UiTests.csproj --no-restore` passed.

## Backend Tests

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter FB014
```

Validated on 2026-05-16: `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --filter FB014` passed with 29 tests.

Expected focused coverage:

- template CRUD and owner isolation.
- one default per user/transport.
- blocked delete of current default without replacement.
- system fallback defaults.
- placeholder validation and rendering.
- safe HTML allowlist sanitization.
- recipient normalization and masking.
- SMS capability and provider enabled checks.
- quota check before provider and consume after provider accepted.
- provider accepted/failed/local-test outcomes.
- duplicate submit/idempotency if implemented.
- Database schema alignment.

## UI Tests

Readiness:

```powershell
Invoke-WebRequest -Uri http://localhost:64921/Chats -UseBasicParsing
```

If Portal is not running and Docker compose is available:

```powershell
docker compose -f Util/docker-compose.yml up --build -d
```

Wait for `/Chats`, then run:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB014
```

Validated on 2026-05-16: `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --settings Portal.UiTests/portal-ui.local.runsettings --filter FB014` passed with 2 tests after starting Portal/ChatWebApp through compose and using `LinkDelivery__Mode=LocalTest`.

If compose was started only for this test run:

```powershell
docker compose -f Util/docker-compose.yml down
```

Feature-specific UI tests must live in `Portal.UiTests/FB-014-send-link-templates.cs` and launch browser only through `Portal.UiTests/UiBrowserLauncher.cs`.

Expected UI coverage:

- sidebar `Templates` navigation.
- create/edit email HTML template.
- create/edit SMS text template.
- set default per transport.
- delete confirmation and blocked delete of current default.
- `Chats/Edit -> Links -> Actions -> Send` modal.
- default template auto-selection for email and SMS.
- recipient/template validation.
- quota/transport disabled state.
- local/test successful send notification.
- desktop/mobile no overlap or hidden primary actions.

## Environment Example Check

Update and verify safe placeholders without real secrets:

- `Portal/.env.example`.
- `Util/.env.portal.example`.
- `ChatWebApp/.env.example` and `Util/.env.chatwebapp.example` only if implementation introduces shared delivery variables; otherwise verify no change needed.

Expected Portal placeholders:

```text
LinkDelivery__Mode=<External-or-LocalTest>
LinkDelivery__Smtp__Host=<smtp-host>
LinkDelivery__Smtp__Port=<smtp-port>
LinkDelivery__Smtp__UseSsl=<true-or-false>
LinkDelivery__Smtp__FromEmail=<from-address>
LinkDelivery__Smtp__Username=<smtp-username-placeholder>
LinkDelivery__Smtp__Password=<smtp-password-placeholder>
LinkDelivery__Twilio__AccountSid=<twilio-account-sid-placeholder>
LinkDelivery__Twilio__AuthToken=<twilio-auth-token-placeholder>
LinkDelivery__Twilio__FromPhoneNumber=<twilio-from-number>
```

Actual runtime may map DB `ProviderSettings` secret references to these names; tracked files must contain placeholders only.

## Database Checks

Before sync:

- Review Database project schema diff for additive changes only.
- Confirm no EF migrations were added.
- Confirm no destructive changes to `ChatLinks`, quota, provider settings or Identity tables.

After sync against development/test MS SQL target:

- `dbo.LinkMessageTemplates` exists with constraints/indexes.
- `dbo.LinkSendAttempts` exists with constraints/indexes.
- System fallback email and SMS templates exist.
- One active default per owner/transport is enforced.
- Provider settings rows/keys for SMTP/Twilio/local mode exist if not already covered.
- Insert/select smoke for email template, SMS template and send attempt succeeds.
- Quota usage event links to successful provider-accepted send attempt.

## Manual Smoke

1. Sign into Portal.
2. Open `Templates`.
3. Create email template with `{{link_url}}`, unsafe HTML snippet, and verify saved/previewed content is sanitized.
4. Create SMS template with `{{link_url}}`.
5. Set both as defaults.
6. Open `Chats`, edit a template with an active link, open Links tab.
7. Click link `Send`, choose email, verify default template and preview.
8. Use local/test delivery mode, send to a test recipient, verify success notification and send attempt row.
9. Repeat with SMS if capability/provider settings allow.
10. Attempt to delete current default template and verify blocked user-facing message.
