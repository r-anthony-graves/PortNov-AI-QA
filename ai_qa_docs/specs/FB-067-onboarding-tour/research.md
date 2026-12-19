# Research: Onboarding tour

## Decision 1: UI pattern and assets

**Decision**: Use the Bootstrap Tour-style popover/backdrop pattern shown in `UILib/tour.html`, with owner-approved local plugin assets vendored into `Portal/wwwroot/lib/bootstrapTour/` and a scoped Portal adapter script `Portal/wwwroot/js/portal-onboarding-tour.js`.

**Rationale**: The owner explicitly selected `UILib/tour.html` and approved using its local Bootstrap Tour plugin assets as static Portal assets. This matches the existing INSPINIA/Bootstrap visual language and does not require a package manager, new framework or frontend build pipeline.

**Alternatives considered**:

- Custom Bootstrap popover sequence: less asset copying, but more bespoke state/navigation/backdrop behavior to maintain.
- npm/browser package install: unnecessary for the current static asset workflow and would introduce a new dependency path.
- DB-backed tour content: rejected because the requested future localization maps to `.resx`, and the project already deprecates DB-backed inline-help content for localized UI text.

## Decision 2: Localizable tour content

**Decision**: Store tour titles, body text and button labels in `Portal/Resources/OnboardingTourResources.resx` behind a marker class such as `Portal.OnboardingTourResources`.

**Rationale**: `Program.cs` already configures localization with `ResourcesPath = "Resources"`. The FB-063 inline-help resource-backed pattern is the current canonical direction for localizable UI copy. Missing or empty resources must fail closed by omitting affected steps rather than displaying raw keys.

**Alternatives considered**:

- JSON/YAML config: easier to parse client-side, but weaker fit for .NET localization and future culture-specific `.resx` files.
- SQL content table: useful for runtime-editable content, but not required and explicitly out of scope.

## Decision 3: Progress and opt-out state

**Decision**: Persist only per-user tour state in SQL:

- `OnboardingTourState` for enrollment, global disable and completion timestamps.
- `OnboardingTourStepState` for per-page/per-step `ShownUtc` records.

**Rationale**: The app must know whether a new user is enrolled, whether the user clicked `End Tour`, and which steps have already rendered. This is user state, not localizable copy, so SQL/EF is appropriate. A step is marked shown when the popover successfully renders, matching clarification Q1.

**Alternatives considered**:

- Browser localStorage/cookie: cannot reliably follow the user across browsers/devices and is easy to lose.
- Single JSON blob column: quick, but makes constraints, idempotency and targeted tests weaker.

## Decision 4: New-user enrollment

**Decision**: Enroll users at account creation time through an idempotent onboarding service. Cover both password registration in `Register.cshtml.cs` and external-login account creation in `Login.cshtml.cs`. Existing accounts without enrollment rows are not automatically enrolled.

**Rationale**: Clarification Q2 defines "new user" as account creation. Enrollment row existence cleanly distinguishes users created after this feature from older users. The service must be called only after successful Identity user creation and must remain consistent with registration rollback/error handling.

**Alternatives considered**:

- Infer newness from first login timestamp: existing user data may not have reliable first-login state and risks enrolling old users.
- Backfill all existing users: explicitly out of scope and potentially disruptive.

## Decision 5: Runtime API contract

**Decision**: Add an authenticated `OnboardingTourController` with a read endpoint for the current page and antiforgery-protected POST endpoints for `StepShown` and `EndTour`.

**Rationale**: Server-side state, resource localization and owner scoping are simpler and safer when the server returns only currently eligible steps for the current user. State-changing calls must validate known keys and mutate only the current user's rows.

**Alternatives considered**:

- Fully render the tour into the layout: simpler for static copy, but harder to defer hidden/missing anchors and update state asynchronously.
- Open unauthenticated endpoints: rejected; tour state is user-specific.

## Decision 6: Page ordering and deferral

**Decision**: Treat the tour as ordered page groups:

1. `portal-shell`: sidebar `Chat Templates`.
2. `chat-templates-index`: top `New template`.
3. `chat-template-create`: `Title`, `Dialog initiator`, `Opening message`.

If the global `portal-shell` step is still pending, it has priority on the first eligible authenticated page. Page-specific steps are returned after earlier page groups have no pending visible steps. If an anchor is missing, hidden or disabled, do not mark it shown; leave it eligible for a later visit.

**Rationale**: This preserves the requested first-login cue and keeps `/Chats` as a single-step page unless the first sidebar step is still pending. It also prevents misleading CTA guidance when `New template` is disabled.

## Decision 7: Test strategy

**Decision**: Add backend tests for enrollment/state/resource behavior and feature-specific Playwright tests in `Portal.UiTests/FB-067-onboarding-tour.cs`.

**Rationale**: This feature touches Identity creation, SQL state, localized UI copy and browser behavior. Backend tests cover service/controller/resource contracts; UI tests cover the actual tour placement/buttons/backdrop and desktop/mobile layout expectations. Playwright tests must use `UiBrowserLauncher`.
