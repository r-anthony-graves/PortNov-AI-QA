# Fetch specification: Onboarding tour

**Feature Branch**: `FB-067-onboarding-tour`  
**Created.**: 2026-07-22  
**Status**: Draft  
**Input description**: "It is necessary to implement the functionality of the onboarding tour; as a UI solution to focus on the Internet.UILib/tour.html; the tour appears automatically for the newly registered user and is deactivated after showing on thethe page or after the user has disabled; each element of the tour has an End Tour and OK;elements, show Prev/Next as in UILib; button order: Prev/Next left, OK right, on the new End Tour lineOrange warning style; after login the first hint next to Chat Templates: Configure your first chat template;Chat Templates page prompt on New template: Create new chat template; Create prompts for Title page,Bot initiator and Opening message with an example of good greeting; tours should be prepared for future localization via resx.

## Purpose and boundaries

- **Purpose of the user script**: A new Portal user gets a short guided tour, which helps to jump to creating the first chat template and fill in the base fields without searching the interface.
- **Outside the region**: full-fledged training academy/FAQ, management UI for tour content editing, tenant/role-specificTour content, manually start a tour from a profile, tours for ChatWebApp, change of registration / confirmation email, newfrontend framework/build pipeline, redesigned by Chat Templates editor.
- **User roles affected**: a new authorized Portal user for whom onboarding enrollment is created when creating an account; existing users do not receive a tour retroactively without owner-approved migration/reset.
- **BRD compliance**: `docs/Product.Name-BRD.md`, Sections 1 Brief Summary, 2 Description of the Problem, 3.1 Main User, 4 ReviewSolutions", 5.2.1 "Basic settings" and 6.2 US-003 "Creating a chat. Ficha improves time-to-first-chat-template for MVPIt does not change the AI/chat runtime.
- **backlog correspondence**: `docs/Feature-Backlog.md`, item `FB-067: Onboarding tour`; the feature complements completed `FB-005`, `FB-059`, `FB-060` and `FB-063` using the current resource-backed approach for localized UI copy.
- **Backlog closeout**: After successful implementation of item `FB-067` in `docs/Feature-Backlog.md` should be upgraded from `[ ]` to `[x]`If the blocker is expected, the item remains open and the blocker is fixed.
- **Bug Backlog Compliance**: Not applicable.
- **Git workflow**: current feature branch `FB-067-onboarding-tour`.
- **MVP/US market/out-of-scope check**: The feature is included in the MVP as self-service onboarding for the main user of the platform.Default copy remains English for the US market, and future localization is provided through resource files. Out-of-scope BRDItems such as native mobile, formal SLA, direct billing and HIPAA-ready workflow are not affected.

## Clarifications

### Session 2026-07-22

- Q: When to consider the tour step shown and no longer show it automatically? A: Mark each step as shown as soon asits popover is successfully rendered; unseen steps remain eligible until they are rendered by the page tour flow.
- Q: How to determine if a user is new and needs to get an onboarding tour? A: Enroll the user intoonboarding tour when a new Portal account is created; show it on the first eligible authenticated page.
- Q: What does `OK` do on a page with multiple tour steps? On a multi-step page, `OK` closes the current popover and immediately shows the next step automatically.

## UI, navigation and coordination

