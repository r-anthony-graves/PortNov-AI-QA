# Tasks: Branded email templates

**Input data**: Design documents from `specs/FB-043-brand-email-templates/`
**Preconditions**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, `contracts/email-rendering-contract.md`, `quickstart.md`

**Tests**: The feature changes backend rendering, validation-sensitive HTML output, and UI entry points, so tasks include backend tests in `Portal.Tests` and Playwright UI coverage in `Portal.UiTests/FB-043-brand-email-templates.cs`.

## Format: '[ID] [P?] [Story] Description'

- **[P]**: can be executed in parallel if the files are different and there is no dependency
- **[Story]**: user story (`US1`, `US2`, `US3`, `US4`)
- All tasks below have an exact file path or an explicitly specified verification path.

## Phase 1: Setup

**Appointment**: Prepare the context of implementation without changing behavior.

- [x] T001 Check the owner-approved reference `UILib/email_templates/chatby.html` and compare it with contract requirements in `specs/FB-043-brand-email-templates/contracts/email-rendering-contract.md`
- [x] T002 Check that the current branch `FB-043-brand-email-templates` and feature docs in `specs/FB-043-brand-email-templates/spec.md` correspond to the scope of all email communications found.
- [x] T003 [P] Check current source anchors for account/link/event/usage emails in `Portal/Services/EmailTemplates/AccountEmailTemplates.cs`, `Portal/Areas/Identity/Pages/Account/ForgotPassword.cshtml.cs`, `Portal/Services/LinkMessages/LinkMessageTemplateService.cs`, `Portal/Services/EventNotifications/EventNotificationSettingsService.cs`, `Portal/Services/EventNotifications/EventRecipientConfirmationService.cs`, `Portal/Services/Usage/UsageLimitEmailSender.cs`
- [x] T004 [P] Check the current backend test anchors in `Portal.Tests/EmailTemplates/AccountEmailTemplatesTests.cs`, `Portal.Tests/LinkMessages/FB014_LinkMessageTemplateServiceTests.cs`, `Portal.Tests/LinkMessages/FB014_LinkMessageRendererTests.cs`, `Portal.Tests/EventNotifications/FB012_EventNotificationSettingsTests.cs`, `Portal.Tests/EventNotifications/FB012_EventRecipientConfirmationTests.cs`, `Portal.Tests/Usage/UsageLimitEmailSenderTests.cs`

---

## Phase 2: Foundational

**Appointment**: A common branded email shell that blocks all user stories.

**Critical: You cannot start a user story work until this phase is complete.

- [x] T005 [P] Add tests for general branded renderer, HTML encoding, CTA/fallback and scripts/external assets ban in `Portal.Tests/EmailTemplates/BrandedEmailTemplatesTests.cs`
- [x] T006 Add conceptual input model `BrandedEmailMessage` to `Portal/Services/EmailTemplates/BrandedEmailMessage.cs`
- [x] T007 Implement common renderer/shell based on `UILib/email_templates/chatby.html` in `Portal/Services/EmailTemplates/BrandedEmailTemplates.cs`
- [x] T008 Update `Portal.Services.EmailTemplates` namespace usage and shared helpers in `Portal/Services/EmailTemplates/AccountEmailTemplates.cs` so account helper can use `BrandedEmailTemplates`
- [x] T009 Verify that foundational renderer does not add new env variables, providers, EF models or Database schema objects to ZZXPH0Z
- [x] T010 Check logging/security contract: renderer and callers do not log raw reset tokens, confirmation tokens, confirmation codes or full HTML bodies in `Portal/Services/EmailTemplates/BrandedEmailTemplates.cs`

**Checkpoint: Shared shell is ready and covered with tests; user stories can be implemented independently.

---

## Phase 3: User Story 1 - Single branded account email flow (Priority: P1)

**Purpose**: confirmation and forgotten password emails use a single Product.Name branded layout with CTA, fallback URL and security note.

**Independent verification**: generate confirmation/reset email HTML and check the branded shell, encoded URL, CTA/fallback and save the Identity flow.

### Tests / Verification for User History 1

