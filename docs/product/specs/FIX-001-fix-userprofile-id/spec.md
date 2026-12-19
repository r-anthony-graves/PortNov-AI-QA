# Specification of the bug: Email confirmation drops when creating UserProfile

**Feature Branch**: `004-fix-userprofile-id` (legacy; canonical new bugfix branch name: `FIX-001-fix-userprofile-id`)  
**Created.**: 2026-04-29  
**Status**: Draft  
**Input description**: "A bug in the user registration process: after receiving a link when attempting to confirmEmail is an unhandled exception. SqlException: Cannot insert the value NULL into column 'Id', table 'Zportal.dbo.UserProfile';column does not allow nulls. INSERT fails. DbUpdateException occurs in Portal.Areas.Identity.Pages.Account.ConfirmEmailModel.CreateUserProfileAsync at SaveChangesAsync.

## Purpose and boundaries

- **Purpose of the user script**: The new user must successfully confirm the email link after registration, get the created platform profile and the user role without the raw exclusion page.
- **Outside the region**: Change the registration form, change the text confirmation email, Google OAuth, SMS OTP, billing, transfer legacy secrets, full profile management, change the navigation of the Portal.
- **User roles affected**: Guest with an unconfirmed account, a confirmed user of the platform
- **BRD compliance**: The patch supports `docs/Product.Name-BRD.md` section 5.1 "Authentication" and user story US-001 from section 6.1, where the user must create an account with an email confirmation.
- **backlog correspondence**: The fix relates to `docs/Feature-Backlog.md` item `FB-003: Authentication and Account` as a blocker for the current registration/email confirmation flow.
- **MVP/US market/out-of-scope check**: The bug blocks MVP registration for the U.S. market because the user cannot complete the activation of the account and get to Portal.

## Current defect

- **Observable behavior**: After clicking confirmation link Portal shows Developer Exception Page with `SqlException: Cannot insert the value NULL into column 'Id', table 'portal.dbo.UserProfile'; column does not allow nulls. INSERT fails.`
- **Failure point**: `Portal.Areas.Identity.Pages.Account.ConfirmEmailModel.CreateUserProfileAsync(IdentityUser user)` causes the preservation of the new `UserProfile`, after which EF Core receives the `DbUpdateException`.
- **Probable reason for local analysis**: runtime EF-model `UserProfile.Id` looks like a numerical key generatedthe default application/DB, but the Database project object `Database/dbo/Tables/UserProfile.sql` specifies `[Id] INT NOT NULL PRIMARY KEY` without `IDENTITY`. As a result, insertA new `UserProfile` without an explicit `Id` cannot pass into MS SQL.
- **Impact on the user**: The email can be confirmed before the crash, but the profile and user role are not reliably created; the user sees a technical error and does not receive an understandable confirmation result.

## UI, navigation and coordination * (required for UI changes) *

- **Pages affected**: The existing Razor Page `Identity/Account/ConfirmEmail`.
- **Shapes affected**: Nope.
- **Affected tables/lists**: Nope.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: Nope.
- **Selected and agreed decision**: Save the current email confirmation page; the fix does not add new UI elements or change navigation.
- **Component style**: Current `_AccountLayout`, Razor Pages, Bootstrap/INSPINIA remain unchanged.

## User scripts and check *(required)*

### User Story 1 - Successful email confirmation after registration (Priority: P1)

A new user registers, receives a confirmation link, opens a link, and sees a successful email confirmation without a raw exception.

**Why is this a priority?**: The bug completely blocks the basic path of registration and activation of the account.

**Independent verification**: register a new unique email, open a confirmation link, make sure that the confirmation page opens normally, and the associated `UserProfile` is created in the database.

**Acceptance scenarios**:

1. **Dano.** new unconfirmed Identity user and valid confirmation link, ** when** the user opens the link,**Then** the email is confirmed, exactly one `UserProfile` is created with `Id` and `UserId` filled, the role is assigned`user`, and the page does not show a raw exception.
2. **Dano.** the user reopens the validation link already used, ** when** the handler checks the profile, **then** the system does not create a duplicate of `UserProfile` and does not fall due to a key conflict.

---

### User Story 2 - Diagnosable error in a profile failure (Priority: P2)

If the creation of a profile or assignment of a role still fails due to the state of the data or database, the user receives a secure message, and the development team sees the diagnosable error without secrets.

**Why is this a priority?**: Registration must be reliable and operation must quickly see the cause of the failure without disclosing personal data beyond the required minimum.

**Independent verification**: Simulate a profile saving conflict/error and check that there is no Developer Exception Page in the user script, and the technical reason falls into Serilog without confirmation token and secrets.

**Acceptance scenarios**:

1. **Dano.** The database temporarily rejects the creation of a profile ** when** the user opens a valid confirmation link,**Then the user sees an understandable message about the inability to complete the account setting, and the error eventIt's logged in for diagnostics.

### Border cases