- **Pages affected**: authenticated Portal layout after login; sidebar element `Chat Templates`; `Chat Templates` index page (`/Chats`); `Chat Templates -> Create` page (`/Chats/Create`) inside the existing `Template` tab/editor.Z
- **Shapes affected**: existing form of chat template creation: fields `Title`, `Dialog initiator` with an emphasis on the variant `Bot`, `Opening message`. Validation rules and submit/save actions are unchanged.
- **Affected tables/lists**: The list of chat templates on `/Chats` does not change; the tour only highlights the existing `New template` button.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: No new navigation entries are added. The Sidebar remains the same; the tour uses the existing `Chat Templates` as anchor.
- **UI alternatives that require harmonization**: Nope. The owner clearly chose guided tour by reference `UILib/tour.html` and set the order of the buttons.
- **Selected and agreed decision**: use Bootstrap Tour-style popover/backdrop pattern by `UILib/tour.html`, adapted toThe current INSPINIA/Bootstrap Portal layout. The owner agreed not only the visual pattern, but also the use of local Bootstrap.Tour plugin assets from `UILib/css/plugins/bootstrapTour/` and `UILib/js/plugins/bootstrapTour/` as vendored static assets inside `Portal/wwwroot/lib/bootstrapTour/`; package manager not usedThe demo page is not copied and no new frontend pipeline is added. Each step shows the ZZXPH4ZZ/ZZXPH5ZZ button on the left.When the page has more than one step, `OK` on the right to close the current step; on the multi-step page `OK` immediatelyIt shows the next eligible step, and the single-step page only closes the popover. `End Tour` is displayed separately.a line in warning/orange style for global tour disabling.
- **UILib reference examples**: verified by `UILib/tour.html` for guided tour/popover/backdrop/Prev/Next pattern, `UILib/buttons.html` for Bootstrap button states andwarning action style, `UILib/form_basic.html` for form-group/label placement near `Title`, `Dialog initiator`, `Opening message`, and `UILib/notifications.html` for popoverreadability/placement expectations.
- **Component style**: existing `_Layout`, `_Navigation`, `_TopNavbar`, `wrapper wrapper-content`, `ibox`, Bootstrap grid/form/button classes are retainedand Font Awesome. Tour styles/scripts connect as local Portal assets or existing compatible vendored assets withoutadding a new frontend pipeline.
- **Portal UI Conventions**: `docs/Portal-UI-Conventions.md` is complied with. New tabs, modal dialogs, confirmation dialogs, notification stackMessages or page-width banners are not added; native ZZXPH1ZZ/ZZXPH2ZZ is not used; tour actions should not shift layoutpages.

## User scenarios and verification

### User history 1 - First landmark after login (Priority: P1)

A new user, after logging into Portal, sees the first hint next to the `Chat Templates` sidebar to understand where to start setting up the first AI chat.

**Why is this a priority?**: This is the entrance to the main MVP flow; without it, the user may not understand where chat templates are created.

**Independent verification**: Create a new user, execute the first login, open an authenticated Portal page and verify tour popover anchored to `Chat Templates` with exact text `Configure your first chat template`.

**Acceptance scenarios**:

1. **Dano.** The new user enters the Portal for the first time and the tour is not disabled, ** when** the first authenticated page opens, ** then** next to the sidebar `Chat Templates`, the tour step with the text `Configure your first chat template` is displayed.
2. **Dano.** The single-step tour next to `Chat Templates` is open, ** when** the user clicks `OK`, **then** the current step is hidden and no longer appears automatically for that user on this page.
3. **Dano.** step next to `Chat Templates` is open, ** when** the user clicks `End Tour`, **then** the entire onboarding tour is disabled for that user and does not appear on `/Chats` or `/Chats/Create`.

---

### User Story 2 - Template Creation Tips (Priority: P1)

The new user navigates to `Chat Templates` and sees a prompt on the `New template` button to take the next step toward creating the first template.

**Why is this a priority?**: This is the second step of the main onboarding flow and direct call-to-action.

**Independent verification**: After the first-login step, open `/Chats` for the user without the completed `/Chats` tour state and verify popover anchored to the top `New template` button with text `Create new chat template`.

**Acceptance scenarios**:

1. **Dano.** The new user has not disabled the tour and has not yet seen the `/Chats` step, ** when** he opens `Chat Templates`, **then** the `New template` button is highlighted tour popover with text `Create new chat template`.
2. **Dano.** `Chat Templates` has one tour step, ** when** it is shown, **then** controls contain `OK` and `End Tour`, but do not show disabled or irrelevant ZZXPH3ZZ/ZZXPH4ZZ.
3. **Dano.** The user has already seen the `/Chats` step, ** when ** he reopens `Chat Templates`, ** then ** this step does not appear automatically.

