# Research: Branded email templates

## Decision 1: Total branded email shell

**Decision**: add generic renderer/helper to `Portal/Services/EmailTemplates`, which accepts content model emails and returns HTML adapted from `UILib/email_templates/chatby.html`.

**Justification**: All found communications now generate HTML locally across different services. Shared shell reduces the discrepancy between account, link, event and usage emails, but does not change delivery providers.

**Alternatives**:
- Leave a separate HTML in each service. Rejected because it will repeat the current pattern divergence problem.
- Store all system HTML templates in the database. Rejected for this feature because it would require migration/schema and user overrides governance.

## Decision 2: account confirmation and forgotten password use one helper

**Decision**: `AccountEmailTemplates` becomes the owner of branded account emails: confirmation and password reset. `ForgotPassword.cshtml.cs` should call a helper instead of an inline string body.

**Justification**: Both flow use security-sensitive URLs and must have a single CTA/fallback/security note. Identity token generation and email sender remain.

**Alternatives**:
- Create a separate helper for the forgotten password. Rejected because registration and reset must be visually and structurally the same.

## Decision 3: `Default email invitation` is updated as system/default template

**Decision**: Update ZZXPH0ZZ/ZZXPH1ZZ to `LinkMessageTemplateService` and `Database/Scripts/SeedLinkMessageTemplates.sql`, retaining the mandatory `{{link_url}}` placeholder and supported by `{{chat_title}}`, `{{recipient}}`.

**Justification**: The default invitation is found in runtime constants and seed script. Both sources must match, otherwise new environments and generated defaults will diverge.

**Alternatives**:
- Change only C# constants. Rejected because post-deploy seed will continue to create an old default.
- Update all custom templates. Rejected as destructive behavior.

## Decision 4: event notification defaults become branded, user custom bodies remain

**Decision**: brand generated/default event email templates and direct confirmation code email. Existing saved user bodies do not overwrite.

**Justification**: The specification requires the translation of found system communications. Custom templates are user-authored content, so should be saved until the owner explicitly requests mass migration.

**Alternatives**:
- Wrap any user custom event body in a branded shell when sent. Rejected as a risk of double-wrapping and unexpected custom design changes.
- Massively update the saved settings. Rejected as destructive update.

## Decision 5: Use limit alert uses branded shell without changing quota logic

**Decision**: `UsageLimitEmailSender` builds a branded body through a shared helper, but retains existing recipient selection rules, subject preview, and delivery/logging behavior.

**Justification**: This is a system-generated customer email, but quota/plan calculations are not a visual template.

**Alternatives**:
- Rewrite the usage notification pipeline. Rejected as extra blast radius.

## Decision 6: No schema changes or new configurations

**Decision**: Do not add tables, EF models, migrations, env variables or email provider settings. Changes are limited to C# rendering/defaults, SQL seed content and tests.

**Justification**: The current data is already stored by subject/body where it is needed. Visual unification does not require schema.

**Alternatives**:
- Add the system email templates table. Rejected because feature asks you to bring the found communications to a single template, rather than enter template management product area.

## Decision 7: Backend Testing and Limited UI Flow Checks

**Decision**: Cover renderer and flow-specific bodies unit/integration tests in `Portal.Tests`, then add/update UI tests for existing user flows where letters are initiated from UI.

**Justification**: HTML email output is better checked at the renderer/service tests level. UI tests are needed to regress user entry points and must use a common `UiBrowserLauncher`.

**Alternatives**:
- Completely check HTML emails through browser screenshots. Rejected as unstable for email clients and redundant for this feature.
