# Implementation Plan: The Basis of Solution

**Branch**: `FB-001-solution-foundation` | **Date**: 2026-04-28 | **Spec**: [spec.md](spec.md)  
**Input**: specification from `/specs/FB-001-solution-foundation/spec.md`

**Note**: This plan was created by the `/speckit.plan` team.

## Summary

FB-001 lays the architectural foundation of the Product.Name MVP: keep the existing `Portal` as ASP.NET Core MVC/Razor administrative application, add a separate `ChatWebApp` as ZZXPH10Z Core Razor Pages/Web App with Docker support, leave the `Database` of truth for MS SQL schema and enter a separate `chat`ZPH4ZZZ source. Chat business functions, tariffs, AI, mailings and dashboard scripts remain outside the scope of this feature.

## Technical Context

**Language/Version**: C# / .NET 8  
**Primary Dependencies**: ASP.NET Core MVC/Razor Views for `Portal`, ASP.NET Core Razor Pages for ZZXPH1Z, EF Core, ASP.NET Core Identity, Serilog, ZZXPH4Z and Font Awesome in ZZXPH2Z, MS ZZXPH5Z Database project  
**Storage**: one common MS SQL database; `Portal` remains in `dbo`, future `ChatWebApp` objects are created in `chat`; the scheme is managed by the `Database` project, then synchronized with the target database via schema compare/sync; EF migrations are prohibited  
**Testing**: minimally `dotnet build Portal.sln`; separate build of `Portal` and `ChatWebApp`; validation of `Database.sqlproj` via Visual Studio/SSDT when available; Docker build for `ChatWebApp`; manual check of start page/health response  
**Target Platform**: ASP.NET Core web applications on.NET 8, MS SQL, Linux Docker container for `ChatWebApp`  
**Project Type**: modular monolith in one Solution with the agreed exception: separate web project `ChatWebApp`, no microservice architecture  
**Performance Goals**: there are no specific runtime SLAs for FB-001; the solution structure should be clear to the new developer in 5 minutes, and the local build of `Portal` and `ChatWebApp` should be done by one solution build command  
**Constraints**: save route `Portal` `{controller=Home}/{action=Main}/{id?}`, layout/sidebar/topbar, Identity flow, Serilog, Database-project schema workflow, no EF migrations, no hardcoded secrets and no business settings in ZZXPH3Z config  
**Scale/Scope**: architectural foundation only: add `ChatWebApp`, Docker support, `chat` SQL, solution wiring and verification instructions; do not add chat UI/AI/business tables

## Constitution Check

GATE: must pass to Phase 0 research. Repeat after Phase 1 design. *

- **Architecture of MVC/Razor**: `Portal` remains ASP.NET Core MVC/Razor, `ChatWebApp` is aligned as a separate Razor Pages/Web App in the current Solution.
- **BRD Product.Name counted**: PASS - BRD sections 4, 4.1, 5.0 and 7 are taken into account.
- **Feature Backlog item selected**: PASS is implemented by FB-001: Basis of Solution.
- **MVP/US market/out-of-scope checked**: PASS is an MVP foundation and does not add post-MVP functions.
- **UI/navigation agreed to plan**: PASS spec detects no changes to sidebar/topbar/breadcrumb/profile/search and the minimum starting surface of `ChatWebApp`.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: `Portal` does not change the visual style; `ChatWebApp` does not introduce a new UI framework.
- **No accidental complication/distributed components**: PASS - a separate web project is added without microservices, queues and external workflow.
- **Security/config/data Rules Complied with**: PASS: No secrets are shared, no business settings are made into files, and critical configurations must be validated.
- **Database Project: Source of Truth for Schema**: PASS - `chat` scheme and future schema changes go through `Database`.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE – FB-001 does not add business settings/tariffs; file storage is prohibited.
- **Schema sync with remote target database planned**: PASS - FB-001 sync is required only when adding a `chat` circuit; verification must confirm `chat`, `dbo` retention and no data loss.
- **EF Core Models and Database Project aligned**: PASS - no new business models; when EF context wiring is added, the scheme remains managed by `Database`.
- **Logging and error handling planned**: PASS - Start/Stop, configuration errors, DB connection and Docker startup must be logged through Serilog without secrets.
- **Tests/tests added or scheduled**: PASS - planned build, UI/health, Docker and Database checks.
- **Documentation and specifications in Russian**: PASS - planned artifacts are conducted in Russian.

## Project Structure