---

### User Story 3 - Tips on Create Page (Priority: P1)

On the chat template creation page, the new user receives prompts for `Title`, ZZXPH1ZZ/Bot and `Opening message`, including an example of good greeting.

**Why is this a priority?**: These fields are the minimum set from which the user starts setting up the first AI chat.

**Independent verification**: open `/Chats/Create` for an eligible new user and verify a multi-step tour with ZZXPH1ZZ/ZZXPH2ZZ, `OK`, `End Tour`, correct anchors and localized default texts.

**Acceptance scenarios**:

1. **Dano.** The new user has not disabled the tour and has not yet completed the Create page steps, ** when ** `/Chats/Create` opens,**Then** the first Create step highlights the `Title` field and explains that it is the internal name of the template.
2. **Dano.** Create tour is open, ** when ** the user clicks `Next`, ** then ** tour goes to step for ZZXPH1ZZ/Bot and explains the choice of bot as the initiator of the dialogue.
3. **Dano.** Create tour is on step `Opening message`, ** when** the user reads the prompt, **then** it contains an example of a good greeting, for example `Hi, thanks for reaching out. I will ask a few quick questions to help us get started.`
4. **Dano.** On the Create page more than one step, ** when** the user clicks `OK` on the not last step, ** then** the current popover closes and the next eligible step is shown automatically.
5. **Dano.** On the Create page more than one step, ** when** any step is displayed, **then** the ZZXPH0ZZ/ZZXPH1ZZ buttons are on the left, `OK` on the right, and `End Tour` on the new line in warning/orange style.

### Border cases

- The user updates the page after the first shown event: the step already shown does not reappear, but the next steps of the same page not yet shown remain eligible.
- The user clicks `End Tour` at any step: all remaining steps of current and future pages become disabled for that user.
- The user already existed before the release: the tour should not suddenly appear without the owner-approved migration/reset policy.
- `New template` disabled due to quota/configuration state: `/Chats` tour step should not show misleading CTA; state remains pending until CTA becomes available or user ends tour.
- Target element missing, hidden collapsed sidebar state or not placed in viewport: tour gracefully skips current step or defers it without breaking page interaction.
- Mobile/narrow viewport: popover/buttons remain readable, do not overlap sidebar/content in a way that blocks navigation, and End Tour remains reachable.
- Missing resource for tour copy: affected step is not shown and resource key is never visible to the user.
- Back/forward navigation between tour pages must not create duplicate popovers or stale backdrop overlays.
- Accessibility: tour controls are keyboard reachable, have accessible labels, can be dismissed without mouse, and focus returns to a sensible page element after close.

## Requirements

### Functional requirements

- **FR-001: SHOULD create an onboarding tour enrollment when you create a new Portal account and automaticallyshow the tour on the first eligible authenticated Portal page if the tour is not completed or disableduser.
- **FR-002**: The system MUST show the first login/sidebar step next to `Chat Templates` with default English text `Configure your first chat template`.
- **FR-003**: The system MUST show `/Chats` step next to top action `New template` with default English text `Create new chat template` when action is available.
- **FR-004**: The system MUST show `/Chats/Create` multi-step tour for `Title`, ZZXPH2ZZ/Bot and `Opening message`.
- **FR-005**: `Opening message` step MUST contain an example of a good greeting: `Hi, thanks for reaching out. I will ask a few quick questions to help us get started.`
- **FR-006**: Each tour step MUST have `OK` and `End Tour`; on single-step pages `OK` closes the currentpopover, while on multi-step pages `OK` closes the current popover and immediately shows the next eligible step.
- **FR-007**: If there is more than one eligible step on the current page, each step MUST show ZZXPH0ZZ/ZZXPH1ZZ navigation controls; if there is one step on the page, ZZXPH2ZZ/ZZXPH3ZZ is not displayed.
- **FR-008**: The order of controls must be: ZZXPH0ZZ/ZZXPH1ZZ on the left, `OK` on the right, `End Tour` on the new line in orange warning style.
- **FR-009: SHOULD record shown state per user as soon as a step popover is successfully rendered, so thatshown step is not auto-shown again to the same user; steps that have not rendered remain eligible
- **FR-010**: The system MUST record global user opt-out when `End Tour` is clicked and suppressed all future onboarding tour steps for that user.
- **FR-011**: Tour content MUST be stored as localizable UI copy through standard `.NET` resources under `Portal/Resources`; missing/empty resources must fail closed by hiding affected step.
- **FR-012**: Tour content MUST NOT be stored as DB-backed editable content, YAML/JSON static config, or tenant/user-managed business settings.
- **FR-013**: Tour state changes MUST NOT change chat template form values, validation state, selected tab, sidebar selection, or create/save/delete behavior.
- **FR-014**: Tour MUST work with existing INSPINIA/Bootstrap/Font Awesome assets and MUST NOT add a new UI framework, icon package, or frontend build pipeline.

