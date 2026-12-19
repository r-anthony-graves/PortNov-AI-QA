# Specification of the feature: Standard Secret Management through.env

**Feature Branch**: `FB-021-env-secrets`
**Created.**: 2026-05-02  
**Status**: Draft  
**Input description**: “A standard approach to key and secret management in a project should be implemented. Need to.install a packet to use.env variables and transfer the used secrets there. Right now, that's for sure--Database connection and connection to LiteLLM.

## Purpose and boundaries

- **Purpose of the user script**: Project owner and developers must run Portal/ChatWebApp without secrets in trackedfiles using a single and documented `.env` approach for local development and environment variables forLaunch environments.
- Outside the region: Full external secret store, rotation of secrets, production deployment pipeline, UIediting secrets, transferring the provider/limit business settings from the database to files. For FB-021, an exception has been agreed:LiteLLM endpoint/base URL and model name are bootstrap runtime configuration for local Portal/compose launch and are setvia ZZXPH0ZZ/environment variables along with API key.
- **User roles affected**: Developer, project owner, environment operator; end users of Portal and ChatWebApp do not receive new UI scripts.
- **BRD compliance**: Implements `docs/Product.Name-BRD.md` sections 4.1 (Single Solution and Common MS SQL Base), 5.0 (file configuration is not available)Used for business settings, 7 Security (API keys and secrets are not stored in source code), 11AI dependency.
- **backlog correspondence**: Implements `docs/Feature-Backlog.md`, ‘ZFB-021: Removing Legacy Secrets from Code and Configuration’.
- **MVP/US market/out-of-scope check**: Ficha is included in the MVP as security/compliance hardening for the US market and CCPA boundaries; does not affect out-of-scope BRD elements such as external SLA, HIPAA or enterprise secret management.

## Clarifications

### Session 2026-05-02

- Q: Should the Constitution require `.env.example` to be updated when implementing new connections and integrations? A: Yes, eachnew connection or integration with environment variables, secrets, tokens, keys, connection strings orbootstrap options should update `.env.example` in the same feature secure placeholders without real secrets.
- Q: Should `Util/docker-compose.yml` be included in the scope of `.env`/Secrets verification? A: Yes, the compose stack should use the sameCanonical variables from ZZXPH2ZZ/ZZXPH3ZZ, do not contain secret-bearing defaults and do not specify individual aliases such as `PORTAL_DB_CONNECTION`or `LITELLM_API_KEY` without explicit mapping.

## UI, navigation and coordination * (required for UI changes) *

- **Pages affected**: Nope.
- **Shapes affected**: Nope.
- **Affected tables/lists**: Nope.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: No, because the user UI does not change.
- **Selected and agreed decision**: No UI is added; verification is limited to no launch regressions and the availability of existing pages.
- **Component style**: Not applicable; `_Layout`, `_Navigation`, `_TopNavbar`, `ibox`, Bootstrap and Font Awesome are not modified.
- **Portal UI Conventions**: Not applicable; tabs, confirmation dialog, and notifications do not change.

## User scripts and check *(required)*

### User Story 1 - Local Run without Tracked Secrets (Priority: P1)

As a developer, I want to put local database and LiteLLM connection values in `.env` to run Portal without saving passwords, keys and connection string in the repository.

**Why is this a priority?**: This eliminates direct security risk from `Portal/appsettings.json`, `Portal/Program.cs` and AI integration before further development of FB-008.

**Independent verification**: After removing the secrets from the tracked configuration, the developer adds a local `.env`.Launches Portal and checks that the application connects to MS SQL and uses LiteLLM key only from runtimeenvironment.

**Acceptance scenarios**:

1. **Dano.** In the repository there is no real database password, ** when** the developer sets a connection string in the local `.env`, ** then** Portal starts and receives `DefaultConnection` from the environment variables.
2. **Dano.** The LiteLLM API key is specified only in the local `.env`, ** when** the AI engine requests provider settings, **then** the key is available to the runtime code but is not written to tracked configs, UIs or logs.

---

### User Story 2 - Unified Secrets Policy for the Project (Priority: P1)

As a project owner, I want to have one standard for naming and downloading secrets so that new integrations don’t add hardcoded credentials to code, JSON, or SQL seed.

**Why is this a priority?**: Without an explicit standard, the following AI, email/SMS, webhooks, and ELK features will repeat different insecure patterns.

**Independent verification**: Repository review shows `.env.example`, updated documentation and no real secrets in tracked files; tests cover the lack of silent fallback to hardcoded values.

**Acceptance scenarios**:

1. **Dano.** The developer opens the project for the first time ** when** he reads the local documentation and `.env.example`, **then** heSees mandatory variable names for databases, LiteLLM and discovered legacy secrets without real values.
2. **Dano.** There is no mandatory secret, ** when the runtime flow depends on it starts ** then the system reports the diagnosable configuration error without disclosing the secret value.

---

### User Story 3 - Check for no leaks (Priority: P2)

As an environment operator, I want to make sure that secrets don’t get into the logs and artifacts of the build to reduce the risk of keys and passwords being compromised.

**Why is this a priority?**: Secrets can be leaked not only through source code, but also through Serilog, exception messages, copied appsettings, and test output.

**Independent verification**: Run relevant tests and manual smoke-checks with incorrect/missing secrets; make sure error messages do not contain connection string, API key, or credentials.

**Acceptance scenarios**:

1. **Dano.** LiteLLM returns an error or the key is missing, ** when ** the error is logged, ** then ** the log contains the name of the configuration source/variable and the error category, but not the key value.
2. **Dano.** The database connection is not configured, ** when ** Portal cannot start or open a data-backed page, ** then ** the diagnosis does not disclose the password or the full secret connection string.

### Border cases

- `.env` is absent in the local environment: the application must use the usual environment variables/user secrets, and for mandatory secrets to give a clear configuration error.
- The value of the variable is empty or contains spaces: the system must consider the secret invalid and not substitute development default with real credentials.
- Tracked `appsettings*.json`, `Program.cs`, SQL seed, Docker/compose files and test runsettings should not have real passwords, API keys or embedded credentials.
- `.env.example` should contain only variable names and safe placeholders.
- `Util/docker-compose.yml` must not contain a fallback connection string with a password; Portal and ChatWebApp in compose must receive a DB connection string from `ConnectionStrings__DefaultConnection`, and Portal must receive a LiteLLM key from `LiteLlm__ApiKey`.
- LiteLLM endpoint/base URL and model name for local Portal/compose launch are agreed bootstrap runtimeconfiguration exception and set through ZZXPH0ZZ/ZZXPH1ZZ; the secret is API key (`LiteLlm__ApiKey`). This exception doesn't carry.Other business-managed provider settings from MS SQL to files.

## Requirements * (required)*

### Functional requirements

- **FR-001**: The system MUST support standard loading of variables from local `.env` for development scenarios through a consistent NuGet package without requiring manual file parsing.
- **FR-002**: The system MUST receive `ConnectionStrings:DefaultConnection` from runtime configuration/environment and not store a real connection string with a password in tracked `Portal/appsettings*.json`.
- **FR-003**: The system MUST receive the LiteLLM API key from runtime configuration/environment and not store it in tracked files, seed/settings database, UI or logs.
- **FR-004**: The system MUST delete or replace with secure placeholders all detected hardcoded credentials,including connection string databases and embedded credentials for external services such as Elasticsearch sink.
- **FR-005**: The system MUST add `.env.example` with mandatory and optional variables without real values.
- **FR-006**: The system MUST ensure that local `.env` is excluded from git tracking and tracked sample files do not allow you to accidentally connect to real services with secrets.
- **FR-007: The system MUST document the variable naming standard for nested.NET configuration keys, including the connection string, LiteLLM key, and detected legacy service credentials.
- **FR-008**: The system MUST fail fast or return a diagnosable configuration error for flows where there is no mandatory secret, without falling back on hardcoded real defaults.
- **FR-009**: The system MUST be compatible with ASP.NET Core configuration precedence: environment-specificAppsettings, user secrets, and environment variables can be used, but real secrets should not be included.repository.
- **FR-010: The system MUST cover the new configuration rules with backend tests, including successful reading from the environment-like source and errors in the absence of mandatory secrets.
- **FR-011**: The Constitution and Speckit Templates MUST enshrine a rule: each future feature adding a connection orIntegration with environment configuration, updates `.env.example` with canonical variable names, secure placeholders, andNo real secrets.
- **FR-012**: `Util/docker-compose.yml` MUST read secrets and connection strings through canonical variables from the ZZXPH1ZZ/runtime environment,not have secret-bearing fallback defaults or enter alternative variable names without documented mapping`.env.example`.

### Authorization and security

- **AUTH-001: No new user roles, policies, or UIs are introduced.
- **AUTH-002**: POST/state-changing actions are not added; the CSRF behavior of existing UI flows does not change.
- **AUTH-003**: Identity APIs and password hashing do not change; Google OAuth secrets, if present locally, must follow the same runtime configuration standard and not fall into tracked files.
- **AUTH-004**: Logs, exception messages, and test output should not disclose secret values full of connection strings with passwords or authorization headsers.