- [x] T011 [P] [US1] Update account confirmation tests for branded shell, CTA/fallback and unsafe URL encoding in `Portal.Tests/EmailTemplates/AccountEmailTemplatesTests.cs`
- [x] T012 [US1] Add password reset email tests for branded shell, CTA/fallback and unknown-user-safe flow contract to `Portal.Tests/EmailTemplates/AccountEmailTemplatesTests.cs`
- [x] T013 [P] [US1] Add/update UI entry-point tests for registration confirmation and forgot password screens in ZZXPH0Z

### Implementation of user history 1

- [x] T014 [US1] Translate `BuildEmailConfirmationMessage` to `BrandedEmailTemplates` and add `BuildPasswordResetMessage` to `Portal/Services/EmailTemplates/AccountEmailTemplates.cs`
- [x] T015 [US1] Replace inline forgot password HTML body with `AccountEmailTemplates.BuildPasswordResetMessage` in `Portal/Areas/Identity/Pages/Account/ForgotPassword.cshtml.cs`
- [x] T016 [US1] Check that registration handler continues to use `AccountEmailTemplates.BuildEmailConfirmationMessage` without changing the Identity token generation in `Portal/Areas/Identity/Pages/Account/Register.cshtml.cs`
- [x] T017 [US1] Check the absence of raw token/full body logging for account emails in `Portal/Areas/Identity/Pages/Account/Register.cshtml.cs` and `Portal/Areas/Identity/Pages/Account/ForgotPassword.cshtml.cs`

**Checkpoint: US1 is functional and verifiable independently.

---

## Phase 4: User Story 2 - Branded invitation via chat link (Priority: P1)

**Purpose**: `Default email invitation` and generated chat-scoped email defaults use branded layout and retain mandatory placeholders.

**Independent verification**: Create a default invitation, render a send-link email, check `{{link_url}}`, supported placeholders, branded shell and non-destructive behavior for user templates.

### Tests / Verification for User History 2

- [x] T018 [P] [US2] Update service tests for branded `Default email invitation`, save `{{link_url}}` and generated chat-scoped defaults in `Portal.Tests/LinkMessages/FB014_LinkMessageTemplateServiceTests.cs`
- [x] T019 [P] [US2] Update renderer tests for branded default body, encoded `{{recipient}}`, encoded `{{chat_title}}` and working rendered link in `Portal.Tests/LinkMessages/FB014_LinkMessageRendererTests.cs`
- [x] T020 [P] [US2] Update seed/schema tests for branded SQL default, email template name and SMS default in `Portal.Tests/LinkMessages/FB014_LinkMessageSchemaTests.cs`
- [x] T021 [US2] Add UI entry-point coverage for send-link default email invitation preview/send path to `Portal.UiTests/FB-043-brand-email-templates.cs`

### Implementation of user history 2

- [x] T022 [US2] Update `DefaultEmailSubject` and `DefaultEmailBody` to branded HTML with `{{link_url}}`, `{{chat_title}}`, `{{recipient}}` in `Portal/Services/LinkMessages/LinkMessageTemplateService.cs`
- [x] T023 [US2] Check that `EnsureDefaultTemplatesForChatAsync` creates a branded email default and does not change the SMS default in `Portal/Services/LinkMessages/LinkMessageTemplateService.cs`
- [x] T024 [US2] Check that `LinkMessageRenderer` retains the required placeholder validation and HTML-encoding dynamic values for branded body in `Portal/Services/LinkMessages/LinkMessageRenderer.cs`
- [x] T025 [US2] Update non-destructive system/default seed for `Default email invitation` in `Database/Scripts/SeedLinkMessageTemplates.sql`
- [x] T026 [US2] Check that the post-deploy seed path continues to connect `SeedLinkMessageTemplates.sql` to `Database/dbo/PostDeployment/SeedSettings.sql`

**Checkpoint: US2 is functional and verifiable independently.

---

## Phase 5: User Story 3 - Branded email notifications from chats (Priority: P1)

**Purpose**: event receiver confirmation code emails and generated/default chat event notification emails use branded layout without overwriting user custom bodies.

**Independent verification**: Generate confirmation code email and default bodies for all active event catalog keys, check branding, placeholders, sanitization, and custom templates.

### Tests / Verification for User History 3

