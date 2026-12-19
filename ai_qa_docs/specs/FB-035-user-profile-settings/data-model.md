# Data model: FB-035 User profile settings

## Substance: UserProfile

Database table: `dbo.UserProfile`

Purpose: Contact profile of one authenticated Portal user.

Fields:

- `Id` `int identity` primary key, an existing generated key.
- `UserId` `nvarchar(450)` required, one profile on `AspNetUsers.Id`.
- `FirstName` `nvarchar(150)` nullable.
- `LastName` `nvarchar(150)` nullable.
- `BusinessName` `nvarchar(200)` nullable.
- `MailingStreet` `nvarchar(200)` nullable.
- `MailingCity` `nvarchar(100)` nullable.
- `MailingState` `nvarchar(50)` nullable.
- `MailingZip` `nvarchar(10)` nullable.
- `MailingCountry` `nvarchar(100)` nullable.
- `BillingAddressSameAsMailing` `bit` required, default `1`.
- `BillingStreet` `nvarchar(200)` nullable.
- `BillingCity` `nvarchar(100)` nullable.
- `BillingState` `nvarchar(50)` nullable.
- `BillingZip` `nvarchar(10)` nullable.
- `BillingCountry` `nvarchar(100)` nullable.
- `UpdatedUtc` `datetime2` nullable; service sets the current UTC timestamp at a successful create/update, and existing rows can remain null until the next profile save.

Links and limitations:

- Business one-to-one with `AspNetUsers` via `UserId`.
- Add `UX_UserProfile_UserId` unique index/constraint to prevent duplicate profile rows for a single Identity user.
- If Database project data checks pass, add FK `UserId -> dbo.AspNetUsers(Id)` without cascade delete; if existing remote data has orphan rows, sync must be locked until agreed cleanup.

Validation:

- `FirstName`: optional, max 150.
- `LastName`: optional, max 150.
- `BusinessName`: optional, max 200.
- `Street`: optional, max 200.
- `City`: optional, max 100.
- `State`: optional, max 50; adopts US state/territory code or text name.
- `ZIP`: optional; if filled, must conform to the US ZIP or ZIP+4 format (`12345` or `12345-6789`), max 10.
- `Country`: optional, max 100; UI default may show `United States`.
- If `BillingAddressSameAsMailing = true`, billing fields are optional and service clears stored billing columns when stored.
- If `BillingAddressSameAsMailing = false`, billing fields are stored separately and validated under the same address rules.

Life cycle:

```text
Missing.
  GET /Profile/Main shows an empty shape
  POST with a valid form creates UserProfile for current UserId

There is.
  GET /Profile/Main downloads the current user fields
  POST with valid form updates the same line
  POST with non-valid returns form with inline validation errors
```

Competitiveness/idempotence:

- Service uploads the profile to current `UserId`, never to user-supplied owner id.
- Create-on-save must handle duplicate insert race via reload existing profile or safe error; unique index remains the final protection.
- Double submit must not create more than one string for the same `UserId`.

Logging boundaries:

It is allowed to log:

- user id, profile id, operation name, validation failure category, database failure category, correlation context.

It is forbidden to log:

- raw first/last name, business name, street/city/ZIP/country, full address payload, antiforgery tokens.

## Value Object: UserProfileAddress

Designation: view/service shape for structured address block.

Fields:

- `Street`
- `City`
- `State`
- `Zip`
- `Country`

Rules:

- All fields are optional.
- `IsEmpty` is true when all fields are blank.
- `NormalizeForSave` cuts whitespace and turns blank strings into null.
- ZIP validation only starts when `Zip` is not blank.

## View Model: ProfileFormViewModel

Purpose: Razor form model for `Profile/Main`.

Fields:

- `FirstName`
- `LastName`
- `BusinessName`
- `MailingStreet`
- `MailingCity`
- `MailingState`
- `MailingZip`
- `MailingCountry`
- `BillingAddressSameAsMailing`
- `BillingStreet`
- `BillingCity`
- `BillingState`
- `BillingZip`
- `BillingCountry`

UI behavior:

- `BillingAddressSameAsMailing` is enabled by default for missing profiles.
- When checkbox is enabled, billing address controls are disabled or hidden and optional.
- When checkbox is turned off, billing controls become editable and validated independently.
- Successful POST redirects to GET and displays standard notification stack.
- The invalid POST returns the same view with field errors from `ModelState` and saves the entered values.

## Database synchronization checks

Before schema sync:

- Check duplicate `UserProfile.UserId` rows.
- Check null/blank `UserProfile.UserId` despite the current NOT NULL schema.
- If FK is added, check orphan `UserProfile.UserId` values not present in `AspNetUsers.Id`.
- Confirm that generated schema diff additive other than unique index/FK constraints.

After schema sync:

- New columns exist with expected nullable/default definitions.
- `UX_UserProfile_UserId` rejects duplicate rows.
- Existing values of `FirstName`, `LastName`, `UserId`, `Id` remain intact.
- Insert/update/select smoke is now available for current Identity user.
