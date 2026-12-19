# Implementation plan: Setting up a chat template

> **PARTIALLY SUPERSEDED BY FB-028 (2026-05-13)**: historical required-field builder, field validation/criticality/retry controls and `ChatTemplateRequiredFields` were removed from MVP. Retain only the simple template concepts: title, system prompt, dialog initiator, opening message, completion message and links. New feature work must use simple prompt flow (`Dialog instructions` + `Extraction rules`) and `ChatSessionStructuredDataState`.
**Branch**: `FB-005-chat-template-settings` | **Date**: 2026-04-30 | **Spec**: [spec.md](spec.md)  
**Input**: specification from `/specs/FB-005-chat-template-settings/spec.md`

**Note**: This plan was created by the `/speckit.plan` team for FB-005.

## Summary

Implement the `Chat Templates` user section in the Portal to create and edit chat templates: `/Chats` list, individual create/edit pages, inline mandatory field editor, server validation, ownership authorization, run `Database` scheme and EF Coretime model. Conditional branches, public links, ChatWebApp UI client and AI runtime remain outside scope. Technical approach: ASP.NET Core MVC/Razor without new frontend dependencies, shared MS SQL via `ApplicationDbContext`, schema source of truth - project `Database`, controlled schema compare/sync workflow as in FB-004.

## Technical Context

**Language/Version**: C# / .NET 8  
**Primary Dependencies**: ASP.NET Core MVC/Razor, ASP.NET Core Identity, EF Core, MS SQL, Serilog, xUnit/FluentAssertions, Bootstrap/INSPINIA and Font Awesome without new UI dependencies  
**Storage**: general MS SQL database; schema source of truth - project `Database`; runtime access - EF Core `ApplicationDbContext`; EF migrations are prohibited  
**Testing**: `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore`, `dotnet build Portal/Portal.csproj --no-restore`; complete `dotnet build Portal.sln` may require SSDT tooling for `Database.sqlproj`  
**Target Platform**: Portal ASP.NET Core web app on.NET 8  
**Project Type**: ASP.NET Core MVC/Razor modular monolith in current Solution  
**Performance Goals**: The template list and the editor opening should give a user result in less than 1 second with the available database and the usual number of MVP user templates  
**Constraints**: save route `{controller=Home}/{action=Main}/{id?}`, existing layout/topbar, Identity flow, Database-project schema workflow; add only agreed sidebar `Chat Templates` with route `/Chats`; do not add EF migrations, front-end build pipeline, new UI libraries or distributed components  
**Scale/Scope**: one CRUD/editor slice for chat templates and required fields: schema, EF models, controller, view models, Razor views, navigation, validation, tests, logging, quickstart and database checks

## Constitution Check

GATE: must pass to Phase 0 research. Repeat after Phase 1 design. *

- **Architecture of MVC/Razor**: PASS implementation remains in `Portal` through MVC controller, Razor views, `ApplicationDbContext` and `Database`.
- **BRD Product.Name counted**: PASS - covered by BRD 5.2.1, 5.2.3, 5.3, 6.2 US-003/US-004; US-005 conditional logic removed from scope.
- **Feature Backlog item selected**: PASS - implemented by `FB-005: Set up a chat template.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `specs/FB-005-chat-template-settings`, branch `FB-005-chat-template-settings`.
- **MVP/US market/out-of-scope checked**: PASS - Template customization is included in MVP; link management, ChatWebApp, AI runtime and conditional branches outside scope.
- **UI/navigation agreed to plan**: PASS - Owner has chosen Q1=A: a separate sidebar point for chat templates; after UI-refinement label agreed as `Chat Templates`, route remains `/Chats`, `/Chats/Create`, `/Chats/Edit/{id}`, inline required fields.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS - used existing layout, ibox, Bootstrap forms/tables, Font Awesome.
- **No accidental complication/distributed components**: PASS - new services are limited to Portal; microservices/workflow engines are not added.
- **Security/config/data Rules Complied with**: PASS - Identity authorization, antiforgery, server-side validation, no secrets, no business rules in files.
- **Database Project: Source of Truth for Schema**: PASS - new tables and constraints are added to `Database/dbo/Tables`.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE - no new tariff settings are added; quota enforcement for active chat templates is issued in FB-022.
- **Schema sync with remote target database planned**: PASS uses the same remote target and controlled schema compare/sync workflow as for FB-004.
- **EF Core Models and Database Project aligned**: PASS - EF models and `ApplicationDbContext` change with SQL objects.
- **Logging and error handling planned**: PASS - create/update/access denied/validation/save errors are logged through Serilog without prompt/regex/PII content.
- **Tests/tests added or scheduled**: PASS - planned tests for validation, ownership, field ordering and schema text checks; UI manual checks.
- **Documentation and specifications in Russian**: PASS.

## Project Structure

### Documentation (this feature)

```text
specs/FB-005-chat-template-settings/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── chats-mvc-contract.md
├── checklists/
│   └── requirements.md
└── tasks.md
```

### Source Code (repository root)

```text
Portal/
├── Controllers/
│   └── ChatsController.cs
├── Data/
│   └── ApplicationDbContext.cs
├── Models/
│   └── Chats/
│       ├── ChatTemplateModels.cs
│       └── ChatTemplateViewModels.cs
├── Views/
│   ├── Chats/
│   │   ├── Index.cshtml
│   │   ├── Create.cshtml
│   │   └── Edit.cshtml
│   └── Shared/
│       └── _Navigation.cshtml
No new services required for FB-005

