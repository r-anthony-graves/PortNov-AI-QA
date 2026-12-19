# Specification of the feature: Settings, tariffs and limits in the database

**Feature Branch**: `FB-002-db-settings-tariffs`  
**Created.**: 2026-04-29  
**Status**: Draft  
**Input description**: "FB-002: Settings, tariffs and limits in the database. Store tariffs, limits, link generation rules, provider settings and runtime business settings in MS SQL through the Database project.

## Purpose and boundaries

- **Purpose of the user script**: lay a single database-backed source of business settings Product.Name so that tariffs, limits, link generation rules, provider settings and runtime business settings can be read in runtime without reassembling the application and without storing business rules in ZZXPH0Z config.
- **Outside the region**: UI for editing tariffs and settings, payments and billing, runtime enforcement of quotas in specific user scenarios, Google OAuth, sending SMS/email, AI orchestration, client chat UI, campaigns, analytical dashboard screens and automated production deployment.
- **User roles affected**: the developer/owner of the project as a user of the foundation feature; the future system administrator as a consumer of database-backed settings; the end client does not receive a new UI script in this feature.
- **BRD compliance**: implements [docs/Product.Name-BRD.md](../../docs/Product.Name-BRD.md), Sections 5.0 General Architectural Requirements: Configuration in the Database, 5.2.2 Reference and Access Settings, 5.3 Field Critique and Retry Mechanism, 5.7 Notifications and Linking, 5.9.5 Metric Collection Architecture, 8 Tariff Plans (MVP), 9 Customizable System Limitations, and 11 Ass and Dependencies.
- **backlog correspondence**: implements [FB-002]: Settings, tariffs and limits in the database] (../../docs/Feature-Backlog.md) from the "Foundation" section.
- **MVP/US market/out-of-scope check**: The feature is included in the MVP as a mandatory foundation for the US market; it does not add post-MVP elements like team accounts, direct billing, native mobile applications, Google Calendar, AI scoring or formal SLA.

## Clarifications

### Session 2026-04-29

- Q: Where should FB-002 tables for tariffs, limits, link rules and provider/runtime settings live? -> A: In the `dbo` scheme, the `chat` scheme is intended only for data directly related to chat messages/sessions.
- Q: What are the baseline values for FB-002 system constraints? -> A: `MaxAttachmentSizeMb=10`, `MaxMessagesPerSession=100`, `MaxValidationRetryAttempts=3`.
- Q: How should the runtime layer behave if the setting is missing or deactivated? -> A: Mandatory baseline settings give a configuration error; optional provider settings are considered disabled.
- Q: Do you need FB-002 effective dates/version history for tariffs and settings? -> A: `IsActive` and timestamps only; no future scheduling/version history
- Q: What baseline values to lay down to generate random links? -> A: Length `10`, charset `A-Z a-z 0-9`, uniqueness attempts `5`.
- Q: How to interpret runtime access for `ChatWebApp` in FB-002? -> A: FB-002 implements settings read layer in `Portal` and a compatible contract for future `ChatWebApp` connection; direct integration of `ChatWebApp` is delayed until the first chat runtime feature.
- Q: How is Database Sync confirmed for FB-002? -> A: The Owner has updated the schema via schema compare/update; this process remains valid for further updates to the Database project.

## UI, navigation and coordination * (required for UI changes) *

- **Pages affected**: Nope.
- **Shapes affected**: Nope.
- **Affected tables/lists**: There are no user tables/lists in the UI; only database objects are created.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: No, because FB-002 does not add UI to manage settings.
- **Selected and agreed decision**: Save the current navigation of `Portal` without new menu items; value management at this stage is performed through the initial data and database workflow, and a separate administration UI should be decorated with a separate feature.
- **Component style**: The existing `_Layout`, `_Navigation`, `_TopNavbar`, `ibox`, Bootstrap and Font Awesome in `Portal` are not changed; the new UI framework/icon ZZPH6ZZZ pipeline is not added.

## User scripts and check *(required)*

### User Story 1 - Fees and limits are available from the database (Priority: P1)

As a product developer, I want to have basic Free, Basic and Gold rates with their quotas in MS SQL so that future sign-up scenarios, chat creation, messaging and campaigns can apply uniform limits from the database.

**Why is this a priority?**: The BRD explicitly requires tariffs and quotas to be stored in the database; without this, FB-003, FB-004, FB-006, FB-009, FB-014 and FB-015 will begin to duplicate rules in code or configuration.

**Independent verification**: check the `Database` and seed/reference data objects for Free/Basic/Gold; make sure that the limits from the BRD are presented as data and are not stitched in JSON/YAML/static config.

**Acceptance scenarios**:

1. **Dano.** Fresh base after applying schema diff, ** when** checks the fare directory ** then** active Free, Basic and Gold plans are available.
2. **Dano.** Free, Basic or Gold plan, ** when** its limits are checked, **then** the database has available values for monthly messages, active chats, attachments, campaigns and parallel streams according to BRD.
3. **Dano.** future runtime code, ** when** it needs to get the plan limit, ** then** the value is read from MS SQL through the agreed access layer, not from the file configuration.

---

### User Story 2 - Data-driven Link Rules (Priority: P1)

As a chat creator, I want to store the link generation rules in the database so that future random/custom link generation uses manageable lengths, valid characters, uniqueness limitations, and custom link availability at tariff.

**Why is this a priority?**: FB-006 depends on the same link generation rules; different rules in the code and database will lead to URL conflicts, incorrect access to Gold-only custom links and manual depletions when changing policies.

**Independent verification**: check that the random link generation parameters, custom slug limitations, and the connection of custom links availability to the tariff are presented in the database objects/reference data.

**Acceptance scenarios**:

1. **Dano.** active link generation configuration, ** when** future code creates random slug, **then** it can get from the database length, allowable characters and limitations of repeat attempt uniqueness.
2. **Dano.** a user on a Free or Basic plan, ** when ** future code checks for custom link eligibility, ** then** tariff data shows that custom link is not available.
3. **Dano.** a user on a Gold plan, ** when** the future code checks eligibility for a custom link, **then** the tariff data shows that the custom link is available subject to uniqueness.

---

### User Story 3 - Provider settings and runtime settings have a single source (Priority: P2)

As an operational function developer, I want to store SMS, email, AI, Logstash/ELK and common runtime settings in the database as managed parameters without secret values so that `Portal` can read the current configuration without deploying, and `ChatWebApp` has a compatible contract for future chat runtime connectivity.

**Why is this a priority?**: BRD requires database-backed configuration of providers and ELKs; secrets should not be shared as plaintext or repository.

**Independent verification**: Check for provider/runtime settings, support for non-secret values, and separate secret references instead of the secrets themselves.

**Acceptance scenarios**:

1. **Dano.** Provider setting for Twilio, email, AI, or Logstash, ** when** an application reads managed parameters, **then** it receives non-secret values from MS SQL.
2. **Dano.** a parameter containing a secret or a credential, ** when** it is described in the database-backed settings, **then** only a secret source reference or key name is stored in the database, not a secret value.
3. **Dano.** change the non-secret runtime setting in the database, ** when** `Portal` rereads the settings according to the agreed runtime behavior, **then** the new value is available without reassembling and changing the file configuration.
4. **Dano.** `ChatWebApp` connects settings read contract, then** it uses compatible keys, entities and FB-002 error rules without a new storage solution.

---

### User Story 4 - Schema workflow ready for future quota application (Priority: P2)

As the owner of the project, I want the settings scheme to be created through the ZZXPH0Z project and coordinated with the EF Core runtime access so that future features can apply quotas and settings without EF migrations and without data loss at sync.

**Why is this a priority?**: The draft constitution prohibits EF migrations and requires `Database` as a source of truth; FB-002 adds fundamental tables on which many subsequent features depend.

**Independent verification**: perform a `Database` project/schema diff check, make sure there are no EF migrations and check that runtime models/queries match SQL objects.

**Acceptance scenarios**:

1. **Dano.** schema changes FB-002, ** When ** the implementation history is checked, **then** the changes are presented in the `Database` project, not in the EF migrations.
2. **Dano.** the remote target base before sync, ** when** the owner executes schema compare/update, ** then** diff shows adding setting objects without drop/alter operations with loss of existing Identity/UserProfile data.
3. **Dano.** ** When runtime checks are performed to read directories, ** Then ** applications can get active settings through consistent data access.

### Border cases

- If the mandatory baseline setting is missing or deactivated, the runtime code should receive a clear configuration error; if the optional provider setting is missing or deactivated, the corresponding provider capability is considered disabled.
- If there are several active versions of a single setting in the database, the selection rules should be unambiguous: one key/area entry is considered active or the request should return a diagnosable configuration error.
- If the setting value is of an unsupported type or does not pass validation, the error should be logged without disclosing secrets and block the use of incorrect business rule.
- If schema sync suggests deleting existing `dbo` or `chat` data, sync must be stopped until manually agreed.
- If the provider setting requires a secret, FB-002 does not keep the secret in the open; only non-secret metadata or secret reference is stored.
- If the UI for editing settings is needed before the future admin feature, this should go through a separate UI/navigation approval before planning.

## Requirements * (required)*

### Functional requirements