- Confirmation link is corrupted, expired or refers to a non-existent user.
- `UserProfile` already exists for this `UserId`.
- The `user` role is missing and must be created during the confirmation process.
- The `user` role has already been assigned to the user.
- A remote target base schema is different from a data base project or a local schema.

## Requirements * (required)*

### Functional requirements

- **FR-001**: The system MUST successfully complete email confirmation for a new registered user without `SqlException` when creating `UserProfile`.
- **FR-002**: The system MUST ensure that the new `UserProfile` receives a non-zero unique `Id` compatible with the MS SQL circuit and EF Core model.
- **FR-003**: The system MUST create no more than one `UserProfile` for one `IdentityUser.Id`.
- **FR-004**: The system MUST assign a `user` role after successful email confirmation and not fall if the role already exists or has been assigned.
- **FR-005**: The system MUST retain the current behavior of `RequireConfirmedAccount`: the user cannot log in until the email is confirmed.
- **FR-006**: The system MUST show the user a secure confirmation result, rather than a raw exclusion page, for known bootstrap profile errors.

### Authorization and security

- **AUTH-001**: The `ConfirmEmail` page remains available to anonymous users only via the standard Identity confirmation link.
- **AUTH-002**: Email confirmation and user/role operations continue through ASP.NET Core Identity APIs.
- **AUTH-003**: Confirmation token, connection strings, SMTP secrets and personal data beyond user id/email are not logged for diagnosis.

### Data and models

- **Substances**: `IdentityUser`, `UserProfile`, `AspNetRoles`, `AspNetUserRoles`.
- **Changes to ApplicationDbContext/EF Core models**: The mapping `UserProfile.Id` must be matched to the actual Database project scheme if the selected fix changes the key generation method or key configuration.
- **Source of business data**: Common MS SQL database via EF Core and ZZXPH0Z Core Identity store.
- **Business settings/tariffs/limits**: Nope.
- **File configuration**: There are no new settings or secrets.

### Database and Database Project

- **Affected Database Project Objects**: `Database/dbo/Tables/UserProfile.sql`; possibly runtime mapping `Portal/Data/ApplicationDbContext.cs`.
- **Expected schema diff**: `dbo.UserProfile.Id` must be brought to a consistent method of generating a unique key.Preferred expected diff for the current model: make `Id` an auto-generated numeric key in Databaseproject, e.g. via `IDENTITY`, or explicitly fix another agreed key strategy across all layers.
- **Transfer/backfill/cleanup of data**: For existing `UserProfile` strings, it is necessary to check the uniqueness and occupancy of `Id`; if the table already contains data, the schema sync must be planned without losing profiles.
- **Risks of deleting/changing existing data**: Changing the primary key generation may require re-creating the table or carefully schema compare; losing `UserProfile` is not acceptable.
- **Remote target database for sync**: The same target MS SQL database `portal`, which is used by Portal in the verification/deployment environment.
- **Checking plan after schema sync: schema compare should show only the expected change in `dbo.UserProfile.Id`; after syncyou need to register with a new email, confirm the link and check the line `UserProfile` with non-zero `Id` andcorrect `UserId`.

## Observations and errors

- **Logated events**: successful email confirmation, successful `UserProfile` bootstrap, role assignment result, profile bootstrap failure with user id correlation.
- **User errors**: Success status is shown at the standard confirmation; bootstrap profile error is showna secure message about the inability to complete the account setting and please repeat later or contact us for support.
- **Developer/operational errors**: `UserProfile` save exceptions are logged structured through Serilog without confirmation token, password, SMTP secrets or connection string.

## Success criteria * (required)*

### Measurable results

- **SC-001**: 100% valid confirmation link registrations are completed without an unprocessed exception on the confirmation page.
- **SC-002**: In 100% successful verification confirmations, exactly one `UserProfile` string is created with a nonzero `Id` and `UserId` equal to `AspNetUsers.Id`.
- **SC-003**: Reopening the confirmation link does not create duplicate profiles and does not result in a primary key/null key error.
- **SC-004**: The schema check confirms that the Database project and runtime EF model do not differ in the generation of the `UserProfile.Id` key.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore`; complete `dotnet build Portal.sln` is tested separately in an SSDT environment for `Database.sqlproj`.
- **Backend checks**: add or perform tests/checks for `ConfirmEmailModel` happy path, existing profile path and failure path profile; check that `UserProfile.Id` is generated correctly.
- **UI checks**: manually go through Register -> confirmation email link -> ConfirmEmail page on desktop; make sure that account layout has not changed and the technical error is not displayed to the user.
- **Database checks**: check `Database/dbo/Tables/UserProfile.sql`, schema compare/sync for `dbo.UserProfile`, no EF migrations, insertion of new `UserProfile` in target MS SQL and no data loss for existing profiles.

## Assumptions

- The bug is played on the current `portal.dbo.UserProfile` circuit, where `Id` does not allow NULL and is not generated automatically.
- Correction must be done through the Database project as a source of truth; EF migrations are not used.
- The bug belongs to the current FB-003 scope and does not require new UI/navigation solutions.
- If you already have `UserProfile` strings in the target database, you need to save them at schema sync.
