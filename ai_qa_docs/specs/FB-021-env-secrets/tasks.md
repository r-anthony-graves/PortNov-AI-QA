---
Description: "Problems to implement FB-021: standard secret management via.env"
---

# Tasks: Standard Secret Management through.env

**Input**: design documents from `/specs/FB-021-env-secrets/`
**Prerequisites**: plan.md (required), spec.md (required), research.md, data-model.md, contracts/env-configuration-contract.md, quickstart.md

**Tests**: Backend tests are required in `Portal.Tests`, as the feature changes bootstrap configuration, validation, error behavior.and data access startup. UI tests are not required because the user's UI does not change.

**Observability**: You need to check Serilog/error handling and no secrets in logs, exception messages, tracked config and test output.

**Organization: Tasks are grouped by user story so that each story can be implemented and verified independently.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: can be executed in parallel if the files are different and there is no dependency
- **[Story]**: user story to which the task relates (`US1`, `US2`, `US3`).
- The description specifies the exact path to the file or explicitly states that the task does not change files.

## Path Conventions

- **Startup/configuration**: `Portal/Program.cs`, `Portal/Portal.csproj`, `Portal/appsettings.json`
- **Data access**: `Portal/Data/ApplicationDbContext.cs`
- **LiteLLM**: `Portal/Services/ChatAi/LiteLlmProviderSettings.cs`
- **Tests**: `Portal.Tests/Configuration/`
- **Docs/contracts**: `specs/FB-021-env-secrets/`, `.env.example`, `README.md`, `.specify/`
- **Database schema**: schema changes are not part of FB-021; do not add EF migrations

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Prepare the feature structure and test surface without changing runtime behavior.

- [x] T001 Verify that `specs/FB-021-env-secrets/spec.md` contains no UI/navigation changes, no Database schema diff, and `.env.example` mandatory.
- [x] T002 Check that `specs/FB-021-env-secrets/plan.md` contains PASS/NOT APPLICABLE on all Constitution Check gates.
- [x] T003 [P] Create a `Portal.Tests/Configuration/` folder for configuration/secrets tests.
- [x] T004 [P] Check the current state of `.gitignore` and confirm that `.env` and `.env.*` are ignored and `.env.example` is not ignored.
- [x] T005 [P] Check the current secret-risk locations in `Portal/appsettings.json`, `Portal/Program.cs`, `Portal/Data/ApplicationDbContext.cs` and `Portal/Services/ChatAi/LiteLlmProviderSettings.cs`.
- [x] T006 [P] Check current secret-risk locations and alias variables in `Util/docker-compose.yml`.

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose: A common framework that blocks user stories.

**Critical: You cannot start a user story work until this phase is complete.

- [x] T007 Add `DotNetEnv` version of `3.1.1` to `Portal/Portal.csproj`.
- [x] T008 Create a shared bootstrap helper to boot `.env` without overwriting existing environment variables to `Portal/Configuration/EnvBootstrapper.cs`.
- [x] T009 Create shared secret/config validation helper with secure error messages in `Portal/Configuration/SecretConfiguration.cs`.
- [x] T010 Update `Portal/Program.cs` to `.env` boot early through `EnvBootstrapper` before reading the dependent configuration.
- [x] T011 Update `Portal/Program.cs` so that Serilog console logging remains default and Elasticsearch sink is enabled only when `Serilog:Elasticsearch:Uri` is valid without hardcoded URI.
- [x] T012 Update `Portal/Program.cs` so that configuration-related logs/errors does not output secret values or credential-bearing URIs.
- [x] T013 [P] Create `.env.example` with `ConnectionStrings__DefaultConnection`, `LiteLlm__ApiKey`, `LiteLlm__BaseUrl`, `LiteLlm__Model`, `Serilog__Elasticsearch__Uri`, `Authentication__Google__ClientId`, `Authentication__Google__ClientSecret` and secure placeholders.
- [x] T014 Update `README.md` with a short local `.env` setup and a link to `specs/FB-021-env-secrets/quickstart.md`.
- [x] T015 [P] Confirm in `specs/FB-021-env-secrets/quickstart.md` that the validation commands correspond to the actual test and variable names.
- [x] T016 Update `Util/docker-compose.yml` to use `ConnectionStrings__DefaultConnection`, `LiteLlm__ApiKey`, `LiteLlm__BaseUrl`, `LiteLlm__Model` from environment/ZZXPH5ZZ without secret-bearing fallback defaults.

**Checkpoint**: DotNetEnv is available, bootstrap helpers are created, `.env.example` and docs are ready, user stories can be implemented.

---

## Phase 3: User Story 1 - Local Run with No Tracked Secrets (Priority: P1)

**Goal**: A developer can run Portal with DB and LiteLLM secrets from the ZZXPH0ZZ/runtime environment, without secrets in tracked config/code.

