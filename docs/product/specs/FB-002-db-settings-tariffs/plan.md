# Implementation plan: Settings, tariffs and limits in the database

**Branch**: `FB-002-db-settings-tariffs` | **Date**: 2026-04-29 | **Spec**: [spec.md](spec.md)  
**Input**: specification from `/specs/FB-002-db-settings-tariffs/spec.md`

**Note**: This plan was created by the `/speckit.plan` team after the FB-002 specification.

## Summary

FB-002 adds a database-backed foundation for Product.Name business settings: Free/Basic/Gold tariffs, limits and capabilities, link generation rules, system restrictions, provider settings and runtime settings. All FB-002 objects are hosted in `dbo`; the `chat` scheme remains only for future chat data. The diagram is created only through the `Database` project, runtime reading is performed from the common MS SQL database through the EF Core/read layer in the `Portal`, and for the `ChatWebApp`, a compatible contract of future connection is fixed. UI for editing settings is not included in the feature area.

## Technical Context

**Language/Version**: C# / .NET 8  
**Primary Dependencies**: ASP.NET Core MVC/Razor Views for `Portal`, ASP.NET Core Razor Pages for ZZXPH1Z, EF Core, ASP.NETZ Core Identity, Serilog, MS SQL/SSDT Database project, ZZXPH4Z and Font Awesome without UI changes  
**Storage**: one common MS SQL database; schema source of truth - `Database`; FB-002 business settings are hosted in ZZXPH1Z; `chat` scheme is reserved only for data directly related to chat messages/sessions; schema changes go through SSDT/schema ZZXPH5Z; EF migrations are prohibited  
**Testing**: minimum `dotnet build Portal.sln`; focused backend checks/tests for reading settings and configuration errors; validation of `Database.sqlproj` through available MSBuild/SSDT; schema compare/update is made by the owner and used as a process of further updates; manual verification of the absence of UI/navigation changes  
**Target Platform**: ASP.NET Core web applications on.NET 8, MS SQL, current Solution with `Portal`, `ChatWebApp`, `Database`  
**Project Type**: a modular monolith in one Solution with a separate `ChatWebApp` as a consistent web project, without microservices and queues  
**Performance Goals**: reading an active tariff or setting key in a local environment should return in less than 1 second with an available database; directories should be indexed for runtime reading in code/key/status  
**Constraints**: save route `Portal` `{controller=Home}/{action=Main}/{id?}`, layout/sidebar/topbar, Identity flow, Database-project schema workflow, no EF migrations, no hardcoded business settings and no secrets in JSON/YAML/static config  
**Scale/Scope**: fundamental data/config feature: schema objects, reference data, runtime read contracts, validation/logging; without UI management, billing, quota enforcement in user scripts and provider delivery logic
**Clarified baseline values**: system limits `MaxAttachmentSizeMb=10`, `MaxMessagesPerSession=100`, `MaxValidationRetryAttempts=3`; random link rule `SlugLength=10`, `AllowedCharacters=A-Z a-z 0-9`, `MaxUniquenessAttempts=5`; lifecycle only `IsActive` + timestamps; missing required baseline setting = configuration, optional provider setting = missing disabled capability.

## Constitution Check

GATE: must pass to Phase 0 research. Repeat after Phase 1 design. *

- **Architecture of MVC/Razor**: PASS - `Portal` remains ASP.NET Core MVC/Razor; `ChatWebApp` is saved as a separate.NET web project; FB-002 adds the data/read layer without changing the architectural boundary.
- **BRD Product.Name counted**: PASS - implemented BRD 5.0, 5.2.2, 5.3, 5.7, 5.9.5, 8, 9 and 11.
- **Feature Backlog item selected**: PASS - implemented by FB-002: Settings, tariffs and limits in the database.
- **MVP/US market/out-of-scope checked**: PASS is an MVP foundation and does not add post-MVP elements.
- **UI/navigation agreed to plan**: PASS spec captures the absence of UI changes, new pages, forms and navigation points.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS - UI doesn't change.
- **No accidental complication/distributed components**: PASS does not add microservices, queues, separate databases or external workflow.
- **Security/config/data Rules Complied with**: PASS - Secrets are not stored in the database in plain text; business settings are not stored in files; bootstrap config is left only for start/secrets/environment.
- **Database Project: Source of Truth for Schema**: PASS - all tables/constraints/reference data is planned in `Database`.
- **Business settings/tariffs are stored in the database**: PASS is the primary goal of FB-002.
- **Schema sync with remote target database planned**: PASS - Quickstart requires review schema diff and confirmation of the target database by the owner before sync.
- **EF Core Models and Database Project aligned**: EF/read models must conform to SQL objects; migrations are prohibited.
- **Logging and error handling planned**: PASS - Serilog events are planned to download settings, missing/duplicate/invalid settings and DB errors without secrets.
- **Tests/tests added or scheduled**: PASS - planned build, backend read/validation tests, Database checks and UI no-change checks.
- **Documentation and specifications in Russian**: PASS - artifacts are kept in Russian.

