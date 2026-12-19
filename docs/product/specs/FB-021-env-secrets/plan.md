# Implementation plan: Standard Secret Management through.env

**Branch**: `FB-021-env-secrets` | **Date**: 2026-05-02 | **Spec**: [spec.md](spec.md)
**Input**: specification from `/specs/FB-021-env-secrets/spec.md`

**Note**: This plan was created by the `/speckit.plan` team for FB-021.

## Summary

Implement a unified development approach to secrets and bootstrap settings through local `.env`: add a package`DotNetEnv`, upload `.env` to startup without overwriting real environment variables, remove real credentials from startuptracked `Portal/appsettings*.json`, `Portal/Program.cs`, `ApplicationDbContext` and `Util/docker-compose.yml`, bring the LiteLLM/Elasticsearch/DB configuration to the safe binding/validation model.`.env.example`, documentation and backend tests for successful reading, missing-secret behavior and no diagnostic leaks.The UI and Database schema do not change.

## Technical Context

**Language/Version**: C# / .NET 8  
**Primary Dependencies**: ASP.NET Core MVC/Razor in `Portal`, EF Core, ASP.NET Core Identity, Serilog, `DotNetEnv` 3.1.1 for local boot `.env`, xUnit/FluentAssertions for backend tests  
**Storage**: MS SQL via EF Core for business data and business settings; the schema is managed by the `Database` project;FB-021 schema diff is missing; `.env` is only used for bootstrap secrets and environment-specific credentials  
**Testing**: `dotnet build Portal.sln`, `dotnet test Portal.Tests/Portal.Tests.csproj --filter <filter>` for configuration/secrets tests; UI tests are not required because the UI does not change, but smoke `GET http://localhost:64921/Chats` is applicable for manual launch check  
**Target Platform**: ASP.NET Core web application `Portal`; `ChatWebApp` does not receive direct LiteLLM secret  
**Project Type**: ASP.NET Core MVC modular monolith with separate agreed `ChatWebApp` in Solution  
*Performance Goals**: There are no dedicated custom performance goals; `.env` is downloaded once at startup and should not add runtime lookup to custom flows.  
**Constraints**: Save route `{controller=Home}/{action=Main}/{id?}`, layout/sidebar/topbar, Identity flow, Database-project schema workflow, EF banmigrations, prohibition of real secrets in tracked files and logs, mandatory update of `.env.example` for new filesconnection/integration  
**Scale/Scope**: One security/config slice: `Portal` startup/configuration, `ApplicationDbContext`, LiteLLM settings resolver, Serilog Elasticsearch sink configuration, `Util/docker-compose.yml`, `.env.example`, docs/tests/templates/constitution checks

## Constitution Check

GATE: must pass to Phase 0 research. Repeat after Phase 1 design. *

- **Architecture of MVC/Razor**: PASS is saved by ASP.NET Core MVC/Razor, only the bootstrap configuration changes.
- **BRD Product.Name counted**: PASS is covered by BRD 4.1, 5.0, 7 and 11 in terms of general database, source secret prohibition and LiteLLM dependency.
- **Feature Backlog item selected**: PASS - implemented by `docs/Feature-Backlog.md`, `ZFB-021: Removing legacy secrets from code and configuration'.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - branch and spec directory: `FB-021-env-secrets`.
- **MVP/US market/out-of-scope checked**: PASS - security/compliance hardening is included in the MVP; secret store/rotation/deployment pipeline outside the scope.
- **UI/navigation agreed to plan**: PASS - UI no changes, spec clearly recorded no UI/nav impact.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS - UI doesn't change.
- **Portal UI Conventions Complied with**: NOT APPLICABLE - tabs/confirmation dialog/notifications is not affected.
- **UI tests for UI changes scheduled**: NOT APPLICABLE - The UI is unchanged; the smoke `/Chats` remains a manual launch check if necessary.
- **No accidental complication/distributed components**: PASS - new service/queue/secret store is not added; only startup package for local `.env`.
- **Security/config/data Rules Complied with**: PASS - real secrets are derived from tracked files; business settings remain in MS SQL; bootstrap secrets go through runtime configuration.
- **`.env.example` Updated for New Connections/Integrations**: PASS - plans variables `ConnectionStrings__DefaultConnection`, `LiteLlm__ApiKey`, `LiteLlm__BaseUrl`, `LiteLlm__Model`, `Serilog__Elasticsearch__Uri`,`Authentication__Google__ClientId`, `Authentication__Google__ClientSecret` if available/used; no real values; `Util/docker-compose.yml` must use the same canonicalNames without secret defaults.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE - schema changes are missing.
- **Business settings/tariffs are stored in the database**: PASS - LiteLLM provider URL/model and business settings are not transferred to `.env`; `.env` only for secret/bootstrap layer.
- **Schema sync with remote target database planned**: NOT APPLICABLE - schema diff is missing.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE: Models and schema do not change.
- **Logging and error handling planned**: Configuration errors and missing secrets are diagnosed without secret values.
- **Tests/tests added or scheduled**: PASS - backend tests for configuration binding/missing secrets/leak-safe diagnostics; build check.
- **Documentation and specifications in Russian**: PASS.

## Project Structure

### Documentation (this feature)

```text
specs/FB-021-env-secrets/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── env-configuration-contract.md
└── checklists/
    └── requirements.md
