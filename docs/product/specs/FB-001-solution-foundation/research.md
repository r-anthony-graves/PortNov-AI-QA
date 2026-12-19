# Research: The Basis of Solution

## Decision: `ChatWebApp` created as ASP.NET Core Razor Pages/Web App

**Rationale**: The option is consistent in the specification and is suitable for a minimal client web surface without a premature API contract or MVC structure. Razor Pages provides a separate web project, a proprietary `Program.cs`, a simple start page and a natural foundation for the future of mobile chat UI from FB-007.

**Alternatives considered**:
- ASP.NET Core MVC project: closer to `Portal`, but for `ChatWebApp` FB-001 creates an extra controller/view layer.
- Minimal API + static files: lighter, but worse fixes the future Razor UI structure of the client chat.

## Decision: `Portal` remains in `dbo`, `ChatWebApp` objects are placed in the `chat` SQL circuit

**Rationale**: Separating schemas saves the current Identity/UserProfile objects of `Portal` in `dbo` and gives a clear boundary for future chat tables without a separate database and without a microservice architecture. This simplifies future schema compare, facility audits and potential base scaling.

**Alternatives considered**:
- All objects in `dbo`: easier now, but mixes administrative and chat objects.
- Separate base for `ChatWebApp`: Prematurely complicates MVP and violates the requirement of a common MS SQL base.

## Decision: `chat` SQL schema added via `Database` project

**Rationale: The constitution prohibits EF migrations and direct ad-hoc schema changes. The diagram should be designed as a SQL project object, included in `Database.sqlproj` and verified using build/schema compare. No business tables are added to FB-001, so the expected diff is limited to the `chat` scheme itself.

**Alternatives considered**:
- EF migration: Prohibited by the draft constitution.
- Manual SQL on target database: prohibited and not reproducible.
- Delay schema to FB-007: Increases the risk that the first chat objects will be accidentally created in `dbo`.

## Decision: Docker support is only required for `ChatWebApp`

**Rationale**: BRD explicitly requires Docker support for a web chat application. For the FB-001, a Dockerfile is sufficient to assemble and run the `ChatWebApp`; the production compose/deployment pipeline remains outside the scope.

**Alternatives considered**:
- Docker compose for the whole system: premature and beyond foundation features.
- Docker support for `Portal`: may already exist, but is not subject to FB-001.

## Decision: Checks are divided into mandatory and environment-dependent

**Rationale**: `dotnet build Portal.sln` and a separate `ChatWebApp` assembly must be a minimum local check. `Database.sqlproj` may require Visual Studio/SSDT, and Docker build may depend on the installed Docker, so these checks are mandatory in the plan, but allow a documented local blocker.

**Alternatives considered**:
- Require SSDT and Docker on any machine: Increases the risk of false locks.
- Completely skip SSDT/Docker checks: reduces confidence in the basic FB-001 requirement.
