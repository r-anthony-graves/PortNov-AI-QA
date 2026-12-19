# Implementation plan: Correction of deleting the chat link

**Branch**: `FIX-002-fix-chat-link-delete` | **Date**: 2026-05-04 | **Spec**: [spec.md](spec.md)
**Input**: specification from `/specs/FIX-002-fix-chat-link-delete/spec.md`

**Note**: This plan was created by the `/speckit.plan` team for FIX-002.

## Summary

Fix the deletion of the chat link on which `ChatSessions` already exists: instead of physically deleting the used link, performsoft-delete, hide it from tab `Chat links`, make a public URL inaccessible to new customers, save historicalsessions and permanently reserve a pair of `ChatLinkServerId + IdentifierNormalized`. Physical deletion is allowed for unused links ifThe user experience remains the same. The implementation requires synchronous modification of `Portal` EF models/services and`Database` project, backend tests and feature-specific Playwright UI test to remove used link through existingconfirmation dialog.

## Technical Context

**Language/Version**: C# / .NET 8  
**Primary Dependencies**: ASP.NET Core MVC/Razor at `Portal`, EF Core, ASP.NET Core Identity, Serilog, Bootstrap/INSPINIA, Font Awesome, xUnit/FluentAssertions, Playwright at `Portal.UiTests`  
**Storage**: MS SQL via EF Core for business/runtime data; schema controlled by `Database` project; for FIX-002 add soft-delete/archive state to `dbo.ChatLinks` via SQL project/schema compare, not EF migrations  
**Testing**: `dotnet build Portal.sln`; `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~ChatLink"`; UI readiness `GET http://localhost:64921/Chats`; `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FIX_002"` after Portal launch  
**Target Platform**: ASP.NET Core web application `Portal` and public solver flow used by `ChatWebApp`  
**Project Type**: ASP.NET Core MVC modular monolith with separate agreed `ChatWebApp` in Solution  
*Performance Goals**: Removal of links and return to edit page/tab links are completed in less than 3 seconds.Local load; public link lookup remains single-row lookup on server/identifier  
**Constraints**: Save route `{controller=Home}/{action=Main}/{id?}`, existing chat-template tabs, confirmation dialog, notification stack,Identity ownership checks, Database-project schema workflow; do not add EF migrations; do not cascadingly delete `ChatSessions`;Do not reuse deleted identifiers  
**Scale/Scope**: Narrow bugfix slice: `ChatLinks` model/table, `ChatLinkService`, `LinkResolutionService`, chat link tests, one UI script for removing used link, Database schema diff for soft-delete state

## Constitution Check

GATE: must pass to Phase 0 research. Repeat after Phase 1 design. *

- **Architecture of MVC/Razor**: The PASS fix remains within existing MVC controller/service/Razor boundaries and does not change the default route.
- **BRD Product.Name counted**: PASS - covered by BRD 5.2.2, 6.2 US-006, 6.3 US-009 and 7 in terms of link management and history preservation.
- **Feature Backlog item selected**: PASS is bugfix `FIX-002` associated with `ZFB-006: Chat link management does not occupy the Feature Backlog number.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - branch/spec directory `FIX-002-fix-chat-link-delete`.
- **MVP/US market/out-of-scope checked**: PASS - Basic MVP flow link management is patched; no new out-of-scope features are added.
- **UI/navigation agreed to plan**: PASS spec captures the existing delete button in tab `Chat links`, without a new page/navigation.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS - existing table, `ibox`, Font Awesome `fa-trash` and tab layout are saved.
- **Portal UI Conventions Complied with**: PASS - Uses the existing confirmation dialog and notification stack; native ZZXPH0ZZ/ZZXPH1ZZ is not added.
- **UI tests for UI changes scheduled**: PASS - add `Portal.UiTests/FIX-002-fix-chat-link-delete.cs` or equivalent feature-specific class with readiness check `GET http://localhost:64921/Chats` and run through `portal-ui.local.runsettings`.
- **No accidental complication/distributed components**: PASS - no services, queues, microservices or new UI dependencies are added.
- **Security/config/data Rules Complied with**: PASS - ownership/antiforgery is stored; session data is not deleted; secrets / config are not changed.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE – No new connections, secrets and bootstrap variables are added.
- **Database Project: Source of Truth for Schema**: PASS - soft-delete column/state is added via `Database/dbo/Tables/ChatLinks.sql`, not via migrations/ad-hoc SQL.
- **Business settings/tariffs are stored in the database**: Not APPLICABLE - business settings/tariffs is not changing.
- **Schema sync with remote target database planned**: PASS - schema compare/sync should apply `ChatLinks` soft-delete state and check for no cascade delete at sessions.
- **EF Core Models and Database Project aligned**: PASS - `Portal.Models.ChatLinks.ChatLink` and `ApplicationDbContext` must conform to `Database` schema.
- **Logging and error handling planned**: PASS - logged successful soft-delete, denied/missing delete and persistence conflicts without PII/secrets.
- **Tests/tests added or scheduled**: PASS - backend tests, schema tests, resolver tests, UI deletion test and build are scheduled.
- **Documentation and specifications in Russian**: PASS.