- **FR-001**: The system MUST store Free, Basic and Gold data plans as MS SQL data managed through the `Database` project.
- **FR-002**: The system MUST store tariff quotas as data: monthly posts, active chats, history availability, attachment availability, campaign limit, maximum campaign contacts and maximum parallel campaign streams.
- **FR-003**: The system MUST present Free/Basic/Gold values from the BRD with the current update capabilities: Free - 10 posts per month, 3 active chats, SMS is not available, webhook/export is not available, attachments are available, up to 5 campaign contacts, 1 parallel stream; Basic - 50 messages, 10 active chats, SMS is available, webhook/export is available, attachments are available, up to 30 campaign contacts, 5 parallel streams; Gold - 100 messages, 50 active chats, SMS is available, webhook/exportZ is available, attachments are available, up to 150 contacts are available.
- **FR-004**: The system MUST store random link generation rules in the database: length, valid characters, rule activity and uniqueness verification parameters.
- **FR-004a**: Baseline reference data for generating random references MUST include the length of `10`, the `A-Z a-z 0-9` character set and `MaxUniquenessAttempts=5`.
- **FR-005**: The system MUST store the custom link availability rule as business setting/plan capability, where the custom link is only available for Gold.
- **FR-006**: The system MUST store system constraints from the BRD in the database: maximum attachment size, maximum number of messages per session, and maximum number of repeated validation error requests.
- **FR-006a**: Baseline reference data for system constraints MUST include `MaxAttachmentSizeMb=10`, `MaxMessagesPerSession=100`, `MaxValidationRetryAttempts=3`.
- **FR-007: The system MUST store provider/runtime settings for SMS, email, AI and Logstash/ELK as database-backed parameters sufficient for future runtime reading of non-secret values.
- **FR-008**: The system MUST NOT store business customizable tariffs, limits, link generation rules or provider settings in JSON, YAML, hardcoded constants or static config files.
- **FR-009**: The system MUST NOT store secrets, API keys, passwords, tokens or connection strings as open values in FB-002 tables; for such parameters only secret references or environment/bootstrap keys are allowed.
- **FR-010**: The system MUST provide runtime data access to read active settings from MS SQL to `Portal` and a compatible contract for future `ChatWebApp` connection; `ChatWebApp` direct integration is delayed until the first chat runtime feature.
- **FR-011**: The system MUST have verifiable uniqueness rules and keys that prevent duplication of active tariffs, capabilities and setting keys in one area.
- **FR-012**: The system MUST support `IsActive` and timestamps for settings/reference data so that outdated values can be deactivated without physical deletion; future scheduling, ZZXPH1ZZ/ZZXPH2ZZ and individual history tables outside the scope of FB-002.
- **FR-013**: Implementation MUST leave enforcement of specific limits in user scenarios outside scope FB-002; FB-002 provides data source and basic read checks.
- **FR-014**: Implementation MUST document which future backlog features consume the created settings: FB-004 for tariff/quota application, FB-006 for links, ZZXPH2ZZ/ZZXPH3ZZ for chat runtime, FB-009 for attachments, ZZXPH5ZZ/ZZXPH6ZZ for messages and campaigns, FB-018Z for ELK.
- **FR-015**: Runtime data access MUST distinguish between mandatory baseline settings and optional provider settings: no mandatory baseline setting is a configuration error, no optional provider setting is treated as a disabled provider capability.

### Authorization and security

- **AUTH-001**: FB-002 does not add a custom UI or introduce new roles; the existing ASP.NET Core Identity configuration must remain.
- **AUTH-002**: If state-changing endpoints for diagnostic reading or settings management appear in the implementation, they must be protected by Identity role/policy, server-side validation and CSRF/anti-forgery protection; by default, such endpoints are outside scope.
- **AUTH-003: Operations with users and roles are not included in FB-002; any future changes must go through the standard ZZXPH1Z Core Identity APIs.
- **AUTH-004**: Secret-bearing provider data should not be logged and stored in plaintext in `Database`; only non-secret settings, secret references and bootstrap integration with agreed secret source are allowed.
- **AUTH-005**: Runtime reading settings should be read-only for normal user scenarios; changing settings manually through database workflow is only available to the database owner/operator until a separate admin-UI is available.

### Data and models

- **Substances**: `Plan`, `PlanLimit`, `PlanCapability`, `LinkGenerationRule`, `SystemLimit`, `ProviderSetting`, `RuntimeSetting`, `SettingScope` or equivalent normalized entities with single-digit keys, activity status, and-friendly timestamps.
- **Changes to ApplicationDbContext/EF Core models**: Read-oriented models or queries are required to runtime-read settings from a common MS SQL database; EF models must conform to `Database` project objects and not create schema through migrations.
- **Source of business data**: a common MS SQL database via EF Core runtime data access in `Portal`; for `ChatWebApp`, a compatible contract for future connectivity is fixed in FB-002. `Database` remains the source of truth for schema changes.
- **Business settings/tariffs/limits**: Fees, limits, link rules, provider/runtime settings and system restrictions are stored in the database. Prices of paid fares are not fixed in FB-002 because the BRD leaves specific prices as a commercial solution outside the document.
- **File configuration**: Only bootstrap environment parameters, connection configuration keys and secret source references without business rules are allowed; FB-002 business values are not transferred to files.