### Authorization and security

- **AUTH-001**: Tour UI and tour state APIs are available only to authenticated Portal users under existing Identity authorization.
- **AUTH-002**: State-changing actions for step shown/completed and `End Tour` require server-side owner scoping to the current Identity user and CSRF/antiforgery protection appropriate for Portal POST/AJAX requests.
- **AUTH-003**: User registration/login continues to use standard ASP.NET Core Identity; no custom password handling or role/user management changes are introduced.
- **AUTH-004**: Tour state endpoints must not allow a user to read or mutate another user's onboarding progress.
- **AUTH-005**: Localized tour text must render safely as encoded/plain UI text, without executing HTML/script from resource values.

### Data and models

- **Substances**: `OnboardingTourState` for per-user enrollment/global status (`TourKey`, user identity, enrolled/created timestamp, disabled/completed timestamps); `OnboardingTourStepState` for page/step shown records under the parent tour state (`PageKey`, `StepKey`, timestamps), where user and tour identity are inherited through `OnboardingTourState`.
- **Changes to ApplicationDbContext/EF Core models**: add EF models/DbSet/configuration for onboarding tour user state and step progress; no EF migrations.
- **Source of business data**: MS SQL via EF Core only for per-user state/progress. Tour text is resource-backed UI copy, not business-managed data.
- **Business settings/tariffs/limits**: Nope. Ficha does not introduce tariff rules or runtime-managed business settings.
- **File configuration**: tracked `.resx` default resources for tour text. New secrets, external integrations, connection strings, or `.env.example` variables are not required.

### Database and Database Project

- **Affected Database Project Objects**: add SQL schema objects for onboarding tour user state and step progress, expected as `dbo.OnboardingTourStates` and `dbo.OnboardingTourStepStates` or equivalent owner-approved names captured during planning.
- **SQL security bindings**: SQL users/logins/server principals/role memberships are environment-specific and are not included in `Database.sqlproj`, DACPAC or schema sync.
- **Expected schema diff**: add two owner-scoped onboarding tour state tables with foreign key/reference to Identity user id where project conventions allow, unique constraints preventing duplicate user/tour/page/step state, timestamps, and nonclustered indexes for current-user tour lookup.
- **Transfer/backfill/cleanup of data**: existing users should not be force-enrolled into tour by default. No backfill of chat template data is required.
- **Risks of deleting/changing existing data**: no destructive changes expected; only additive tables/indexes/constraints.
- **Remote target database for sync**: standard development/test/release target DB used by Portal Database project schema sync; exact environment is selected by deployment owner at release time.
- **Checking plan after schema sync**: verify new onboarding state tables, constraints and indexes exist; verify no environment-specific SQL users/logins/role memberships were included; verify a new user can create/read/update only their own tour state.

## Observations and errors

