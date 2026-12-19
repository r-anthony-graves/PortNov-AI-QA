# Specification of the feature: Chat link management

**Feature Branch**: `FB-006-chat-links`
**Created.**: 2026-04-30
**Status**: Implemented
**Input description**: "FB-006: Chat link management. Random/custom links, uniqueness, one-time/reusable links, open limit, password protection, activation and deactivation.

## Purpose and boundaries

- **Purpose of the user script**: The authorized user of Portal configures a public link for an already created chat template to transmit to the end client a URL with the necessary access rules: random or custom address, one-time or reusable mode, open limit, password and active / inactive state.
- **Outside the region**: creation and editing of chat template content (FB-005); full client chat UI, password input by the end client as a completed password gate UX and mobile experience `ChatWebApp` (ZFB-007); AI orchestration and runtimeation valid loop (ZFB-008Z); attachments (ZFB-009); sending a link to ZZXPH9Z (ZZZXPH6Z); campaigns (ZFB-015+); physical selection of the API in a separate application. FB-006 includes a minimum public resolver in `ChatWebApp` so that you can open a public URL, check the existence/Zactive/open limit/password-required state and see the public result being tested without running a full chat.
- **User roles affected**: Authorized Portal user owning the chat template; end client as future recipient of the link without registration; administrator only for operational diagnostics without a separate admin UI.
- **BRD compliance**: `docs/Product.Name-BRD.md` Sections 5.2.2 "Reference and Access Settings", 6.2 US-006 "Configure Links", 6.3 US-009 "Open Chat by Link" and US-010 "Password Entering" in terms of data and access rules.
- **backlog correspondence**: `docs/Feature-Backlog.md`, `ZFB-006: Chat Link Management'.
- **MVP/US market/out-of-scope check**: The feature is included in the MVP for the US market because without a managed link, the user cannot safely transfer the chat to the end customer. Out-of-scope from BRD is not affected; team accounts, native mobile apps, billing, and formal SLA are not added.

## Clarifications

### Session 2026-04-30

- Q: How should the server part of a public link be stored and selected? -> A: A public link consists of a server base URL and a link identifier; a server base URL is stored in a database in a separate table with a default value of `https://chatby.link`, and in a UI it is selected via dropdown without implementing an algorithm for showing other servers available to the user in FB-006.
- Q: How should an API be designed to use `ChatWebApp`? -> A: The API is implemented in `Portal` as a separate module with an explicitly described contract and Swagger/OpenAPI in dev mode; the module boundary should allow this functionality to be later transferred to a separate application for flexible scaling.

## UI, navigation and coordination * (required for UI changes) *

- **Pages affected**: The edit page of the chat template in Portal gets a tab to manage links; `ChatWebApp` gets a minimum public resolver route to check identifier and display link availability status.
- **Shapes affected**: Link configuration form: dropdown server base URL, identifier type (ZZXPH0ZZ/ZZXPH1ZZ), custom identifier, usage mode, open limit, password protection, activity, regenerate/deactivate/delete confirmation via standard Portal confirmation dialog.
- **Affected tables/lists**: tab with a list of several links of the selected chat template; each link has its own server base URL, identifier, access parameters, status, opening counter and actions.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: sidebar does not receive a separate item for links; breadcrumbs remain in the context of `Chat Templates` / edit page; topbar, profile and search are not changed.
- **UI alternatives that require harmonization**: resolved: links are managed via tab in chat template; one template may have multiple links with different options.
- **Selected and agreed decision**: product owner has selected Q1=B - Portal + minimum public resolver in `ChatWebApp`; Q2 - tab within `Chat Templates`; Q3 - multiple links with different parameters for one chat template.
- **Component style**: use existing `_Layout`, `_Navigation`, `_TopNavbar`, Bootstrap/INSPINIA `ibox` patterns and Font Awesome icons; do not add new UI dependencies.
- **Standard for confirming transactions and tabs**: Use [Portal UI Conventions] (../../docs/Portal-UI-Conventions.md), including a common confirmation dialog instead of native JS ZZXPH0ZZ/ZZXPH1ZZ and a standard tab pattern for chat-template tabs.

## User scripts and check *(required)*

### User Story 1 - Create a random link (Priority: P1)

An authorized user opens link management for their chat template, selects the server part of the link from dropdown, and creates a random identifier, which together with the server base URL forms a public link for the end client.

**Why is this a priority?**: A random link is a basic MVP path and does not require a Gold-only custom identifier.

**Independent verification**: The user can create a random link for their template, see the public URL, copy it and see the link in an active state.

**Acceptance scenarios**:

1. **Dano.** The user has a chat template, ** when** he selects a server base URL and creates a random link, ** then** the system generates a unique URL-safe identifier and shows a ready-made public URL of the form `{serverBaseUrl}/{identifier}`.
2. **Dano.** The generation of a random identifier encountered an already existing value for the selected server base URL, ** when** the user saves the link, ** then** the system selects another unique value without manual user intervention.
3. **Dano.** The link is created ** when** the user opens tab links on the template page, **then** he sees the server base URL, identifier, full URL, activity, usage mode and open counter.

---

### User Story 2 - Custom link and uniqueness (Priority: P1)

A user with a tariff that has a custom link, selects a server base URL, sets a human-readable identifier and gets an understandable error if identifier is busy for the selected server base URL or is not acceptable.

**Why is this a priority?**: BRD explicitly singles out custom link as a paid Gold feature, and the uniqueness of the address is critical to the security and predictability of the URL.

**Independent verification**: A Gold user can save a free custom identifier; a non-custom link user sees a limitation; an identifier conflict does not persist.

**Acceptance scenarios**:

1. **Dano.** The user on the Gold Rate enters a free custom identifier for the selected server base URL, ** when** he saves the link, ** then** the system saves the identifier and shows the public URL with this value.
2. **Dano.** The user enters identifier, which is already used on the selected server base URL, ** when** he saves the link, ** then** the system shows the uniqueness error and saves the entered value in the form.
3. **Dano.** The user on Free or Basic tries to use custom identifier, ** when** he opens the form, ** then** the system shows the unavailability of the custom link and does not allow you to save the Gold-only setting.

---

### User Story 3 - Access and Deactivation Rules (Priority: P2)

The user sets a one-time or reusable mode, opening limit, password and activates / deactivates the link without removing the chat template.

**Why is this a priority?**: The user must control the distribution of the link and the ability to stop receiving new sessions.

**Independent verification**: The owner can change the access rules and deactivate the link; another user cannot read or change the link settings.

**Acceptance scenarios**:

1. **Dano.** The link is configured as a one-time ** when the ** rule achieved its first successful opening, **then** the link is considered unavailable for new discoveries.
2. **Dano.** When the number of successful discoveries reaches the limit, the link automatically becomes unavailable for new discoveries.
3. **Dano.** the owner disables active toggle, ** when** it retains the form, **then** the link remains in the history / settings, but is no longer considered available to new customers.
4. **Dano.** The owner includes password protection, ** when ** he sets a password, ** then ** the system saves only a secure representation of the password and does not show the original password after saving.

---

### User Story 4 - Public Link Verification (Priority: P2)

The end customer or owner testing the link opens the public URL and gets a clear result: the link is found and accessible, not found, turned off, exhausted the limit or requires a password.

**Why is this a priority?**: The minimum public solver allows you to check the implementation of FB-006 end-to-end to a full chat client in FB-007.

**Independent verification**: The tester can open the public URL in `ChatWebApp` and see the correct status without logging into the Portal.

**Acceptance scenarios**:

1. **Dano.** active reusable link without password and not exhausted limit, ** when** public URL is opened, ** then** `ChatWebApp` shows the tested success/ready state for future chat entry.
2. **Dano.** The link is turned off or the identifier is not found, **when** the public URL is opened, **then** `ChatWebApp` shows a secure public message without disclosing private settings.
3. **Dano.** The link is password-protected, ** when** the public URL is opened, **then** `ChatWebApp` shows the password-required state without checking the password and without running the chat; full password entry refers to FB-007.

### Border cases

- Empty custom identifier, spaces, invalid characters, too short/long identifier and reserved routes are rejected with understandable error.
- The identifier comparison must be case-sensitive within the same server base URL so that `mychat` and `MyChat` cannot exist as separate public links on the same server.
- Random identifier must be generated from a permitted set of characters and lengths that are managed by business settings in a database.
- The server base URL is stored in a database; FB-006 requires a default row `https://chatby.link`, a dropdown selection in the UI, and no hardcoded server base URL in the business rules.
- In FB-006 dropdown can only show the available default value; the algorithm for showing other server base URLs available to the user remains outside the scope.
- Password protection can be enabled, changed or disabled; the original password is not displayed after saving.
- The open limit should be a positive number if included; an empty limit means there is no numerical limit for a reusable link.
- Deactivating the link does not remove the chat pattern and should not remove historical counters.
- The user cannot manage links of other people’s chat templates through a direct URL.
- A single chat template may have multiple links; deactivating or exhausting the limit of one link does not affect the other links of that template.
- Public resolver shall not disclose the template owner, system prompt, mandatory fields or password metadata beyond secure availability status.

## Requirements * (required)*

### Functional requirements