### Database and Database Project

- **Affected Database Project Objects**: a new group of objects for business settings in the `dbo` scheme; tables / constraints/indexes/reference data for tariffs, limits, capabilities, reference rules, provider settings and runtime settings. The `chat` schema is not used in FB-002 because it is only for data directly related to chat messages/sessions.
- **Expected schema diff**: Add setting tables and reference data, unique constraints for keys/codes, foreign keys between plans and limits/capabilities, check constraints for types and positive numeric limits, indexes for quick runtime reading of active settings.
- **Transfer/backfill/cleanup of data**: Backfill of existing user data is not required; initial seed/reference data for Free/Basic/Gold and basic settings from BRD are required.
- **Risks of deleting/changing existing data**: Deletion or modification of existing Identity/UserProfile/chat foundation objects is not expected; schema compare must be stopped if there are drop/alter operations with the risk of data loss.
- **Remote target database for sync**: the owner has confirmed and updated the target database via schema compare/update; further updates are carried out by the same process by the owner or agreed contractor.
- **Checking plan after schema sync**: Check for new `dbo` tables/constraints/reference data, no EF migrations, no deletion of existing `dbo` and `chat` objects, reading active Free/Basic/Gold and basic settings from runtime data access.

## Observations and errors

- **Logated events**: Successful loading of the active set of settings, lack of mandatory settings, conflict of duplicate active keys, validation error, error of connection to the database when reading settings, use of secret reference without disclosing the secret.
- **User errors**: There is no user UI in FB-002; future user error enforcement features should receive understandable messages at the level of the corresponding feature.
- **Developer/operational errors**: Incorrect seed/reference data, missing plan code, inaccessible database, mismatch of EF models and Database project, unsupported setting value type and attempt to read secret as plain value should be diagnosed through Serilog without secrets and redundant personal data.

## Success criteria * (required)*

### Measurable results

- **SC-001**: All MVP rates and their key limits from the BRD are presented in the database as reference data and can be checked by query without reviewing the source code.
- **SC-002**: 100% of the business settings included in the FB-002 scope are not available as hardcoded business values in JSON/YAML/static config files.
- **SC-003**: Runtime reading active settings for a typical plan request or setting key returns results in less than 1 second in a local development environment with normal base availability.
- **SC-004**: Schema compare/update FB-002 adds only new objects/setting data and does not contain operations to delete existing user or Identity data.
- **SC-005**: The future feature of the quota application can determine the limits of Free/Basic/Gold and the availability of custom link without a new architectural solution and without adding file business rules.

## Verification plan

- **Minimum local inspection**: perform `dotnet build Portal.sln`; separately fix if `Database.sqlproj` requires inaccessible SSDT/MSBuild tooling.
- **Backend checks**: Add or schedule focused tests to read tariffs, limits, capabilities, link generation rules and provider/runtime settings; check for missing/duplicate/non-valid setting errors.
- **UI checks**: verify that `Portal` has not received new sidebar/topbar/breadcrumb/profile/search items and that existing pages have not been visually modified within FB-002.
- **Database checks**: check build/validation `Database` project, schema compare diff, presence of constraints/indexes/reference data, absence of EF migrations, no loss of existing ZZXPH1ZZ/ZZXPH2ZZ objects and successful reading of active settings after sync.
- **Observability checks**: Check Serilog events for successful downloading settings and configuration errors; make sure logs do not contain secrets, API keys, tokens, passwords or redundant personal data.

## Assumptions

- FB-001 has already created `ChatWebApp`, a common MS SQL database, and a `chat`Z SQL diagram; FB-002 is built on top of this foundation, but places business settings in `dbo`, leaving `chat` only for future message/chat data.
- Before the emergence of a separate admin UI, the values of FB-002 are changed via `Database` project/schema workflow and controlled database sync.
- Specific Basic/Gold prices remain outside the scope because the BRD fixes them as a commercial solution outside the document.
- Runtime enforcement of quotas will be implemented in FB-004 and profile features; FB-002 is responsible for the data source, baseline reference data and reading settings.
- The secrets of the providers are in the agreed secret source outside the repository and outside the open settings tables; the database stores only non-secret values and links to secrets.
