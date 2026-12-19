# Specification of the feature: User profile settings

**Feature Branch**: `FB-035-user-profile-settings`  
**Created.**: 2026-05-17  
**Status**: Draft  
**Input description**: "Implement a user profile setting page through the User Settings menu ->Profile. In the profile, the user should be able to specify and save the following information: Contact Information:First Name, Last Name, Business Name, Mailing Address, Billing Address.

## Purpose and boundaries

- **Purpose of the user script**: Authorized Portal user opens `User Settings -> Profile`, fills in contact information of his account and saves this data without contacting the administrator.
- **Outside the region**: changing email/password/login methods; avatar; tariff management, subscription, payment methods, invoices/receiptsor tax forms; team/organizational profiles; public profile display in ChatWebApp; targeted verificationthrough external services; import/export profile data; audit UI for administrators.
- **User roles affected**: Authorized user Portal as the owner of your profile; administrator without special new actions; operation only to diagnose save errors without viewing unnecessary PII in logs.
- **BRD compliance**: supports `docs/Product.Name-BRD.md`, Sections 3.1 "Main User", 4 "Administrative Web Application:personal account for managing chats, viewing answers and setting up an account, 7 Security and 11 Assumptions anddependencies in terms of single accounts, CCPA/PII boundaries and account setup.
- **backlog correspondence**: implements `docs/Feature-Backlog.md`, `ZFB-035: User profile settings' from the "User profile and settings" section.
- **Bug Backlog Compliance**: This is a backlog feature, not a bugfix.
- **Git workflow**: The current branch `FB-035-user-profile-settings` created a pre-specify hook prior to changing the spec/backlog artifacts.
- **MVP/US market/out-of-scope check**: The feature is included in the MVP as a basic account setting for US market users; out-of-scope BRD is not expanded, direct billing/invoices and team accounts remain outside the current volume.

## UI, navigation and coordination * (required for UI changes) *

- **Pages affected**: an existing profile route opened via dropdown `User settings -> Profile`; the final user screen must have a `Profile` header and a `Contact Information` section.
- **Shapes affected**: one form of `Contact Information` with fields `First Name`, `Last Name`, `Business Name`, block `Mailing address` (Z`Street`, `City`),`State`, `ZIP`, `Country`), checkbox `Billing address is the same as mailing address`, `Billing address` block (Z`Street`, `City`, `State`, Z`ZIP`),`Country`) and primary action `Save`.
- **Affected tables/lists**: Nope.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: save the existing input through the profile dropdown `User settings -> Profile`; do not add a separate top-level sidebar item or change the global search/topbar.
- **UI alternatives that require harmonization**: No; the owner has selected structured US address components.
- **Selected and agreed decision**: agreed entry point `User Settings -> Profile`, one section `Contact Information`, primary action `Save`,Checkbox to match billing with mailing. `Mailing address` and `Billing address` are shown as `Street` structured fields.`City`, `State`, `ZIP`, `Country`; with checkbox enabled, the individual billing block is disabled or hidden so thatThe user did not re-enter the billing address.
- **Component style**: use existing `_Layout`, `_Navigation`, `_TopNavbar`, `wrapper wrapper-content`, `ibox`, Bootstrap ZZXPH5ZZ/ZZXPH6ZZ,`form-group`, `form-control`, `btn`, Font Awesome icon for save action if available in local style. Do not add a new UIframework, icon package or frontend build pipeline.
- **Portal UI Conventions**: tabs not required for a single section; destructive actions not available, confirmationdialog is not applicable; success/error save results are shown via standard notification stack (ZZXPH0ZZ/ZZXPH1ZZ/ZZXPH2ZZ), and fieldvalidation - inline next to the fields.

## User scripts and check *(required)*

### User Story 1 - Open your profile (Priority: P1)

The user opens `User Settings -> Profile` and sees a contact information form filled with the current stored values of his account.

**Why is this a priority?**: This is the entry point of the feature; without properly loading current data, the user cannot safely update the profile.

**Independent verification**: Authorize the test user, open dropdown `User settings`, select `Profile` and check the visibility of the header, section `Contact Information` and current profile values.

**Acceptance scenarios**:

1. **Dano.** The user is authorized, ** when ** he selects `User Settings -> Profile`, ** then ** Portal opens the profile page only for the current user.
2. **Dano.** The user already has saved `UserProfile`, ** when** the page opens, **then** the contact information fields show the saved values.
3. **Dano.** The old user does not have a `UserProfile` string, ** when** the page opens, ** then** Portal shows an empty form and allows you to create a profile when saved.

---

### User History 2 - Save contact information (Priority: P1)

The user enters or changes first name, last name, business name and address data, clicks `Save` and receives clear confirmation of the result.

**Why is this a priority?**: This is the main value of the feature - the user independently maintains the data of his account up to date.

**Independent verification**: Change all form fields, save, reload the page and make sure the values are saved and belong only to the current user.

**Acceptance scenarios**:

1. **Dano.** The user is on the `Profile` page, ** when** he enters valid values and presses `Save`,**Then ** Portal saves data and shows success notification without disclosing excess PII in URLs or logs.
2. **Dano.** The value of the field exceeds the permissible length or does not pass the agreed validation ** when** the user clicks`Save`, **then** the data is not stored, and the form shows inline errors and saves the entered values forcorrection.
3. **Dano.** The user saves empty optional fields, ** when * validation passes, ** then * Portal saves empty values as no data, without substituting fictitious placeholders.

---

### User History 3 - Use billing address the same as mailing (Priority: P1)

The user notes that the billing address coincides with the mailing address, so as not to enter the same address twice.

**Why is this a priority?**: This is explicitly stated in the requirement and reduces the amount of manual input in the contact profile.

**Independent verification**: fill in the mailing address, enable checkbox, save, reload the page andmake sure that the effective billing address matches the mailing; then turn off the checkbox and save the separate billingaddress.

**Acceptance scenarios**:

1. **Dano.** checkbox `Billing address is the same as mailing address` is enabled, ** when ** the user saves the profile, ** then ** billing address is considered equal to the mailing address and a separate billing address entry is not required.
2. **Dano.** Checkbox is turned off, ** when ** the user enters a separate billing address and saves the profile, ** then ** Portal stores and shows the billing address separately from the mailing address.
3. **Dano.** Checkbox is enabled and the user changes the mailing address, ** when ** he saves the profile, ** then ** effective billing address is updated along with the mailing address.

### Border cases

- Older accounts, where `UserProfile` was not created or partially created, should receive create-on-save behavior without error.
- The user may not open, modify or save the profile of another Identity user through manual substitution of route/form values.
- Too long a name, business name or address is blocked by server-side validation and does not result in database truncation.
- In case of a saving error, the database should not receive a partially updated state of one profile.
- Double submit forms must not create duplicate `UserProfile` for one `IdentityUser.Id`.
- If checkbox same-as-mailing is enabled, the UI should not require a separate billing address.
- If the checkbox is turned off after the previously enabled state, the user should see the opportunity to enter a separate billing address.
- Notification stack must not overlap primary action or field validation on ZZXPH0Z

## Requirements * (required)*

### Functional requirements

- **FR-001**: The system MUST provide authenticated Portal user access to the `Profile` page through the existing `User Settings -> Profile` menu.
- **FR-002**: The `Profile` page MUST show the `Contact Information` section with the fields `First Name`, `Last Name`, `Business Name`, `Mailing address`(Z`Street`, `City`, `State`, `ZIP`, `Country`), checkbox `Billing address is the same as mailing address` and ZZXPH12Z (Z`Street`, `City`, `State`),`ZIP`, `Country`.
- **FR-003**: The system MUST download and display contact information only for the current Identity user.
- **FR-004**: The system MUST allow you to create a missing `UserProfile` for the current user when you first save the profile.
- **FR-005: The system MUST store contact information changes for the current user after a successful server-side validation.
- **FR-006**: `First Name` and `Last Name` remain optional profile fields with a maximum length of 150 characters each, unless the owner specifies more stringent rules.
- **FR-007**: `Business Name` remains an optional profile field with a maximum length sufficient for a conventional US business name; a specific limit is fixed in planning and Database schema.
- **FR-008**: Address fields MUST use the structured US format `Street`, `City`, `State`, `ZIP`,`Country`; all components remain optional, but must undergo server-side validation at maximum.length, `State` as US state/province text or code and `ZIP` as US ZIP/ZIP+4-compatible value.
- **FR-009**: If checkbox same-as-mailing is enabled, the system MUST treat the billing address as the mailing address and not require a separate billing address.
- **FR-010**: If checkbox same-as-mailing is turned off, the system MUST allow you to save a separate billing address.
- **FR-011**: After successful saving, the system MUST show the success notification through the standard notification stack and re-show the saved values.
- **FR-012**: In a validation or persistence error, the system MUST show the inline/user-facing error without losing the input data.
- **FR-013**: Feecha MUST NOT change email, password, login providers, tariff/subscription, payment methods, invoices or ChatWebApp behavior.

### Authorization and security

- **AUTH-001**: Only authenticated users can access `Profile` through ASP.NET Core Identity; anonymous users are redirected to login flow.
- **AUTH-002**: All POST/state-changing profile saving actions require antiforgery validation and server-side validation.
- **AUTH-003: Profile saving is performed only for the current `UserManager.GetUserId(User)`; form values cannot override owner `UserId`.
- **AUTH-004**: Operations with Identity user/roles do not change; the feature does not add custom password hashing, manual auth cookies or role management.
- **AUTH-005**: Profile contact information is PII; Serilog events should not write raw address, full first/last/business name or other unnecessary personal meanings.
- **AUTH-006: Validation errors should not disclose the presence or data of another user.

### Data and models

- **Substances**: existing `UserProfile` is extended by contact information attributes: `FirstName`, `LastName`, `BusinessName`,`MailingStreet`, `MailingCity`, `MailingState`, `MailingZip`, `MailingCountry`, `BillingAddressSameAsMailing`, `BillingStreet`, `BillingCity`, `BillingState`, `BillingZip`, ZZZXPH14Z,`UpdatedUtc`.
- **Changes to ApplicationDbContext/EF Core models**: runtime model/mapping updates are required for new `UserProfile` fields; EF Core is used only as runtime access to the `Database` scheme, without EF migrations.
- **Source of business data**: Common MS SQL database via EF Core runtime access in `Portal`.
- **Business settings/tariffs/limits**: There are no new business-managed settings, tariffs or quota rules.
- **File configuration**: There are no new `.env` variables, secrets, or business file configurations.

### Database and Database Project

- **Affected Database Project Objects**: `Database/dbo/Tables/UserProfile.sql` and corresponding incorporation into `Database.sqlproj`, if required; no additional tables/views/procedures is expected.
- **Expected schema diff**: additive columns for `BusinessName`, `MailingStreet`, `MailingCity`, `MailingState`, `MailingZip`, `MailingCountry`, `BillingAddressSameAsMailing`,`BillingStreet`, `BillingCity`, `BillingState`, `BillingZip`, `BillingCountry` and nullable ZZXPH12Z; existing `FirstName`, `LastName`, `UserId`This is done without destructive changes.
- **Transfer/backfill/cleanup of data**: existing rows receive nullable/default values; mass backfill addresses are not required.
- **Risks of deleting/changing existing data**: Destructive changes are not allowed; the main risk is incorrect schema sync, which may affect existing ZZXPH0ZZ/ZZXPH1ZZ or `UserId`.
- **Remote target database for sync**: development/test MS SQL target used by the current Portal/compose environment; production sync is outside the current task and requires separate confirmation/backup.
- **Checking plan after schema sync**: check for new nullable/default columns, safety of existing `UserProfile` rows,No EF migrations, create/update smoke for current user profile and no duplicate profile rows per user`UserId`.

## Observations and errors

- **Logated events**: profile page opened, profile save requested, profile save succeeded, validation failed, missing profile created, unauthorized/forbidden profile access attempt, database save failure.
- **User errors**: inline field validation; notification stack for save success/error; understandable message in case of a temporary save error with a suggestion to try again.
- **Developer/operational errors**: missing/duplicate `UserProfile`, database schema mismatch, save exception and antiforgery/authorization failures are logged via Serilog with user id/correlation id, but without raw address/name/business PII.

## Success criteria * (required)*

### Measurable results

- **SC-001**: An authorized user can open `User Settings -> Profile` and see the `Contact Information` form in 2 clicks or less from the authorized Portal shell.
- **SC-002**: In desktop viewport, the user can complete and save all contact information fields in one form.The fields and primary action are not hidden, overlaid or require you to go to another page.
- **SC-003**: 100% of successful saves in verified scenarios are saved after reloading the page.
- **SC-004**: 100% of attempts to save a profile on behalf of another user are blocked by the server-side.
- **SC-005**: In desktop and mobile UI there is no horizontal overflow, overlap validation messages, notification stack and primary action.
- **SC-006**: When checkbox same-as-mailing is enabled, the user does not enter the billing address again, and the effective billing address coincides with the mailing address after saving.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal.sln`.
- **Backend checks**: add/update `Portal.Tests` for profile load/save, create missing profile, owner scoping, optional/maxlengthvalidation, same-as-mailing behavior, separate billing behavior when turned off checkbox, no EF migrations and Databaseschema alignment.
- **UI checks**: add `Portal.UiTests/FB-035-user-profile-settings.cs`; cover the `User Settings -> Profile` transition, form visibility, save success notification, inlinevalidation, same-as-mailing toggle behavior, reload persistence, desktop/mobile no overlap; browser run onlyvia common `Portal.UiTests/UiBrowserLauncher.cs`.
- **Launching UI tests**: check the `GET http://localhost:64921/Chats`; if the Portal is not running, raise the `docker compose -f Util/docker-compose.yml up --build -d` stack, wait for the `/Chats`, run the `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB035`, then stop the compose stack if it was raised only for the test.
- **Testing `.env.example`**: The feature does not add external connections/integrations.
- **Database checks**: schema compare/sync for `UserProfile`, additive-only diff check, no EF migrations, smoke insert/update/select for the current user profile, check no duplicate rows per `UserId`.

## Assumptions

- All contact information fields are considered optional in the current profile setup because the user has asked for the ability to specify data, rather than the mandatory onboarding gate.
- `User Settings -> Profile` stands for the existing profile dropdown in the shared sidebar/header context, not the new top-level sidebar.
- Each Identity user must have no more than one `UserProfile`; older accounts without a profile bar are supported by create-on-save.
- Address verification, normalization against postal services, tax-specific billing data and payment provider customer profile are not included in FB-035.
- Team/company-wide account profile is deferred to a separate post-MVP/backlog item.