- [x] T027 [P] [US3] Update event settings tests for branded generated defaults for all 6 event keys and non-destructive custom body behavior in `Portal.Tests/EventNotifications/FB012_EventNotificationSettingsTests.cs`
- [x] T028 [P] [US3] Update event renderer tests for placeholders, unsafe HTML sanitization and branded default compatibility in ZZXPH0Z
- [x] T029 [P] [US3] Recipient confirmation tests for branded code block, 15-minute expiry text and encoded raw code in ZZXPH0Z
- [x] T030 [US3] Add UI entry-point coverage for event notification settings and recipient confirmation flow to `Portal.UiTests/FB-043-brand-email-templates.cs`

### Implementation of user history 3

- [x] T031 [US3] Translate generated/default event notification body to `BrandedEmailTemplates` for all active event display names in `Portal/Services/EventNotifications/EventNotificationSettingsService.cs`
- [x] T032 [US3] Check that saved user custom `BodyTemplate` is not overwritten when save/load settings in `Portal/Services/EventNotifications/EventNotificationSettingsService.cs`
- [x] T033 [US3] Check that placeholder validation/sanitization remains the same for branded defaults and custom bodies in `Portal/Services/EventNotifications/EventTemplateRenderer.cs`
- [x] T034 [US3] Translate confirmation code email body to `BrandedEmailTemplates` in `Portal/Services/EventNotifications/EventRecipientConfirmationService.cs`
- [x] T035 [US3] Verify that confirmation code, recipient email and event delivery diagnostics do not log raw code or full HTML body in `Portal/Services/EventNotifications/EventRecipientConfirmationService.cs`

**Checkpoint: US3 is functional and verifiable independently.

---

## Phase 6: User History 4 - Branded usage limit alerts (Priority: P2)

**Purpose**: Use limit alert emails use branded layout and retain existing quota/delivery/skip logic.

**Independent verification**: call the threshold email for the quota item, check the branded body, quota summary, CTA on the usage page and the absence of unnecessary PII/runtime details.

### Tests / Verification for User History 4

- [x] T036 [P] [US4] Update usage email tests for branded shell, quota summary, CTA/fallback `/Usage` and transcript/attachment/phone PII absence in `Portal.Tests/Usage/UsageLimitEmailSenderTests.cs`
- [x] T037 [P] [US4] Update threshold evaluator tests to preserve existing sent/skipped behavior while branded body in `Portal.Tests/Usage/UsageLimitThresholdEvaluatorTests.cs`
- [x] T038 [US4] Add UI entry-point coverage for usage notification subscription/alert diagnostics to `Portal.UiTests/FB-043-brand-email-templates.cs`

### Implementation of user history 4

- [x] T039 [US4] Transfer `UsageLimitEmailSender` body to `BrandedEmailTemplates` without changing recipient selection, eligibility and throttling behavior in `Portal/Services/Usage/UsageLimitEmailSender.cs`
- [x] T040 [US4] Check that usage alert subject/preview remains safe and does not contain raw PII/full HTML in `Portal/Services/Usage/UsageLimitEmailSender.cs`

**Checkpoint: US4 is functional and verifiable independently.

---

## Final Phase: Polish and Cross-cutting Concerns

**Appointment**: Final check, diagnosis and closeout.

