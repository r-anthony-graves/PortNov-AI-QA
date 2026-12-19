# Implementation plan: Deletion of advanced scripts

**Branch**: `FB-028-remove-advanced-scenarios` | **Date**: 2026-05-13 | **Spec**: [spec.md](spec.md)  
**Input**: specification from `specs/FB-028-remove-advanced-scenarios/spec.md`

**Note**: This plan was created by the `/speckit.plan` team for FB-028.

## Summary

Delete advanced strict collection from MVP: remove Advanced tab and branch/required-fields actions from Portal, remove advanced EFmodels/services/runtime path/tests, remove advanced schema objects from the Database project and leave a single supported runtime pathFor simple prompt + LLM-assisted `ChatSessionStructuredDataState`. Portal Sessions should display simple business JSON.pending/failed state to show `Unknown`. Pre-change UI baseline already prepared and passed: `Portal.UiTests/FB-028-remove-advanced-scenarios.cs`, 7/7.

## Implementation Notes

Completed 2026-05-13:

- Advanced tab/partials/scripts/actions, required-field/branch EF entities, strict field collection services and advanced Database table files/project includes removed.
- Runtime collection path simplified to simple prompt business JSON only; completion readiness now depends on completed simple `ChatSessionStructuredDataState`.
- Portal Sessions maps completed simple business JSON or displays `Unknown` for missing/pending/failed/unparseable simple state.
- Obsolete advanced tests removed or rewritten; FB-028 UI suite expanded from the pre-change 7-test baseline to 8 post-change tests including `Unknown`.
- Verification recorded in `quickstart.md`: backend focused tests 158/158 passed, schema/no-migrations tests 31/31 passed, FB-028 UI tests 8/8 passed.

## Technical Context

**Language/Version**: C# / .NET 8, Razor Views  
**Primary Dependencies**: ASP.NET Core MVC, Razor Views, EF Core, Identity, Serilog, Bootstrap/INSPINIA, Font Awesome, Playwright in ZZXPH0Z  
**Storage**: MS SQL via EF Core; scheme managed by `Database` project; FB-028 performs destructive removal of advanced objects via Database project/schema compare, EF migrations prohibited  
**Testing**: `dotnet build Portal.sln`; relevant `Portal.Tests` after deletion/rewriting advanced tests; `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter "FullyQualifiedName~FB028_RemoveAdvancedScenarios"`; post-change UI check for `Unknown` state  
**Target Platform**: Portal authenticated chat template/session UI and public ChatWebApp  
**Project Type**: ASP.NET Core MVC/Razor modular monolith + separate ChatWebApp project sharing MS SQL  
**Performance Goals**: do not degrade simple chat turn latency; delete advanced branch/field work from runtime path; Portal Sessions list remains page-size bounded  
**Constraints: do not change default route, Identity flow, link/password behavior, transcript persistence, simple promptparser, simple structured state, summary storage, attachment UI; no new env variables; no EF migrations; pre-change UIbaseline already passed  
**Scale/Scope**: `Portal/Controllers/ChatsController.cs`, chat editor partials/scripts/view models, `Portal/Services/ChatAi/*`, `Portal/Services/ChatSessions/ChatSessionDashboardQueryService.cs`, `ApplicationDbContext`, `Portal.Models`, `Database`, `Portal.Tests`, `Portal.UiTests`, `AGENTS.md`

## Constitution Check

GATE: must pass to Phase 0 research. Repeat after Phase 1 design. *

