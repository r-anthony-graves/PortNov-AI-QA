# Data Model: The Basis of Solution

FB-001 does not add the business essence of chat, sessions, tariffs, campaigns or AI. The model describes the architectural components and Database namespace that must exist before the implementation of subsequent features.

## Entity: PortalProject

**Appointment**: ASP.NET Core MVC/Razor administrative application.

**Key attributes**:
- `ProjectName`: `Portal`
- `ProjectPath`: `Portal/Portal.csproj`
- `DefaultRoute`: `{controller=Home}/{action=Main}/{id?}`
- `UiShell`: `_Layout`, `_Navigation`, `_TopNavbar`, footer, INSPINIA/Bootstrap/Font Awesome
- `DatabaseSchema`: `dbo`

**Validation rules**:
- The project remains in `Portal.sln`.
- Default route, layout/sidebar/topbar and Identity flow do not change in FB-001.
- Portal/Identity/UserProfile objects remain in `dbo`.

## Entity: ChatWebAppProject

**Appointment**: A separate client web application for future chat by link recipients.

**Key attributes**:
- `ProjectName`: `ChatWebApp`
- `ProjectPath`: `ChatWebApp/ChatWebApp.csproj`
- `ProjectType`: ASP.NET Core Razor Pages/Web App
- `TargetFramework`: `net8.0`
- `DockerSupport`: `ChatWebApp/Dockerfile`
- `DatabaseSchema`: `chat`

**Validation rules**:
- The project is located near `Portal`, not inside `Portal`.
- The project was added to `Portal.sln`.
- FB-001 contains only a minimum start page or health response without business chat features.
- It does not depend on MVC controllers `Portal`.

## Entity: DatabaseProject

**Appointment**: Source of Truth for MS SQL schema.

**Key attributes**:
- `ProjectName`: `Database`
- `ProjectPath`: `Database/Database.sqlproj`
- `SchemaProvider`: SQL Server database project
- `PortalSchema`: `dbo`
- `ChatSchema`: `chat`

**Validation rules**:
- All schema changes go through `Database.sqlproj`.
- EF migrations are not added.
- FB-001 does not add chat business tables.
- Schema compare/sync shall not remove or alter existing `dbo` objects in an unexpected manner.

## Entity: SqlSchema

**Appointment**: Logical separation of objects of the common MS SQL base.

**Field**:
- `Name`: `dbo` or `chat`
- `OwnerArea`: `Portal` for `dbo` for `ChatWebApp` for `chat`
- `ContainsBusinessTablesInFB001`: `false`

**Relationships**:
- `PortalProject` uses `SqlSchema(dbo)`.
- `ChatWebAppProject` uses `SqlSchema(chat)`.
- `DatabaseProject` operates both circuits.

## State Transitions

1. `Repository has Portal + Database` -> `ChatWebApp project added to solution`.
2. `Database has dbo only` -> `Database has dbo + chat schema`.
3. `No Docker support for ChatWebApp` -> `ChatWebApp Dockerfile present and buildable`.
4. `Foundation incomplete` -> `Foundation ready for FB-002/FB-007 after build and Database checks`.