- [x] T041 [P] Verify that `Portal.UiTests/FB-043-brand-email-templates.cs` uses `Portal.UiTests/UiBrowserLauncher.cs` and does not contain direct `playwright.Chromium.LaunchAsync(...)`
- [x] T042 [P] Check for no random changes to SMS/webhook templates using diff and targeted paths `Portal/Services/LinkMessages/LinkMessageTemplateService.cs`, `Database/Scripts/SeedLinkMessageTemplates.sql`, `Portal/Services/EventNotifications`
- [x] T043 [P] Check for no new env variables/provider settings and need for `.env.example` updates in `.env.example` and `Portal/Program.cs`
- [x] T044 Check seed consistency for `Default email invitation`, `{{link_url}}` and branded marker in `Portal/Services/LinkMessages/LinkMessageTemplateService.cs` and `Database/Scripts/SeedLinkMessageTemplates.sql`
- [x] T045 [P] Add cross-flow subject tests for readable subjects and 200 character limits in `Portal.Tests/EmailTemplates/BrandedEmailSubjectTests.cs`
- [x] T046 Add missing action/fallback URL tests for account reset/confirmation and link invitation rendering in ZZXPH0Z and `Portal.Tests/LinkMessages/FB014_LinkMessageRendererTests.cs`
- [x] T047 [P] Add tests that rendered branded emails do not contain unresolved UILib placeholders, demo unsubscribe/privacy links or reference-only site tokens in `Portal.Tests/EmailTemplates/BrandedEmailTemplatesTests.cs`
- [x] T048 Check the absence of schema diff: schema objects in `Database/dbo/` and `Database/Database.sqlproj` are not changed or the blocker is fixed in `specs/FB-043-brand-email-templates/quickstart.md`
- [x] T049 Perform a minimum build of `dotnet build Portal/Portal.csproj --no-restore` from the root of the repository
- [x] T050 Perform solution-level build of `dotnet build Portal.sln` from the root of the repository or fix a specific blocker in `specs/FB-043-brand-email-templates/quickstart.md`
- [x] T051 Perform targeted backend tests `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~EmailTemplates"|FullyQualifiedName~BrandedEmail|FullyQualifiedName~EmailSubject|FullyQualifiedName~PasswordReset|FullyQualifiedName~ForgotPassword|FullyQualifiedName~LinkMessage|FullyQualifiedName~EventNotification|FullyQualifiedName~UsageLimitEmail" from the root repository
- [x] T052 Check availability of `http://localhost:64921/Chats`; if Portal is not running, raise `docker compose -f Util/docker-compose.yml up --build -d` from the root of the repository
T053 Perform relevant UI tests `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB 043 brand email templates"|FullyQualifiedName~FB043BrandEmailTemplates" from the root repository
- [x] T054 If the compose stack was raised only for UI tests, stop it from the root of the repository.
- [x] T055 Observability and secret hygiene: logs/previews does not contain raw reset tokens, confirmation tokens, confirmationcodes, full HTML bodies, transcripts, attachment contents or excess PII in `Portal/Services/EmailTemplates`, `Portal/Services/EventNotifications`, `Portal/Services/Usage`
- [x] T056 Update `specs/FB-043-brand-email-templates/quickstart.md` with actual verification commands, pass/fail results or blocker details
- [x] T057 After successful checks, update exactly item `FB-043` with `[ ]` on `[x]` in `docs/Feature-Backlog.md`

---

## Dependencies and implementation

| Phase | Depends on | Can be performed in parallel |
|-------|------------|-----------------------------|
| Phase 1 Setup | No. | T003 and T004 |
| Phase 2 Foundational | Phase 1 | T005 to ZZXPH1ZZ/ZZXPH2ZZ, then sequential renderer integration |
| US1 Account emails | Phase 2 | T011 and T013, then T014-T017 |
| US2 Default invitation | Phase 2 | T018, T019, T020, then T022-ZT026; T021 after UI test file setup |
| US3 Event emails | Phase 2 | T027, T028, T029, then T031-ZT035; T030 after UI test file setup |
| US4 Usage alerts | Phase 2 | T036 and T037, then T039-T040; T038 after UI test file setup |
| Final polish | Selected stories | T041-T043 parallel, then T044-T057 |

## Parallel execution examples

```text
US1:
- T011 AccountEmailTemplatesTests
- T013 Portal.UiTests feature file setup
```

```text
US2:
- T018 LinkMessageTemplateServiceTests
- T019 LinkMessageRendererTests
- T020 LinkMessageSchemaTests
```

```text
US3:
- T027 EventNotificationSettingsTests
- T028 EventTemplateRendererTests
- T029 EventRecipientConfirmationTests
```

```text
US4:
- T036 UsageLimitEmailSenderTests
- T037 UsageLimitThresholdEvaluatorTests
```

## Implementation strategy

### MVP first

1. Complete Phase 1 and Phase 2.
2. Implement US1 to prove shared branded shell on security-sensitive account emails.
3. Run an independent US1 verification.

### Incremental delivery

1. After foundation, implement P1 stories: US1, US2, US3.
2. Check each P1 story separately with backend tests + relevant UI entry-point coverage.
3. Implement P2 US4 usage alerts after P1 email communications.
4. Perform final build/tests/UI/seed/security checks.
5. Close `FB-043` in `docs/Feature-Backlog.md` only after successful inspection.

## Notes

- Do not add EF migrations or Code First schema workflow.
- Do not add a new email provider, UI framework, icon pack or frontend build pipeline.
- `UILib/email_templates/chatby.html` is used as a visual reference, not as a runtime dependency.
- SMS templates and webhook JSON templates remain outside the scope.
- User-authored custom templates are not automatically overwritten.
