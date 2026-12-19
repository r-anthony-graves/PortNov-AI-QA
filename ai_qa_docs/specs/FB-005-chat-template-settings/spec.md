# Specification of the feature: Setting up a chat template

> **PARTIALLY SUPERSEDED BY FB-028 (2026-05-13)**: historical required-field builder, field validation/criticality/retry controls and `ChatTemplateRequiredFields` were removed from MVP. Retain only the simple template concepts: title, system prompt, dialog initiator, opening message, completion message and links. New feature work must use simple prompt flow (`Dialog instructions` + `Extraction rules`) and `ChatSessionStructuredDataState`.
**Feature Branch**: `FB-005-chat-template-settings`  
**Created.**: 2026-04-30  
**Status**: Draft  
**Input description**: "FB-005: Set up a chat template. Chat creation and editing: name, system prompt, dialogue initiator, opening message, mandatory fields, validation, criticality, retry rules, completion message.

## Purpose and boundaries

- **Purpose of the user script**: An authorized Portal user creates and edits a chat template to set AI dialogue rules and a list of data to be collected from the end client.
- **Outside the region**: random/custom chat links management, one-time/reusable links, open limit and password protection (FB-006); client chat UI in `ChatWebApp` (ZFB-007); AI orchestration, runtime validation loop and completion detection in real dialogue (ZFB-008); attachments (ZFB-009); quota enforcement for the limit of active chat templates and user state blocked (ZFB-022); campaign flows (FB-015+).
- **User roles affected**: Authorized user Portal owning their chat templates; administrator only for operational diagnostics without a separate admin UI in this feature.
- **BRD compliance**: `docs/Product.Name-BRD.md` Sections 5.2.1 Basic Parameters, 5.2.3 Validation Rules, 5.3 Field Critique and Retry Mechanism, 6.2 user stories US-003 and US-004. US-005 Conditional Logic requires a separate scope solution.
- **backlog correspondence**: `docs/Feature-Backlog.md`, `ZFB-005: Set up a chat template.
- **MVP/US market/out-of-scope check**: The feature is included in the MVP for the US market because without setting up the chat template, the user cannot determine what information the AI needs to collect. Validation of the phone should consider the U.S. format as BRD default.

## UI, navigation and coordination * (required for UI changes) *

- **Pages affected**: Separate `Chat Templates` section in Portal: `/Chats` list, creation of `/Chats/Create`, editing of `/Chats/Edit/{id}`.
- **Shapes affected**: a form of creating a chat template; a form of editing a chat template; a repeatable block of mandatory fields with validation, criticality and retry settings.
- **Affected tables/lists**: list of chat templates on `/Chats` with empty state and primary action creation; transition to editing from the list line.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: add `Chat Templates` to sidebar and breadcrumbs for list/create/edit; topbar, profile and search are unchanged.
- **UI alternatives that require harmonization**: It is agreed to use a separate sidebar item for chat templates, list and separate create/edit pages; mandatory fields are edited inline on the editor's page.
- **Selected and agreed decision**: Option A from the product owner: separate sidebar item `Chat Templates`, list `/Chats`, create/edit individual pages, mandatory fields inline on the editor page; route remains `/Chats`.
- **Component style**: use existing `_Layout`, `_Navigation`, `_TopNavbar`, Bootstrap/INSPINIA `ibox` patterns and Font Awesome icons; do not add new UI dependencies.

## User scripts and check *(required)*

### User Story 1 - Creating a Chat Template (Priority: P1)

An authorized user creates a new chat template, specifies the name, system prompt, initiator of the dialogue and opening message, if the bot writes first.

**Why is this a priority?**: This is the minimum path to creating a future chat link and AI session.

**Independent verification**: The user can save the template with valid base parameters and see it in the list/edit page.

**Acceptance scenarios**:

1. **Dano.** an authorized user without a selected template, ** when** he enters the name and system prompt and saves the form, ** then** the system creates a draft chat template belonging to that user.
2. **Dano.** The "Bot" initiator is selected, ** when ** opening message is empty, ** then ** the system shows an error and does not save the template.
3. **Dano.** The "Client" initiator is selected, ** when ** opening message is empty, ** then ** the system allows saving.

---

### User Story 2 - Configure mandatory fields (Priority: P1)

The user adds mandatory fields to the chat template, sets a human-readable name/key, a question or instruction for AI, a validation type, an error prompt, a criticality level, and a retry amount in a non-valid format.

**Why is this a priority?**: The mandatory fields determine what data the AI needs to collect before the chat ends.

**Independent verification**: The user can add, modify, delete and reorder mandatory fields within a single template.

**Acceptance scenarios**:

1. **Dano.** the template form is opened, ** when** the user adds a field with validation type `email`, criticality `High` and retry count `2`, **then** the field is saved with these settings and displayed when reopened.
2. **Dano.** The user has selected custom regex validation, ** when ** regex is empty or incorrect, **then** the system shows the error in the corresponding field and does not save the changes.
3. **Dano.** There are several mandatory fields in the template, ** when** the user changes order, **then** the order is maintained for the future runtime AI flow.

---

### User Story 3 - Editing and Safe Save (Priority: P2)

The user opens an existing chat template, changes settings, saves changes, or removes the template without access to other users’ templates.

**Why is this a priority?**: Users should adjust the templates before posting links and further AI sessions.

**Independent verification**: The owner can edit their template; the other user is denied access.

**Acceptance scenarios**:

1. **Dano.** The user has a saved template, ** when ** he changes the completion message and saves ** then ** the new value is displayed when reopened.
2. **Dano.** The user tries to open the template of another owner, ** when** he goes to the direct URL, ** then** the system returns the denial of access or not found without disclosing other people's data.
3. **Dano.** The user is on the edit page of his template, ** when** he presses Delete and confirms the action, ** then** the template is removed from the list of `/Chats`.

### Border cases

- Empty name, empty system prompt, too long values and space lines are rejected with understandable errors.
- Duplicates of field key within one template are rejected.
- Retry count cannot be negative; the upper limit must be protected by the server-side.
- Mandatory criticality allows endless attempts to collect value, but retry on invalid for a format remains a separate numerical parameter.
- Removing the mandatory field requires explicit user action and should not remove the entire template.
- Deleting the entire chat template is only available to the owner on the edit page and is done as archiving, so as not to remove physically related settings.
- An empty list of templates shows an empty state with a creation action.

## Requirements * (required)*

### Functional requirements

- **FR-001: The system MUST allow an authorized user to create a chat template with a name, system prompt, dialogue initiator and completion message.
- **FR-002: The system MUST require an opening message when the initiator of the dialogue is Bot, and not require it when the initiator is Client.
- **FR-003**: The system MUST allow the user to edit their chat templates and deny access to other users' templates.
- **FR-004**: The system MUST allow you to add, edit, delete and organize mandatory template fields.
- **FR-005**: Each mandatory field MUST support display name, stable key, AI question/instruction, validation type, optional regex pattern, optional failure hint/example, criticality level and retry on invalid.
- **FR-006: The system MUST support validation types: none/free text, email, US phone, date, number, integer, boolean yes/no, custom regex.
- **FR-007: The system MUST validate custom regex prior to saving and display an error without losing user input.
- **FR-008: The system MUST support criticality levels from BRD: Mandatory, High, Medium, Low with codes and retry semantics for the future AI runtime.
- **FR-009**: The system MUST save the completion message with support for variables in the text as a template string; the actual variable substitution refers to runtime features.
- **FR-010**: The system MUST store FB-005 data in a shared MS SQL database via `Portal` EF Core runtime access; file configuration for business rules is prohibited.
- **FR-011**: The system MUST leave link settings, password protection and custom/random link management outside FB-005.
- **FR-012**: Conditional logic from BRD US-005 is not included in FB-005 and is made into a separate future feature/extension.
- **FR-013**: The system MUST allow the owner to remove the chat template from the edit page through a confirmed POST action; the remote template should not appear in the `/Chats` list.

### Authorization and security

- **AUTH-001**: Only authenticated users can create and edit chat templates through ASP.NET Core Identity.
- **AUTH-002**: All POST/state-changing activities, including Delete, require antiforgery validation and server-side validation.
- **AUTH-003: The user can only read and modify chat templates belonging to his identity user id; direct URLs must not reveal the presence of someone else's template.
- **AUTH-004**: Administrative diagnosis, if necessary, should use Identity roles/policies and does not add a separate UI to this feature.

### Data and models

- **Substances**: `ChatTemplate` (owner, title, system prompt, initiator, opening message, completion message, status/timestamps), `ChatTemplateRequiredField` (template, order, key, label, AI instruction, validation settings, criticality, retry_on_invalid).
- **Changes to ApplicationDbContext/EF Core models**: add EF Core models for chat templates and mandatory fields to `Portal`; link to Identity user.
- **Source of business data**: Common MS SQL database via EF Core ZZXPH0Z.
- **Business settings/tariffs/limits**: No new tariff settings are added to FB-005; the application of the active chat template limit is made in FB-022.
- **File configuration**: There are no business rules in YAML/JSON/static config; only existing bootstrap/secret/environment mechanisms.

### Database and Database Project

- **Affected Database Project Objects**: new tables for chat templates and mandatory fields; constraints for ownership, required values, order uniqueness and field key uniqueness within the template; indexes for owner/listing.
- **Expected schema diff**: add `ChatTemplates` and `ChatTemplateRequiredFields` tables with foreign keys on Identity users and parent template; add indexes on owner/template.
- **Transfer/backfill/cleanup of data**: Not required for existing users; the initial state is an empty list of templates.
- **Risks of deleting/changing existing data**: low, the feature adds new tables; the risk concerns only the future removal of required fields by the user.
- **Remote target database for sync**: use the same remote target and controlled schema compare/sync workflow as for FB-004.
- **Checking plan after schema sync**: Check the availability of new tables, constraints, indexes, insert/select capability for the owner and cascading/limited behavior required fields according to the agreed model.

## Observations and errors

- **Logated events**: Creating, updating, deleting the required field, archiving / deleting the chat template, denying access to someone else’s template, validation failures of the form level; without system prompts, regex values and personal data in logs.
- **User errors**: Inline validation for form fields, summary error for general saving error, empty state for missing templates.
- **Developer/operational errors**: database save errors, concurrency conflicts, invalid enum/config states are logged through Serilog with correlation context and without secrets.

## Success criteria * (required)*

### Measurable results

- **SC-001**: An authorized user can create a basic chat template in less than 3 minutes, provided the prompt text is ready.
- **SC-002**: The user can add at least 5 mandatory fields with validation settings and save the template without reloading the entered values after correcting errors.
- **SC-003**: 100% of attempts to access another user’s templates are blocked without disclosing the template content.
- **SC-004**: All mandatory UI states for listing, creating, editing, validation errors and empty state are manually verified on desktop and mobile viewport.
- **SC-005**: Schema sync adds only FB-005 objects and does not modify existing FB-001 tables.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore`; if SSDT tooling is available, separately check `Database.sqlproj` or schema files.
- **Backend checks**: tests for ownership authorization, create/edit validation, opening message rule, required field validation, regex validation, field ordering and duplicate field key.
- **UI checks**: desktop/mobile list form / create/edit, inline errors, empty state, no overlays of text, saving the entered values after validation failure.
- **Database checks**: schema text checks for new tables/constraints/indexes; schema compare/sync with coordinated remote database; post-sync insert/select smoke check.

## Assumptions

- Chat templates are owned by a single Identity user and are not shared/team resources in an MVP.
- FB-005 saves settings for future runtime, but does not run a real AI dialog or create public links.
- Completion message is stored as template text; the list of valid variables and runtime substitution can be specified in future runtime features.
- The removal of the entire chat template is explicitly confirmed by the product owner after the initial implementation of FB-005 and is performed as a soft delete through archiving.