**Independent Test**: ask `ConnectionStrings__DefaultConnection` and `LiteLlm__ApiKey` through environment-like source, check configuration binding/resolver tests and no hardcoded fallback.

### Tests / Verification for User Story 1

- [x] T017 [P] [US1] Add `ConnectionStrings__DefaultConnection` reading success tests from the environment-like configuration to `Portal.Tests/Configuration/DatabaseConnectionConfigurationTests.cs`.
- [x] T018 [P] [US1] Add error tests for missing `ConnectionStrings__DefaultConnection` without disclosing string/password connection to `Portal.Tests/Configuration/DatabaseConnectionConfigurationTests.cs`.
- [x] T019 [P] [US1] Add successful reading tests and missing-key behavior for `LiteLlm__ApiKey` to `Portal.Tests/Configuration/LiteLlmConfigurationTests.cs`.
- [x] T020 [P] [US1] Add `.env` no-clobber precedence tests to `Portal.Tests/Configuration/EnvConfigurationTests.cs`.

### Implementation for User Story 1

- [x] T021 [US1] Remove real `ConnectionStrings:DefaultConnection` from `Portal/appsettings.json` and replace the secure non-secret placeholder or remove the section.
- [x] T022 [US1] Update `Portal/Data/ApplicationDbContext.cs` so that `OnConfiguring` reads ZZXPH2ZZ/ZZXPH3ZZ through the safe configuration path and does not have a hardcoded fallback.
- [x] T023 [US1] Update `Portal/Services/ChatAi/LiteLlmProviderSettings.cs` to `LiteLlm__ApiKey` read only from runtime configuration and missing/empty key makes provider unusable with secure diagnostics.
- [x] T024 [US1] Update `Portal/Program.cs` so that `ApplicationDbContext` receives a connection string from validated configuration during service registration where feasible.
- [x] T025 [US1] Run `dotnet test Portal.Tests/Portal.Tests.csproj --filter Configuration` and record the result in `specs/FB-021-env-secrets/quickstart.md`.

Checkpoint: User Story 1 is functional and verifiable independently.

---

## Phase 4: User Story 2 - Unified Secrets Policy for the Project (Priority: P1)

**Goal*: The project has a single secret/bootstrap variables naming and documentation standard, and future integrations are required to update `.env.example`.

**Independent Test**: `.env.example`, `.specify/memory/constitution.md`, `.specify/templates/spec-template.md`, `.specify/templates/plan-template.md`, `.specify/templates/tasks-template.md` shows a mandatory `.env.example` check.

### Tests / Verification for User Story 2

- [x] T026 [P] [US2] Add the test or documented `.env.example` required variable coverage to `Portal.Tests/Configuration/EnvConfigurationTests.cs`.
- [x] T027 [P] [US2] Check that `specs/FB-021-env-secrets/contracts/env-configuration-contract.md` lists all variables from `.env.example` and does not contain real secret values.

### Implementation for User Story 2

- [x] T028 [US2] Update `.env.example` so that each variable has a destination comment, a required/optional hint, and a safe placeholder.
- [x] T029 [US2] Check and update `.specify/memory/constitution.md` if necessary so that the `.env.example` rule for new connections and integrations is mandatory.
- [x] T030 [US2] Check and update `.specify/templates/spec-template.md` if necessary so that future specs capture the variables `.env.example`, secret/non-secret status and placeholders.
- [x] T031 [US2] Check and update the `.specify/templates/plan-template.md` if necessary so that the Constitution Check includes the `.env.example` gate.
- [x] T032 [US2] Check and update `.specify/templates/tasks-template.md` if necessary so that future tasks include update/check `.env.example`.
- [x] T033 [US2] Update `specs/FB-021-env-secrets/quickstart.md` with the final list of variables and actual validation commands.

Checkpoint: User Story 2 is functional and verifiable independently.

---

## Phase 5: User Story 3 (Priority: P2)

**Goal: The environment operator and the auditor can make sure that secrets don’t fall into logs, tracked files and test output.

**Independent Test: run configuration tests and repository scan; make sure missing-secret diagnostics are called key/section, but do not disclose values.

### Tests / Verification for User Story 3

- [x] T034 [P] [US3] Add safe diagnostic messages for missing DB/LiteLLM configuration to `Portal.Tests/Configuration/SecretDiagnosticTests.cs`.
- [x] T035 [P] [US3] Add tests that `Serilog__Elasticsearch__Uri` is missing without a drop in startup logging configuration in `Portal.Tests/Configuration/SerilogConfigurationTests.cs`.
- [x] T036 [P] [US3] Add tests that credential-bearing `Serilog__Elasticsearch__Uri` is not reflected in safe diagnostic output in `Portal.Tests/Configuration/SerilogConfigurationTests.cs`.