## Project Structure

### Documentation (this feature)

```text
specs/FIX-002-fix-chat-link-delete/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── chat-link-delete-contract.md
└── checklists/
    └── requirements.md
```

### Source Code (repository root)

```text
Portal/
├── Controllers/
│   └── ChatsController.cs                 # existing delete POST redirect/notifications
├── Data/
│   └── ApplicationDbContext.cs             # ChatLink mapping/default/filter expectations
├── Models/
│   └── ChatLinks/
│       ├── ChatLinkModels.cs               # DeletedUtc/soft-delete state
│       └── ChatLinkViewModels.cs           # only if list item needs state exposure
└── Services/
    └── ChatLinks/
        ├── ChatLinkService.cs              # soft-delete used links; filter deleted links
        └── LinkResolutionService.cs        # deleted links resolve as unavailable

Database/
└── dbo/
    └── Tables/
        └── ChatLinks.sql                   # DeletedUtc nullable column/default/index considerations

Portal.Tests/
└── ChatLinks/
    ├── ChatLinkAuthorizationTests.cs       # delete behavior and ownership
    ├── ChatLinkResolutionApiTests.cs       # deleted link public state
    └── ChatLinkSchemaTests.cs              # schema includes soft-delete state/no cascade

Portal.UiTests/
└── FIX-002-fix-chat-link-delete.cs         # delete used link through UI confirmation
```

**Structure Decision**: Changes are limited to the existing chat links module, SQL table definition and tests.The `_LinksTab.cshtml` Razor markup changes only if you want to link notification/test selectors; no new navigation is created.

## Phase 0: Research

- Resolved: Used `ChatLink` is removed via soft-delete, not via cascade delete or nulling FK. This saves historical `ChatSessions`, avoids loss of transcript/session data, and eliminates FK conflict.
- Resolved: minimum schema state - nullable `DeletedUtc` in `dbo.ChatLinks`. It is sufficient for filtering, deletion auditing and `NULL` secure default for existing links.
- Resolved: `IsActive` and `DeactivatedUtc` remain business state for manual link deletion; `DeletedUtc` is lifecycle state“removed from management/public use”. Deleted link should not be activated, updated or regenerated.
- Resolved: `UX_ChatLinks_ServerIdentifier` unique index should continue to take into account deleted rows. This permanently backs up deleted identifiers and prevents old public URLs from reviving in a new sense.
- Resolved: Owner lists and `FindOwnedLinkAsync` for update/activate/deactivate/regenerate/delete must exclude deleted links, except delete flow before the first deletion. Repeated delete returns controlled "not found".
- Resolved: Public resolver must find deleted link as existing, but return inaccessible public status withoutcreate a new session; if the contract does not have a separate deleted status, use the existing secure `Inactive`.
- Resolved: Unused links can be physically deleted, but for simplicity and uniformity implementation can soft-delete alllinks. If you select soft-delete all, backend tests are updated with the new invariant: delete always hides the link andIt keeps the row.
- Resolved: UI remains the same: confirmation dialog on delete button and redirect back to `Edit(..., tab=links)` with notification stack.

## Phase 1: Design

**Data model**: `ChatLink.DeletedUtc: DateTime?`; SQL column `[DeletedUtc] DATETIME2(7) NULL`; state transitions Active/Inactive -> Deleted; deleted links excluded from owner management list, update/activate/deactivate/regenerate and public ready flow; `ChatSession.ChatLinkId` FK stored.

**Contracts**: [contracts/chat-link-delete-contract.md](contracts/chat-link-delete-contract.md) fixes MVC POST delete behavior, service result rules, public resolver result for deleted links and identifier reservation rule.

**Quickstart/checks**: [quickstart.md](Zquickstart.md) describes build, backend tests, schema checks, UI readiness and Playwright run. `.env.example` is not checked except to confirm the absence of new variables.

**Agent context**: `AGENTS.md` is updated between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` on `specs/FIX-002-fix-chat-link-delete/plan.md`.

## Post-Design Constitution Check

- **Architecture of MVC/Razor**: PASS.
- **BRD Product.Name counted**: PASS.
- **Feature Backlog item selected**: PASS.
- **Spec/branch naming complies with FB/FIX rule n**: PASS.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: PASS.
- **UI tests for UI changes scheduled**: PASS.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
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