- **Architecture of MVC/Razor**: PASS changes remain in existing Portal MVC/Razor surfaces and ChatWebApp runtime.
- **BRD Product.Name counted**: PASS spec refers to BRD sections 1, 2, 3.1, 4, 5.0, 5.2.1, 5.4, 6.2 US-003, 6.3 US-011; advanced BRD items are revised as a removable MVP scope.
- **Feature Backlog item selected**: PASS - `docs/Feature-Backlog.md`, `ZFB-028: Deletion of advanced scripts'.
- **Bug Backlog item selected for bugfix**: NOT APPLICABLE - backlog feature, not FIX.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - branch/spec `FB-028-remove-advanced-scenarios`.
- **MVP/US market/out-of-scope checked**: MVP simple prompt, English UI/default prompt examples remain US-friendly.
- **UI/navigation agreed to plan**: PASS - owner chose full removal of Advanced tab and no transitional surface.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS - remaining editor/session UI keeps existing layout/classes.
- **Portal UI Conventions Complied with**: PASS - tab removal must keep remaining tabs stable; no new confirmation/notification pattern.
- **UI tests for UI changes scheduled**: PASS - `Portal.UiTests/FB-028-remove-advanced-scenarios.cs`; pre-change baseline passed 7/7; post-change add/update `Unknown` state coverage and rerun same filter.
- **Pre-fix UI reproduction for bugfix executed/planned**: NOT APPLICABLE.
- **Post-fix UI regression scheduled for bugfix**: NOT APPLICABLE.
- **Playwright browser-launch contract saved**: PASS - FB-028 UI tests use `UiBrowserLauncher`; no direct `Chromium.LaunchAsync`.
- **No accidental complication/distributed components**: PASS - deletion reduces runtime branches; no new services/processes.
- **Security/config/data Rules Complied with**: PASS - no secrets/config additions; owner approved destructive advanced data removal.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE - no new env variables or integrations.
- **Database Project: Source of Truth for Schema**: PASS - all schema removals go through `Database`.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE - no new settings/tariffs.
- **Schema sync with remote target database planned**: PASS - quickstart documents schema review/sync checks for destructive advanced object removal.
- **EF Core Models and Database Project aligned**: PASS - remove EF entities/DbSets/navigation and matching Database objects together.
- **Logging and error handling planned**: PASS - log simple collection lifecycle, legacy endpoint blocking/removal, schema cleanup outcome without PII.
- **Tests/tests added or scheduled**: PASS - pre-change UI baseline added/passed; backend/UI updates planned.
- **Documentation and specifications in Russian**: PASS.

## Project Structure

### Documentation (this feature)

```text
specs/FB-028-remove-advanced-scenarios/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── advanced-removal-contract.md
│   └── simple-session-ui-contract.md
└── tasks.md
```

### Source Code (repository root)

```text
Portal/
├── Controllers/ChatsController.cs
├── Views/Chats/_EditorTabs.cshtml
Views/Chats/_AdvancedTab.cshtml # Delete
Views/Chats/_BranchesTab.cshtml # Delete
├── Views/Chats/_EditorScripts.cshtml
├── Views/ChatSessions/Index.cshtml
├── Views/ChatSessions/Details.cshtml
├── Data/ApplicationDbContext.cs
├── Models/Chats/
├── Models/ChatSessions/
Services/Chats/ # delete branch rule service
Services/ChatAi/ # remove strict field/branch path

Database/
├── Database.sqlproj
└── dbo/Tables/
    ChatTemplates.sql # delete Advanced FeaturesEnabled
    ChatTemplateRequiredFields.sql # Delete
    ChatTemplateConditionalBranchRules.sql # Delete
    ChatTemplateConditionalBranchRuleFields.sql # Delete
    ChatSessionFieldValues.sql # Delete

Portal.Tests/
Portal.UiTests/
```

**Structure Decision**: FB-028 removes advanced surfaces across Portal UI, runtime services, tests and Database source. Simple prompt/structured-state files stay; dashboard mapping is simplified to `ChatSessionStructuredDataStates` only and displays `Unknown` when unavailable.

## Phase 0: Research

- Advanced UI removal -> resolved in [research.md](research.md): remove Advanced tab/partials/actions entirely; route old tab selection safely to Template.
- Runtime collection path -> resolved in [research.md](research.md): `StructuredDataCollectionService` becomes simple-only wrapper around `SimplePromptStructuredDataCollector`; strict field/branch services removed.
- Completion detection -> resolved in [research.md](research.md): completion readiness comes only from `ChatSessionStructuredDataState` and existing completion flow.
- Database destructive removal -> resolved in [research.md](research.md): remove advanced table files/project includes and `ChatTemplates.AdvancedFeaturesEnabled`; schema compare must show only approved objects.
- Dashboard `Unknown` state -> resolved in [research.md](research.md): list/detail display `Unknown` when current simple business JSON is missing/pending/failed/unparseable.
- Test migration -> resolved in [research.md](research.md): delete/update advanced-specific tests; keep FB-028 simple regression as primary UI guard.

## Phase 1: Design

**Data model**: [data-model.md](data-model.md) records retained simple entities and removed advanced entities/schema objects.

**Contracts**: [advanced-removal-contract.md](contracts/advanced-removal-contract.md) defines removed UI/routes/runtime/schema behavior; [simple-session-ui-contract.md](contracts/simple-session-ui-contract.md) defines Portal Sessions simple collected-data and `Unknown` behavior.

**Quickstart/checks**: [quickstart.md](quickstart.md) documents build, backend/UI filters, readiness/compose flow, schema review and `.env.example` no-op.

**Agent context**: `AGENTS.md` updated between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` to point at `specs/FB-028-remove-advanced-scenarios/plan.md`.

## Constitution Check

*Post-design re-check.*

- **Architecture of MVC/Razor**: PASS - design deletes MVC/Razor advanced partials/routes without adding architecture.
- **BRD Product.Name counted**: PASS - simple prompt remains MVP path.
- **Feature Backlog item selected**: PASS - FB-028.
- **Bug Backlog item selected for bugfix**: NOT APPLICABLE.
- **Spec/branch naming complies with FB/FIX rule n**: PASS.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS - Advanced tab removal and `Unknown` state are clarified.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: PASS.
- **UI tests for UI changes scheduled**: PASS.
- **Pre-fix UI reproduction for bugfix executed/planned**: NOT APPLICABLE.
- **Post-fix UI regression scheduled for bugfix**: NOT APPLICABLE.
- **Playwright browser-launch contract saved**: PASS.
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

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| No. | Not applicable. | Not applicable. |