### Implementation for User Story 3

- [x] T037 [US3] Remove hardcoded Elasticsearch credential-bearing URI from `Portal/Program.cs` and replace runtime configuration path `Serilog:Elasticsearch:Uri`.
- [x] T038 [US3] Check `Portal/Program.cs`, `Portal/appsettings.json`, `Portal/Data/ApplicationDbContext.cs`, `Portal/Services/ChatAi/LiteLlmProviderSettings.cs` for the absence of `Password=`, `User ID=dev`, `User Id=dev`, Z`Bearer `, ZZXPH8Z, known legacy secret fragments.
- [x] T039 [US3] Check `Util/docker-compose.yml`, `Portal.UiTests/portal-ui.local.runsettings` and tracked `appsettings*.json` for no real secret values and legacy aliases ZZXPH3ZZ/ZZXPH4ZZ.
- [x] T040 [US3] Run `dotnet test Portal.Tests/Portal.Tests.csproj --filter Configuration` and confirm that the test output does not contain secret values.

Checkpoint: User Story 3 is functional and verifiable independently.

---

## Final Phase: Polish & Cross-Cutting Concerns

**Purpose**: Final check and overall improvements.

- [x] T041 Update `specs/FB-021-env-secrets/quickstart.md` with actual results of build/test/smoke checks.
- [x] T042 Check that `.env.example` contains all new variables with secure placeholders and no real secrets.
- [x] T043 Check no secrets/connection strings/tokens in tracked files through the command from `specs/FB-021-env-secrets/quickstart.md`.
- [x] T044 The compose uses canonical variables without secret defaults and legacy aliases.
- [x] T045 Perform a minimum build of `dotnet build Portal.sln` from the root of the repository; completed, but `Database.sqlproj` requires SSDT targets outside the dotnet CLI, so.NET projects are further verified.
- [x] T046 Run `dotnet test Portal.Tests/Portal.Tests.csproj --filter Configuration` from the root of the repository; the task does not change files.
- [x] T047 Confirm that the UI has not changed and Playwright UI tests in `Portal.UiTests` are not required for FB-021; the task does not change files.
- [x] T048 Confirm that `Database/` project is not modified for FB-021, schema compare/sync is not required and EF migrations are not added.
- [x] T049 Check observability: configuration errors are diagnosed, Serilog does not log secret values, optional Elasticsearch sink is skipped without local drop.
- [x] T050 Verify `AGENTS.md` so that the SPECKIT block continues to refer to `specs/FB-021-env-secrets/plan.md`.

---

## Dependencies & Execution Order

- **Setup (Phase 1)**: no dependencies.
- **Foundational (Phase 2)**: Depends on Setup and blocks all user stories.
- **US1 (Phase 3)**: depends on Foundational; MVP scope.
- **US2 (Phase 4)**: Depends on Foundational; can run parallel to US1 after ZZXPH0ZZ/ZZXPH1ZZ if files do not conflict.
- **US3 (Phase 5)**: depends on US1 for the final leak scan for runtime implementation; test tasks T032-ZT034 can be prepared after Foundational.
- **Final Phase**: after US1, US2 and US3.

## Parallel Execution Examples

### Setup

```text
T003 can run in parallel with T004, T005, and T006.
```

### User Story 1

```text
T017, T018, T019, and T020 can be drafted in parallel before T021-T024 implementation.
```

### User Story 2

```text
T026 and T027 can run in parallel. T029-T032 touch separate Spec Kit files and can be parallelized with care.
```

### User Story 3

```text
T034, T035, and T036 can be drafted in parallel. T038 and T039 can run after implementation changes settle.
```

## Implementation Strategy

### MVP First

1. Complete Phase 1.
2. Complete Phase 2.
3. Complete Phase 3 / User Story 1.
4. Validate with `dotnet test Portal.Tests/Portal.Tests.csproj --filter Configuration`.

### Incremental Delivery

1. Foundation ready.
2. Add US1 and validate local startup secrets behavior.
3. Add US2 and validate `.env.example` governance.
4. Add US3 and validate leak-safe diagnostics.
5. Run final build/test/scan checks.

## Notes

- Do not add EF migrations or Code First schema workflow.
- Do not add a new UI framework, icon pack or frontend build pipeline.
- UI does not change; Playwright UI tests are not required unless the implementation affects pages or startup behavior visible in UI.
- If the implementation still affects UI/startup smoke, check the `http://localhost:64921/Chats` standard from `AGENTS.md`.
- If a new connection or integration is added, be sure to update `.env.example` in the same feature.
- Real secrets are prohibited in `.env.example`, tracked `appsettings*.json`, code, SQL seed, logs and test output.
- Each task must be specific and doable without hidden context.