- **Logated events**: safe structured events for tour shown, step completed, page completed, global End Tour, missing target deferral, and failed state persistence. Logs should include tour/page/step keys and correlation id; avoid raw email/login except existing safe user id patterns.
- **Runtime service debug panel**: not used.
- **User errors**: if tour state cannot be saved, the page remains usable; tour can be hidden client-side for the current view and a non-blocking retry/log diagnostic is acceptable. No blocking modal or page-wide error is shown.
- **Developer/operational errors**: missing resources/anchors and DB persistence failures are diagnosed through structured logs/tests without exposing secrets or PII.

## Criteria for success

### Measurable results

- **SC-001**: 100% newly registered test users see the `Chat Templates` sidebar tour step on first eligible authenticated visit unless they already clicked `End Tour`.
- **SC-002**: 100% users who click `End Tour` stop seeing all onboarding tour steps on subsequent `/Chats` and `/Chats/Create` visits.
- **SC-003**: 100% shown steps are not auto-shown again to the same user on later visits.
- **SC-004**: The `/Chats/Create` tour displays exactly three configured steps in the expected order and includes the required greeting example on `Opening message`.
- **SC-005**: Desktop and mobile UI checks show no broken backdrop, duplicate popovers, clipped action buttons or incoherent overlap with form fields/sidebar.
- **SC-006**: 100% tour steps show polished user-facing copy and never expose raw localization keys to users.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore`; because Database project changes are expected, use Visual Studio MSBuild with SSDT for DB/full solution validation, for example `MSBuild.exe Portal.sln /restore:false`.
- **Backend checks**: add/update `Portal.Tests` coverage for onboarding enrollment on new account creation, eligibility of newly registered users, existing-user non-enrollment assumption, per-user step/page state persistence, `End Tour` global suppression, missing resource fail-closed behavior, missing target deferral, owner-scoped state mutation, and no DB-backed tour content.
- **UI checks**: add Playwright UI tests in `Portal.UiTests/FB-067-onboarding-tour.cs` for first login/sidebar step, `/Chats` `New template` step, `/Chats/Create` three-step Prev/Next/OK/End Tour behavior, button order/style, desktop/mobile no overlap, disabled `New template` deferral, and no duplicate backdrop after navigation. Tests must use `Portal.UiTests/UiBrowserLauncher.cs` and must not call `playwright.Chromium.LaunchAsync(...)` directly.
- **Running UI tests**: check `GET http://localhost:64921/Chats`; if Portal is not running, raise the `docker compose -f Util/docker-compose.yml up --build -d` stack, wait for `/Chats`, run the dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettingsZ --filter "FullyQualifiedName~FB 067"|FullyQualifiedName~OnboardingTour" then stop the compose stack if it was raised for the test only.
- **Testing `.env.example`**: No new connections/integrations/secrets are added.
- **Database checks**: Visual Studio MSBuild/SSDT build for `Database.sqlproj` or full solution; schema compare/sync plan showing only onboarding tour additive objects; post-sync query for tables/indexes/constraints; confirm SQL users/logins/server principals/role memberships are absent from Database project and sync.
- **Feature Backlog closeout**: After successful checks, update only item `FB-067` to `docs/Feature-Backlog.md` on `[x]` and enablethis change to the final commit; if the item remains `[ ]`, specify the blocker and do not call the feature completed.

## Assumptions

- "Newly registered user" means an account enrolled into onboarding tour at account creation after thisexisting users are not force-enrolled unless a future owner-approved migration/reset says otherwise.
- Tour content is static/localizable UI copy and follows the current resource-backed direction from `specs/inline-help.md`; only user progress/disable state is persisted in DB.
- Initial/default tour copy is English because Portal UI copy and MVP market are currently US-oriented.
- `OK` closes the current step; on multi-step pages it immediately shows the next eligible step, and on single-step pages it only closes the current popover. A step is considered shown and no longer auto-shown after its popover is successfully rendered for the user.
- A page with multiple steps is complete for the user after all configured steps on that page have been shown or acknowledged; `Prev`/`Next` navigation itself does not globally disable tour.
- The `Dialog initiator` field remains the current Portal label; "Bot initiator" in the request maps to the existing Bot option/meaning inside that field.