## Project Structure

### Documentation (this feature)

```text
specs/FB-002-db-settings-tariffs/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── settings-read-contract.md
└── checklists/
    └── requirements.md
```

### Source Code (repository root)

```text
Portal/
├── Data/                 # ApplicationDbContext/read models or query wiring, if implemented here
├── Models/               # Settings/domain-facing models, if local pattern uses Models
├── Services/             # Runtime settings read service/cache/validation, if local pattern uses Services
└── Views/Shared/         # Must remain unchanged for FB-002 unless compatibility fix is required

ChatWebApp/
├── Program.cs            # DI/configuration wiring for shared settings reader, if needed
└── ...                   # No client chat UI changes in FB-002

Database/
├── dbo/                  # Existing Portal/Identity objects plus FB-002 business settings
└── chat/                 # Only data directly related to chat messages/sessions in future features
```

**Structure Decision**: affects `Database/` for schema/reference data, `Portal/` for runtime read access to settings, and spec documentation. `ChatWebApp/` does not receive direct DI/runtime- integration into FB-002; for it, a compatible contract of future connection is fixed. `Portal/Views`, navigation, Identity pages and default route shall not change in FB-002.

## Phase 0: Research

- Resolved: Normalized plan/limit/capability tables plus key/value tables for provider/runtime settings are placed in the `dbo` scheme.
- The initial Free/Basic/Gold, baseline system limits and random link rule are controlled via `Database` project/reference data workflow, without EF migrations.
- The database stores non-secret values and secret references, but not plaintext credentials.
- Resolved: runtime read pattern should validate mandatory baseline settings as configuration errors, and missing optional provider settings should be treated as disabled.
- Resolved: lifecycle limited to `IsActive` + timestamps; future scheduling/version history outside scope.
- Resolved: schema sync/update workflow is executed by the owner through schema compare/update; this process is confirmed for FB-002 and remains valid for further updates to the Database project.

## Phase 1: Design

**Data model**: `dbo.Plan`, `dbo.PlanLimit`, `dbo.PlanCapability`, `dbo.LinkGenerationRule`, `dbo.SystemLimit`, `dbo.ProviderSetting`, `dbo.RuntimeSetting`, `dbo.SettingScope` or ZZXPH8Z equivalent entities are designed; unique keys, active flags, value types, validation constraints and timestamps are provided without the ZZXPH9Z model.

**Contracts**: internal contract reading settings is implemented in `Portal` and is a compatible contract for the future `ChatWebApp` connection: obtaining an active code plan, obtaining limits/capabilities, obtaining setting by provider/scope/key, processing ZZXPH3Z values.

**Quickstart/checks**: `dotnet build Portal.sln`, Database project validation, schema compare/sync checklist, SQL verification queries for Free/Basic/Gold, system limits, random link rule and settings, backend checks/tests for settings reader, check for no EF migrations and UI/navigation changes.

**Agent context**: updated `AGENTS.md` between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->`.

## Post-Design Constitution Check

- **Architecture of MVC/Razor**: PASS design adds data foundation without changing UI/MVC boundaries.
- **BRD Product.Name counted**: PASS - research/data-model/contracts covers database-backed business settings, tariffs, limits, link rules and provider/runtime settings.
- **Feature Backlog item selected**: PASS - scope is limited to FB-002.
- **MVP/US market/out-of-scope checked**: PASS - enforcement, billing and admin UI are left to future features.
- **UI/navigation agreed to plan**: PASS - No UI, no-change checks included.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS doesn't change.
- **No accidental complication/distributed components**: PASS is a shared database and current.NET projects.
- **Security/config/data Rules Complied with**: PASS - secret references instead of plaintext secrets; no file-based business settings.
- **Database Project: Source of Truth for Schema**: PASS.
- **Business settings/tariffs are stored in the database**: PASS.
- **Schema sync with remote target database planned**: PASS - schema compare/update is made by the owner; quickstart fixes the process of further updates and post-sync checks.
- **EF Core Models and Database Project aligned**: PASS - data-model fixes the correspondence of SQL and read models.
- **Logging and error handling planned**: PASS - contract/quickstart covers settings errors.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Complexity Tracking

> Complete only if there are violations of the Constitution Check that have been explicitly agreed upon.

| Violation | Why? | Why is the simpler option rejected? |
|-----------|-------------|-------------------------------------|
| No. | Not applicable. | Not applicable. |