- **FR-001**: The system MUST allow an authorized chat template owner to create and view one or more public chat links for that template.
- **FR-002: The system MUST store the public link as two logical parts: the server base URL and the link identifier.
- **FR-003**: The system MUST support random link generation with identifier uniqueness check for the selected server base URL before saving.
- **FR-004**: The system MUST support custom identifier only for rates where business settings permit; in the BRD default it is Gold.
- **FR-005**: The system MUST validate custom identifier for binding, length, valid characters, reserved values and case-insensitive uniqueness within the selected server base URL.
- **FR-006**: The system MUST store server base URLs in a common MS SQL database and have a default value of `https://chatby.link`.
- **FR-007**: The system MUST show the server base URL in the form of a link as dropdown; in the FB-006 step, it is not necessary to implement a filtering / display algorithm for additional servers available to a particular user.
- **FR-008: The system MUST allow you to configure the link mode: disposable or reusable.
- **FR-009**: The system MUST allow you to set an optional open limit; when the limit is reached, the link becomes unavailable for new discoveries.
- **FR-010**: The system MUST enable, change and disable password protection without displaying the original password after saving.
- **FR-011**: The system MUST allow the owner to activate, deactivate and delete the link without removing the chat template.
- **FR-012**: The system MUST show the owner the full public URL, server base URL, identifier, activity status, mode, limit, open counter and password protection.
- **FR-013**: The system MUST prevent users who do not own the associated chat template from reading and changing link settings.
- **FR-014**: The system MUST store random identifier, reserved identifier list, server base URLs, and custom identifier tariff availability in a common MS SQL database rather than in a YAML/JSON/static configuration.
- **FR-015**: The system MUST store link settings in the common MS SQL database via `Portal` EF Core runtime access; EF migrations are not used.
- **FR-016**: The system MUST provide `ChatWebApp` with a minimum public resolver that determines the status of the link by identifier: ready, not found, inactive, open limit reached or password required.
- **FR-017**: Public resolver MUST consider server base URL, identifier, active state, usage mode, open limit and password protection flag without running a full chat UI.
- **FR-018**: The system MUST provide a separate Portal-hosted API module for link resolution, which `ChatWebApp` uses to obtain public link status.
- **FR-019**: Link resolution API MUST have Swagger/OpenAPI- documentation available in the application launch development mode.
- **FR-020**: Link resolution API MUST have a clear modular boundary: contracts/DTOs, service layer and routing must be separated from the MVC UI of link management in order to bring the module into a separate application in the future without changing the client contract.
- **FR-021**: The system MUST leave email/SMS links, campaigns, AI runtime, full-fledged password gate UX, an algorithm for showing additional server base URLs and actually allocating the API to a separate application outside of FB-006.
- **FR-022**: The system MUST use the standard Portal confirmation dialog to confirm deletion, regenerate/deactivate and similar operations; native JS ZZXPH0ZZ/ZZXPH1ZZ for such scenarios is not allowed.

### Authorization and security

- **AUTH-001**: Only authenticated users have access to chat links management via ASP.NET Core Identity.
- **AUTH-002**: All POST/state-changing activities, including create, regenerate, update, password change, activate/deactivate, require antiforgery validation and server-side validation.
- **AUTH-003: A user can only read and modify links associated with his or her own chat templates; direct URLs should not disclose other people’s links.
- **AUTH-004**: Custom link entitlement should be checked by the server-side according to the user's tariff/settings, not just the UI state.
- **AUTH-005**: Link password should not be stored or logged in plain form; logs can only contain the fact that password protection is enabled/disabled.
- **AUTH-006**: Public link resolution API does not require an end client Identity login, but only returns secure public status and does not disclose owner id, prompt, required fields, password hash/secret or private settings.

### Data and models

- **Substances**: `ChatLinkServer` or `PublicLinkServer` (server base URL, display name, active/default flags, timestamps), `ChatLink` (template, owner, server base URL reference, optional display name, identifier, link type, usage mode, limit, open, open, business protection count, active, timestamps), ZZZZXPH3Z or the existing settings model for allowed characters, reserved identifiers and entiform entiformer.
- **Changes to ApplicationDbContext/EF Core models**: add runtime models for chat link servers and chat links; if missing after ZZXPH0ZZ/ZZXPH1ZZ, add settings model for link generation rules.
- **Source of business data**: Common MS SQL database via EF Core ZZXPH0Z.
- **Business settings/tariffs/limits**: Random identifier generation, reserved values, server base URLs and custom identifier tariff availability are stored in the database; BRD default: custom link is available only Gold.
- **File configuration**: There are no business rules in YAML/JSON/static config; the server base URL for public links is stored in a database, not in appsettings/static config.

