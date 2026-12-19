# Bugfix specification: Usage limits and event template editor polish

**Feature Branch**: `FIX-078-usage-template-editor-polish`  
**Created.**: 2026-07-24  
**Status**: Completed  
**Input description**: "Usage & Limits: Business Monthly chat-link sends shows 2147483647 sends instead of Unlimited; remove Notification column from Limits list; Chat Templates -> Edit -> Events -> Edit message template must render HTML through the same editor as Notifications; Confirm event notifications confirmation code must be 18px, bold and centered."

## Purpose and boundaries

- **Purpose of the user script**: make Usage & Limits and Events template editing understandable without the technical sentinel values/raw HTML.
- **Outside the region**: Change of tariff model, quota accounting, payment lifecycle, DB schema, new frontend pipeline, new editor dependency.
- **User roles affected**: Authorized Portal User.
- **BRD compliance**: MVP self-service usage visibility and notification configuration from `docs/Product.Name-BRD.md`.
- **backlog correspondence**: associated with `FB-032`, `FB-041`, `FB-012`, `FB-014`, `FB-043` in `docs/Feature-Backlog.md`.
- **Backlog closeout**: Not applicable.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md` item `FIX-078`, status open, source owner request 2026-07-24.
- **Git workflow**: Dedicated branch `FIX-078-usage-template-editor-polish` is created prior to changing Bug Backlog/spec/tests/production- code; final commit is mandatory.
- **MVP/US market/out-of-scope check**: Corrects MVP UX/copy defects; does not add new markets, payments, providers or runtime behavior.

## Current defect

- **Observable behavior**: Business plan Usage & Limits row shows `2147483647 sends`; Limits table has a `Notification` column; Events template modal shows HTML source in a textarea; branded confirmation email renders the code too small and not centered.
- **Expected behaviour**: unlimited chat-link sends display as `Unlimited`; Limits list omits the `Notification` column; Events message body uses the existing Summernote HTML editor pattern from Notifications; confirmation code is centered, bold and 18px.
- **Reproducibility**: always when Business `MonthlyChatLinkSends` uses `int.MaxValue`, when opening Usage list, and when editing event email templates/recipient confirmation email.
- **Influence on the user/business**: confusing billing/limits UX and harder event email template editing.
- **Probable area of failure**: `UsageLimitOverviewService`/`Usage` Razor rendering, `_EventsTab.cshtml`, `_EditorScripts.cshtml`, `BrandedEmailTemplates` fallback styling.
- **Pre-fix UI evidence**: add and run `Portal.UiTests/FIX-078-usage-template-editor-polish.cs` with filter `FullyQualifiedName~FIX_078_usage_template_editor_polish`; expected fail/diagnostic captures all four visible defects.

## UI, navigation and coordination

- **Pages affected**: `Usage & Limits`; `Chat Templates -> Edit -> Events`; event recipient confirmation email template.
- **Shapes affected**: event template modal body editor; usage threshold notification form remains below the list.
- **Affected tables/lists**: `Usage & Limits -> Limits` table removes one column.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: No; owner specified desired output.
- **Selected and agreed decision**: reuse existing Summernote HTML editor from Notifications tab; display sentinel unlimited values as `Unlimited`; remove only the Limits table `Notification` column.
- **UILib reference examples**: `UILib/table_basic.html`, `UILib/form_editors.html`, `UILib/modal_window.html`; implementation adapts existing Portal patterns.
- **Component style**: existing `_Layout`, `ibox`, Bootstrap table/modal/form controls, Font Awesome buttons and Summernote assets already loaded by Chat template editor.
- **Portal UI Conventions**: shared tabs/modal patterns preserved; no new notifications/confirmation behavior.

## User scenarios and verification

### Usage limits clean display (Priority: P1)

Business user opens `Usage & Limits` and sees business-friendly limit values and a compact limits table.

**Why is this a priority?**: The first reported usage billing defect and visible technical leakage.

**Independent verification**: UI test seeds Business plan with `MonthlyChatLinkSends = int.MaxValue`, opens `/Usage`, and asserts `Unlimited` plus absence of `Notification` header.

**Acceptance scenarios**:

1. **Dano.** Business plan with unlimited monthly chat-link sends, ** when** user opens `Usage & Limits`, **then** the row displays `Unlimited` and does not show `2147483647 sends`.
2. **Dano.** Usage limits table, **when** page renders, **then** table header does not contain `Notification`.

### User History 2 - Event template HTML editing (Priority: P1)

Portal user edits an event message template and sees rendered HTML editor controls instead of raw source.

**Why is this a priority?**: raw branded HTML makes template editing noisy and inconsistent with Notifications.

**Independent verification**: UI test opens `Chat Templates -> Edit -> Events -> Edit message template` and asserts Summernote `.note-editor`/`.note-editable` are visible and raw branded HTML is not visible in the editor body.

**Acceptance scenarios**:

1. **Dano.** saved chat template with Events enabled by plan, ** when** user opens `Edit message template`, **then** body field initializes as WYSIWYG HTML editor.
2. **Dano.** Sanitized HTML is copied into the hidden event body field and existing save flow persists it.

### User history 3 - Confirmation code emphasis (Priority: P2)

Recipient receives the `Confirm event notifications` email and the confirmation code is easy to read.

**Why is this a priority?**: confirmation is an activation step; the code must be visually prominent.

**Independent verification**: focused backend regression inspects generated branded email HTML for centered 18px bold fallback value.

**Acceptance scenarios**:

1. **Dano.** event recipient confirmation email, ** when** template is generated, **then** the code container displays code value centered, bold and 18px.

### Border cases

- Unlimited value must not create percentage/progress/threshold behavior.
- Capabilities rows must keep correct colspan after the table column removal.
- Event template modal must still work if Summernote is unavailable by falling back to sanitized textarea sync.
- Email template changes must not affect URLs, secrets, recipient email masking, or one-time code hashing.

## Requirements

### Functional requirements

- **FR-001**: Usage list MUST display any `LimitValue >= int.MaxValue` as `Unlimited`.
- **FR-002**: Unlimited usage rows MUST NOT display progress percent or threshold eligibility.
- **FR-003**: Usage `Limits` table MUST NOT render the `Notification` header or per-row notification cell.
- **FR-004**: Events `Edit message template` body MUST use the same Summernote HTML editor behavior as Notifications email templates.
- **FR-005**: Confirmation code fallback value in `Confirm event notifications` email MUST render centered, bold and 18px.

### Authorization and security

- **AUTH-001**: Existing `[Authorize]` Portal pages remain unchanged.
- **AUTH-002**: Existing POST forms retain antiforgery tokens and server-side validation.
- **AUTH-003**: No Identity user/role changes.

### Data and models

- **Substances**: `PlanLimit`, `UsageLimitDisplaySetting`, `ChatTemplateEventNotificationSetting`, `EventNotificationConfirmationCode`.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: existing MS SQL via EF Core.
- **Business settings/tariffs/limits**: Business unlimited sentinel remains DB-backed `2147483647`; presentation layer maps it to `Unlimited`.
- **File configuration**: Nope.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **SQL security bindings**: Not applicable; not added.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: No need.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: No need.
- **Checking plan after schema sync**: Not applicable.

## Observations and errors

- **Logated events**: existing usage overview and event settings logs remain sufficient; no new operational event needed.
- **Runtime service debug panel**: Not used.
- **User errors**: existing notifications for event settings save/validation remain unchanged.
- **Developer/operational errors**: tests cover sentinel formatting/editor initialization/email template HTML.

## Criteria for success

- **SC-001**: Business `Monthly chat-link sends` row shows `Unlimited`.
- **SC-002**: `Usage & Limits -> Limits` table has no `Notification` column.
- **SC-003**: Events template modal initializes `.note-editor` for email body and saves edited sanitized HTML.
- **SC-004**: confirmation code in branded email HTML has centered, 18px, bold fallback styling.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore -v minimal`.
- **Backend checks**: `dotnet test Portal.Tests/Portal.Tests.csproj --filter' UsageLimitOverviewServiceTests|FB012_EventRecipientConfirmationTests|BrandedEmailTemplatesTests"`.
- **UI checks**: `Portal.UiTests/FIX-078-usage-template-editor-polish.cs` via shared `UiBrowserLauncher`.
- **Pre-fix UI Verification for Bugfix**: run filter `FullyQualifiedName~FIX_078_usage_template_editor_polish` before production code; expected fail/diagnostic.
- **Post-fix UI Verification for Bugfix**: same filter must pass after implementation.
- **Git branch/commit for bugfix**: commit `fix(FIX-078): usage-template-editor-polish` on dedicated branch.
- **Launching UI tests**: check `http://localhost:64921/Chats`; compose fallback via `docker compose -f Util/docker-compose.yml up --build -d`; run UI test with `Portal.UiTests/portal-ui.local.runsettings`; stop compose if started only for test.
- **Testing `.env.example`**: Not applicable.
- **Database checks**: no schema changes; verify no Database files changed.
- **Feature Backlog Closeout**: Not applicable.

## Assumptions

- `int.MaxValue` remains the canonical DB sentinel for unlimited Business chat-link sends.
- The existing Notifications tab Summernote editor is the desired behavior for Events body editing.
- The `Notification` column removal applies only to the `Limits` table, not to threshold notification management sections below it.