```

### Source Code (repository root)

```text
Portal/
├── Program.cs                         # load .env early; configure Serilog from safe config
├── Portal.csproj                      # add DotNetEnv package
├── appsettings.json                   # remove real DB connection string
├── appsettings.Development.json       # only safe placeholders/non-secrets if needed
├── Data/
│   └── ApplicationDbContext.cs         # remove hardcoded fallback; require configured connection string
└── Services/
    └── ChatAi/
        └── LiteLlmProviderSettings.cs  # validate API key from runtime config only

Portal.Tests/
└── Configuration/
    ├── EnvConfigurationTests.cs
    ├── DatabaseConnectionConfigurationTests.cs
    └── LiteLlmConfigurationTests.cs

.env.example                           # safe sample registry for required/optional variables
.gitignore                             # ensure .env is ignored, .env.example is allowed
README.md or feature quickstart docs    # local setup instructions
Util/
└── docker-compose.yml                  # consume canonical env variables without secret defaults
```

**Structure Decision**: Changes limited to bootstrap configuration in `Portal`, tests in `Portal.Tests`, `.env.example` anddocumentation. `Database`, UI views/controllers and `ChatWebApp` do not require functional changes for FB-021.

## Phase 0: Research

- Resolved: use `DotNetEnv` 3.1.1 because the package is designed for `.env` in.NET, available on NuGet, supports `TraversePath`, `NoClobber` and.NET configuration provider ZZXPH4 mapZZ -> `:`.
- Resolved: `.env` loads only for local/development bootstrap prior to reading dependent configuration; real environment variables must take precedence over `.env`.
- The canonical variable format is double accent for nested.NET configuration, such as `ConnectionStrings__DefaultConnection` and `LiteLlm__ApiKey`.
- Resolved: `ApplicationDbContext` should not have hardcoded connection string fallback; missing connection string is configuration error.
- Resolved: Serilog Elasticsearch sink should not be built from URIs with embedded credentials in the code; sink is turned on only if runtime configuration is securely set.
- Resolved: `Util/docker-compose.yml` is included in scope FB-021; compose must use `ConnectionStrings__DefaultConnection` for Portal/ChatWebApp and `LiteLlm__ApiKey` for Portal without password-bearingback fall defaults.
- Resolved: `.env.example` becomes mandatory for registry/sample connections and integrations, and `.env` remains ignored and not tracked.

## Phase 1: Design

**Data model**: There are no new business/Database entities. Only configuration keys and validation rules described in [data-model.md] (data-model.md) are planned.

**Contracts**: [env-configuration-contract.md] (contracts/env-configuration-contract.md) captures variable names, required/optional status, secret classification, placeholders and error behavior.

**Quickstart/checks**: [quickstart.md](Zquickstart.md) describes the creation of local `.env`, build/test commands, the smoke launch of Portal, the `.env.example` validation, the search for real secrets and the absence of Database schema diff.

**Agent context**: `AGENTS.md` is updated between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` on `specs/FB-021-env-secrets/plan.md`.

## Post-Design Constitution Check

- **Architecture of MVC/Razor**: PASS.
- **BRD Product.Name counted**: PASS.
- **Feature Backlog item selected**: PASS.
- **Spec/branch naming complies with FB/FIX rule n**: PASS.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: NOT APPLICABLE.
- **UI tests for UI changes scheduled**: NOT APPLICABLE.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS.
- **`.env.example` Updated for New Connections/Integrations**: PASS.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE.
- **Business settings/tariffs are stored in the database**: PASS.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Complexity Tracking

> Complete only if there are violations of the Constitution Check that have been explicitly agreed upon.

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| No. | Not applicable. | Not applicable. |