### Documentation (this feature)

```text
specs/FB-001-solution-foundation/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
└── tasks.md
```

### Source Code (repository root)

```text
Portal/
├── Controllers/          # MVC controllers/actions
├── Views/                # Razor views
│   └── Shared/           # Layout, navigation, topbar, footer, partials
├── wwwroot/              # CSS/JS/static assets
├── Data/                 # ApplicationDbContext, if applicable
├── Models/               # View models/domain-facing models, if applicable
└── Areas/                # Identity/admin areas, if existing/needed

Database/                 # Source of truth for SQL schema
├── dbo/                  # Portal/Identity/UserProfile objects
└── chat/                 # ChatWebApp schema namespace, no business tables in FB-001

ChatWebApp/               # New ASP.NET Core Razor Pages/Web App
├── Pages/                # Minimal start/health page only in FB-001
├── wwwroot/              # Static assets if generated by template
├── Properties/           # launchSettings.json if generated by template
├── Dockerfile            # Docker support for ChatWebApp
├── Program.cs
└── ChatWebApp.csproj
```

**Structure Decision**: `Portal.sln`, the new `ChatWebApp/` directory, the `Database/` project to add the `chat` scheme, and `AGENTS.md` for reference to the current plan are addressed. `Portal/` must not change the existing navigation, layout, default route or Identity flow; only compatibility checks are allowed.

## Phase 0: Research

- Solve the `ChatWebApp`: ASP.NET Core Razor Pages/Web App template on.NET 8 with minimum start page and Dockerfile.
- Solve Database workflow: Add a `chat` SQL schema through the `Database` project, not through EF migrations.
- Solve verification workflow: separate mandatory local checks and checks depending on SSDT/Docker.
- There are no UI/navigation alternatives and are already agreed in spec; no return to clarification is required.

## Phase 1: Design

**Data model**: architectural components of `Portal`, `ChatWebApp`, `DatabaseSchema(dbo)`, `DatabaseSchema(chat)` and general connection configuration are designed; business entities of the chat are not designed.

**Contracts**: document route/UI contract for minimum starting surface `ChatWebApp`, Docker contract and Database schema contract for ZZXPH1ZZ/ZZXPH2ZZ.Z

**Quickstart/checks**: `dotnet build Portal.sln`, separate `ChatWebApp` assembly, Docker build `ChatWebApp`, check for the absence of EF migrations, check for ZZXPH3ZZ/ZZXPH4ZZ schemes via `Database` project and schema compare/sync in the presence of the target database.

**Task generation requirements**: when generating `tasks.md` observability must have separate checkboxes: verification of Serilog in `Portal`, plan/implementation of startup/error logging in `ChatWebApp`, verification of the absence of secrets and redundant personal data in the logs, final check of the diagnosis of configuration errors, database and Docker.

**Agent context**: updated `AGENTS.md` between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->`.

## Post-Design Constitution Check

- **Architecture of MVC/Razor**: PASS - The design saves `Portal` and adds a consistent Razor Pages `ChatWebApp`.
- **BRD Product.Name counted**: PASS artifacts reflect a single Solution, a separate `ChatWebApp`, Docker support and a common MS SQL base.
- **Feature Backlog item selected**: PASS – All solutions are limited to FB-001.
- **MVP/US market/out-of-scope checked**: PASS – Business chat functions and post-MVP elements are excluded.
- **UI/navigation agreed to plan**: There are no new navigation solutions.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS - `Portal` is unchanged.
- **No accidental complication/distributed components**: PASS – There are no microservices, queues or separate databases.
- **Security/config/data Rules Complied with**: PASS - no secrets, no EF migrations, no file-based business settings.
- **Database Project: Source of Truth for Schema**: `chat` is added via SQL project.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE - Not added.
- **Schema sync with remote target database planned**: PASS - quickstart describes schema compare/sync checks.
- **EF Core Models and Database Project aligned**: Business models are not added; schema namespace is fixed in the Database project.
- **Logging and error handling planned**: PASS - reflected in research/quickstart.
- **Tests/tests added or scheduled**: PASS - Quickstart covers build, Docker, UI/health, Database.
- **Documentation and specifications in Russian**: PASS.

## Complexity Tracking

> Complete only if there are violations of the Constitution Check that have been explicitly agreed upon.

| Violation | Why? | Why is the simpler option rejected? |
|-----------|-------------|-------------------------------------|
| No. | Not applicable. | Not applicable. |
