# Study: FB-039 Email of current user in nav-header

## Solution: take the displayed email from the current ASP.NET Core Identity user

**Justification**: The requirement refers to the current user’s email, not the display name from the profile. SharedYou can use the existing Identity context of the current authenticated request. Preferred sourceof truth for UI label - `IdentityUser.Email`; fallback is allowed only on authenticated identity name, so that the UI does not fall or fallI went back to the demo placeholder.

**Alternatives considered**:

- `User.Identity.Name` as a single source is simpler, but it is a username claim, not strictly email.
- `UserProfile.FirstName/LastName` - contradicts the owner's request and pulls profile data dependency.
- Hardcoded test email or config value violates current-user contract and privacy/security expectations.

## Solution: Keep the existing ZZXPH0ZZ/ZZXPH1ZZ layout

**Justification: spec expressly limits the change to replacing `Username` with email. `UILib/layouts.html`, `UILib/profile.html` and `UILib/profile_2.html` useInspinia ZZXPH4ZZ/role/settings pattern: upper bold identity line and lower muted role/settings line with caret. So changeDropdown, sidebar, route or CSS structure is not required.

**Alternatives considered**:

- Add a new topbar account label - extends the navigation scope and requires a separate UI matching.
- Transfer email to muted `User settings` line - impairs the visibility of identity cue and changes the consistent text of `User settings`.
- Add avatar/name formatting - no need and creates new data/display decisions.

## Solution: Cover feature-specific Playwright UI test

**Justification**: the change affects the shared UI shell, so the constitution requires a Playwright UI regression in the`Portal.UiTests`. The test must enter under `PORTAL_UI_EMAIL`, open the authorized page, check `.nav-header .profile-element .font-bold`, make sure that there is no literal`Username`, open dropdown and check existing actions. Browser should run through `UiBrowserLauncher`.

**Alternatives considered**:

- Razor/build check does not confirm authenticated rendered DOM and dropdown behavior.
- Backend unit test is not suitable for shared Razor partial without disproportionate test harness.
- Manual verification without automated UI regression violates Portal UI verification policy.

## Solution: Do not change the Database project, EF models and runtime logging

**Justification: The email is already stored in the existing ASP.NET Core Identity model. Ficha only displays the existingThe current user's value in the already-authenticated UI. New tables, columns, business settings, env variables orNo runtime logs.

**Alternatives considered**:

- Add a separate display field email/profile setting - duplicates Identity data and requires schema workflow without business need.
- Logistic rendered identity value is redundant and can record PII without utility.
