# Study: FB-035 User profile settings

## Solution: Maintain the existing route `/Profile/Main`

**Justification**: The `User Settings -> Profile` menu already points to `/Profile/Main`, and spec explicitly asks you to implement a profile through this input. Save the route reduces the risk of regression in shared navigation and does not require a new sidebar/topbar solution.

**Alternatives considered**:

- The new route `/Profile` is cleaner as a URL, but requires additional navigation decision or redirect.
- Identity Area manage pages is closer to account management, but the current Portal uses MVC/Razor Views and shared authorized layout.

## Replace placeholder controller with DI-backed MVC flow

**Justification**: the current `ProfileController.Main` creates a test `UserProfile`, causes instance `Save()` and does not restrict accessCurrent Identity User. The planned controller must be `[Authorize]`, receive the current user id from Identity claims/UserManager,Use the service for load/save and return Post-Redirect-Get after successful saving.

**Alternatives considered**:

- Leaving logic in the controller is possible for a small shape, but less covers focused backend tests and fixes the current anti-pattern.
- Razor Pages Under Identity - Overly changes the structure of the feature and layout context.

## Solution: Use structured US address columns in `UserProfile`

**Justification**: Owner has selected `Street`, `City`, `State`, `ZIP`, `Country` for mailing and billing.This model is easier to validate, show in shape and reuse in future billing/account scenarios without parsing.multi-line text.

**Alternatives considered**:

- One textarea field per address is faster for an MVP, but the owner chose a structured option.
- A separate `UserProfileAddresses` table is useful for multiple addresses and history, but the current scope requires exactly mailing/billing for a single profile.
- JSON column - degrades schema compare/validation clarity and does not correspond to the current SQL project style.

## Solution: store `BillingAddressSameAsMailing` and clear billing columns with checkbox enabled

**Justification**: checkbox is user intent and effective billing address with checkbox enabledMust match with mailing. While maintaining the on state, service installs `BillingAddressSameAsMailing = true` and cleans `BillingStreet/City/State/Zip/Country`,Do not store stale billing PII that is not used.

**Alternatives considered**:

- Copying mailing values into billing columns is easier to read SQL, but creates duplication and risk of out-of-synchronization.
- Saving the former separate billing in hidden columns is more convenient with random toggle, but stores irrelevant PII and complicates reasoning.

## Add a unique index to `UserProfile.UserId`

**Justification**: The spec and the existing bootstrap flow assume one profile per Identity user. Unique index on `UserId` plus owner-scoped service protects against duplicate rows at double submit and create-on-save race.

**Alternatives considered**:

- Application-level ZZXPH0ZZ/transaction does not protect against competitive insert without database constraint.
- The new profile identity key instead of the current `Id` is destructive for the existing table.

## Solution: all profile fields optional, but validated when completed

**Justification**: User story describes the ability to specify data, not the mandatory onboarding gate. Optional fieldsAllows old and new users to save a profile in parts. Validation focuses on max length and ZIP format.when the ZIP is full.

**Alternatives considered**:

- Required full address - increases friction and goes beyond the current scope.
- External address verification is out of scope and requires a new provider/config/security solution.

## Solution: notifications via TempData and shared notification stack

**Justification**: `docs/Portal-UI-Conventions.md` requires standard notification stack instead of page-width banners. Profile save uses redirect-after-POST, so ZZXPH1ZZ/ZZXPH2ZZ corresponds to the existing Portal pattern.

**Alternatives considered**:

- Inline page success banner - Prohibited by project convention.
- Native `alert()` Prohibited by Project Convention
