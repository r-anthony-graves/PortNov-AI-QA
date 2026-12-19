# Quickstart: FIX-027 Chat Template Save Silent Failure

## Checks

### Pre-fix UI evidence

- Status: performed 2026-05-27 UTC, expected fail received.
- Team:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FIX_027_chat_template_save_silent_failure"
```

- Result: failed 1/1. Assertion/timeout: browser waited for `/Chats/Edit/**`, but the POST stayed on Create until timeout. Thismatches the container log symptom: valid submit returned `ViewResult Create` HTTP 200 instead of save/redirect.
- Diagnostic artifacts: `Portal.UiTests/TestResults/FIX027/20260527-225126-CreateChatTemplate_WithValidTemplateFields_RedirectsToEditAndPersists/`
  - `trace.zip`
  - `before-save.html`
  - `before-save.png`
  - `failure.html`
  - `failure.png`

### Backend regression

- Status: performed 2026-05-27 UTC, pass.
- Team:

```powershell
dotnet test Portal.Tests/Portal.Tests.csproj --filter "ChatTemplate|FIX027" -p:StaticWebAssetsEnabled=false
```

- Result: passed 15/15.
- Note: filter covers existing chat template validation/authorization tests and the new MVC object validation boundary test.

### Build

- Status: performed 2026-05-27 UTC, pass.
- Team:

```powershell
dotnet build Portal/Portal.csproj --no-restore -v minimal
```

- Result: build success, 0 warnings, 0 errors.

### Post-fix UI regression

- Status: performed 2026-05-27 UTC, pass.
- Team:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FIX_027_chat_template_save_silent_failure"
```

- Result: passed 1/1. Valid chat template create redirected to `/Chats/Edit/{id}`, showed `Chat template saved.`, and persisted the template in `ChatTemplates`.
- Diagnostic artifacts: `Portal.UiTests/TestResults/FIX027/20260527-225451-CreateChatTemplate_WithValidTemplateFields_RedirectsToEditAndPersists/`
  - `trace.zip`
  - `before-save.html`
  - `before-save.png`
  - `after-save.html`
  - `after-save.png`

## Database checks

- Schema diff is not expected.
- Database project and EF Core schema changes are not required.

## Observability/security checks

- Existing successful save logs `Chat template created/updated` should again be achievable.
- No new logs are added with secrets/PII.
- Commit trace: dedicated branch `FIX-027-chat-template-save-silent-failure`; stable commit hash will be reported in the final response after commit creation.