Database/
└── dbo/Tables/
    ├── ChatTemplates.sql
    └── ChatTemplateRequiredFields.sql

Portal.Tests/
└── Chats/
    ├── ChatTemplateValidationTests.cs
    ├── ChatTemplateAuthorizationTests.cs
    └── ChatTemplateSchemaTests.cs
```

**Structure Decision**: FB-005 adds a separate feature folder `Models/Chats`, controller/viewsZ `Chats`, SQL objects in `Database`, and a point change shared navigation. Shared layout/topbar/default route does not change.

## Phase 0: Research

- Resolved: MVC routes will be conventional `/Chats`, `/Chats/Create`, `/Chats/Edit/{id}` with `[Authorize]`; default route does not change.
- Resolved: required fields are edited inline as indexed collection in create/edit form; JavaScript is allowed only for add/remove/reorder UX, all validation is repeated server-side.
- Resolved: Owner isolation is performed via `OwnerUserId` on `ChatTemplate`; other entries return `NotFound` to read/edit/update so as not to disclose presence.
- Resolved: `ChatTemplate` stores draft template settings for future ZZXPH1ZZ/ZZXPH2ZZ; public links and runtime sessions are not created.
- Resolved: `DialogInitiator`, `FieldValidationType`, `FieldCriticality` are stored as small integer enums with SQL check constraints.
- Resolved: custom regex is validated server-side via `Regex` compile/parse check before saving; regex/prompt values themselves are not written in logs.
- Resolved: `CompletionMessage` is stored as plain template text; variable substitution and allowed variable registry are not implemented in FB-005.
- Resolved: schema sync target inherited from FB-004 workflow; local changes remain in `Database` project, remote sync executed controlled schema compare/sync.

## Phase 1: Design

**Data model**: `ChatTemplate`, `ChatTemplateRequiredField`; enums `DialogInitiator`, `FieldValidationType`, `FieldCriticality`; view models `ChatTemplateListItemViewModel`, `ChatTemplateEditorViewModel`, `RequiredFieldEditorViewModel`.

**Contracts**: [contracts/chats-mvc-contract.md](contracts/chats-mvc-contract.md) describes MVC routes, form fields, validation and authorization contract.

**Quickstart/checks**: [quickstart.md](Zquickstart.md) records build/test commands, manual UI checks, schema compare/sync checks and no-EF-migration checks.

**Agent context**: `AGENTS.md` is updated between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` on `specs/FB-005-chat-template-settings/plan.md`.

## Post-Design Constitution Check

- **Architecture of MVC/Razor**: PASS.
- **BRD Product.Name counted**: PASS.
- **Feature Backlog item selected**: PASS.
- **Spec/branch naming complies with FB/FIX rule n**: PASS.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS.
- **Database Project: Source of Truth for Schema**: PASS.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: PASS.
- **EF Core Models and Database Project aligned**: PASS.
- **Logging and error handling planned**: PASS.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Complexity Tracking

> Complete only if there are violations of the Constitution Check that have been explicitly agreed upon.

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| No. | Not applicable. | Not applicable. |