### Data and models

- **Substances**: No new business entities are introduced.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: MS SQL via EF Core remains the source of runtime/business data.
- **Business settings/tariffs/limits**: Not transferred to `.env`; according to BRD 5.0, they remain in MS SQL. `.env` is used onlyBootstrap secrets and environment-specific credentials. Agreed exclusion of FB-021: `LiteLlm__BaseUrl` and `LiteLlm__Model`allowed in `.env` as bootstrap runtime configuration for Portal/compose so that environments can explicitly select LiteLLMendpoint/model without tracked config values.
- **File configuration**: `.env` is allowed only for local secrets/environment; tracked `appsettings*.json` may containdefaults/placeholders. `.env.example` is a mandatory registry/sample- file for all new connections and integrations.Using environment variables or bootstrap secrets.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: No need.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: It does not apply because schema sync is not required.
- **Checking plan after schema sync**: Not applicable; it is sufficient to confirm the absence of changes in the `Database` project and the successful connection of Portal to the existing database through runtime secret.

## Observations and errors

- **Logated events**: Startup/configuration validation status for mandatory secret bindings, LiteLLM configuration missing/invalid, database configuration missing/invalid; no secrets and no full connection string.
- **User errors**: User UI does not change; runtime configuration errors must manifest as existing pages/diagnostics error without revealing secrets.
- **Developer/operational errors**: Logs should specify the name of the missing variable or configuration section, affected service and remediation hint, but not the secret value.

## Success criteria * (required)*

### Measurable results

- **SC-001**: 100% of the known secrets from scope (MS SQL connection string, LiteLLM API key, hardcoded)Elasticsearch credentials) are absent from tracked source and tracked configurations.
- **SC-002**: A new developer can prepare a local `.env` from a sample file and start a data-backed Portal flow no more than 10 minutes after receiving real secrets outside the repository.
- **SC-003**: In the absence of a mandatory secret, at least one automatic test confirms the diagnosable error without disclosing the value of the secret.
- **SC-004**: A repository search for known secret patterns does not find real passwords, API keys, bearer tokens, or embedded service credentials in tracked files.
- **SC-005**: For 100% new connections and integrations in future feature-spec/tasks, there is an explicit `.env.example` update validation.
- **SC-006**: Compose run uses variables from the ZZXPH0ZZ/runtime environment without tracked secret defaults; `Util/docker-compose.yml` check does not find real DB passwords or LiteLLM keys.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal.sln` or the relevant build of the current solution after adding the package and changing the configuration.
- **Backend checks**: Add/update tests in `Portal.Tests` for secret/configuration binding, missing required values and LiteLLM settings resolver; check that errors do not disclose values.
- **Testing `.env.example`**: Confirm that `.env.example` is created/updated for databases, LiteLLM and discovered legacy secrets, and the Constitution and Speckit templates require such an update for future connections and integrations.
- **Compose checks**: Check `Util/docker-compose.yml`: both services use `ConnectionStrings__DefaultConnection` from the environment, only `portal` receives `LiteLlm__ApiKey`, secret-bearing defaults are absent, `.env.example` contains the desired values for compose.
- **UI checks**: UI does not change; no new Playwright tests are required. For regression, existing smoke access to `/Chats` is sufficient if the application is raised to test the launch from `.env`.
- **Launching UI tests**: If the implementation affects UI or startup behavior, check `GET http://localhost:64921/Chats`; if the Portal is not running,pick up the `docker compose -f Util/docker-compose.yml up --build -d` stack, wait for `/Chats`, run the relevant `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter <filter>`, then stop the compose stack if it wasIt's only up for the test.
- **Database checks**: Schema compare/sync is not required; check that the `Database` project does not contain schema diff for this feature and that the Portal connects to the existing database via an environment variable.

## Assumptions

- Within this feature, `.env` is a local development mechanism; for production/staging, real environment variables or secret store are used, but with the same configuration key names.
- `Portal` remains the primary place to connect to MS SQL and LiteLLM; `ChatWebApp` does not get direct access to LiteLLM secret.
- The `Util/docker-compose.yml` Compose stack is used for local Portal/ChatWebApp launch and must follow the same `.env.example` policy as a regular local launch.
- If additional tracked secrets are found during implementation, they are included in the scope of this feature as a cleanup of the same risk class.
- Provider URL/model for LiteLLM within FB-021 is transmitted via `LiteLlm__BaseUrl` and `LiteLlm__Model` as bootstrap runtimeThe API key is considered a secret and should only be transmitted via runtime configuration. Othersprovider/business settings remain in MS SQL unless a separate feature-spec agrees otherwise.