### Database and Database Project

- **Affected Database Project Objects**: table for server base URLs with default row `https://chatby.link`; table/tables for chat links; constraints for unique server base URL + identifier pair, valid modes, positive open limit and chat template connection; indexes for lookup for server/identifier and owner/template; table or seed/update for link settings, if they do not already exist.
- **Expected schema diff**: Add server base URLs, link settings and runtime counters; add a unique case-insensitive index/constraint for server base URL + identifier; add foreign keys to chat template and server base URL; add business settings for generation/accessibility.
- **Transfer/backfill/cleanup of data**: For existing chat templates, links are not automatically created; the user creates one or more links manually in tab link management.
- **Risks of deleting/changing existing data**: low, the feature adds new objects; the risk is associated with the future change/regeneration of the identifier if the link has already been shared with customers.
- **Remote target database for sync**: use the same remote target and controlled schema compare/sync workflow as for ZZXPH0ZZ/ZZXPH1ZZ.
- **Checking plan after schema sync**: Check for tables, constraints, indexes, settings rows and default server base URL `https://chatby.link`; check for case-insensitive uniqueness pair server base URL + identifier; perform insert/select smoke check for random and custom identifier.

## Observations and errors

- **Logated events**: creating a link, changing the server base URL/identifier, uniqueness conflict, enabling / disabling password protection, activate/deactivate, achieving an open limit, denying access to someone else's link, validation failure; without passwords, custom secrets and PII of the end client.
- **User errors**: inline validation at server dropdown, identifier/limit/password fields, summary error for general saving error, understandable message about busy identifier and unavailability of custom link at the current tariff.
- **Developer/operational errors**: database save errors, duplicate-key race, invalid business settings, inability to generate a unique identifier after a limited number of attempts, link resolution API errors, and contract validation errors are logged through Serilog with correlation context and without secrets.
- **API documentation**: Swagger/OpenAPI is included only in the development mode for the link resolution API and must describe the public resolver statuses without disclosing secrets.

## Success criteria * (required)*

### Measurable results

- **SC-001**: An authorized user can create a random link for an existing chat template in less than 1 minute.
- **SC-002**: 100% of attempts to save a busy or invalid custom identifier result in an understandable error without loss of user input.
- **SC-003**: 100% of attempts to manage links of other people’s chat templates are blocked without disclosing content and link settings.
- **SC-004**: The user can create at least 2 links with different parameters for one chat template and independently activate / deactivate each of them.
- **SC-005**: Publicly opening a `{serverBaseUrl}/{identifier}` URL in `ChatWebApp` returns the correct user status for active, inactive, not found, limit reached and password required states.
- **SC-006**: After schema sync, the database has the default server base URL `https://chatby.link`, and the user sees it in dropdown when creating a link.
- **SC-007**: In development mode, a developer can open the Swagger/OpenAPI- link resolution API documentation and see an endpoint contract to verify a public link.
- **SC-008**: Link resolution API is implemented as a separate module within `Portal`, and its contract/DTOs is independent of Razor/MVC view models of link management.
- **SC-009**: Schema sync adds only FB-006 objects and does not modify existing FB-001 tables without explicit consent.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore`; if SSDT tooling is available, separately check `Database.sqlproj` or schema files.
- **Backend checks**: tests for ownership authorization, multiple links per template, server base URL selection, random identifier uniqueness, custom identifier validation/conflict, entitlement check, activate/deactivate, password protection state, open limit rules, public resolver statuses, link resolution API contract and duplicate-key race handling.
- **UI checks**: desktop/mobile tab link management inside chat template edit page, dropdown server base URL with default `https://chatby.link`, empty state, inline errors, disabled/upgrade state for custom link, confirmation dialog for regenerate/deactivate/delete, public resolver states in `ChatWebApp`, Swagger/OpenAPI is available in development mode, no overlays of text.
- **Database checks**: schema text checks for new tables/constraints/indexes/settings/default server row; schema compare/sync with coordinated remote database; post-sync insert/select smoke check for server base URL and random/custom link.

## Assumptions

- FB-006 relies on the existence of chat templates from FB-005 and does not recreate the template editor.
- MVP uses single accounts: link ownership is inherited from the chat template owner.
- Full public chat conversation and full end-customer password gate UX refer to FB-007; FB-006 shows password-required state without checking password on the public side.
- The Open Counter is counted by successful access to a ready-state public link; password-required, inactive, not found, and limit-reached states do not increase the Open Counter.
- The Link Resolution API in FB-006 is hosted inside the `Portal` for MVP speed, but is designed as a stand-alone module with the future possibility of isolation into a separate application.
