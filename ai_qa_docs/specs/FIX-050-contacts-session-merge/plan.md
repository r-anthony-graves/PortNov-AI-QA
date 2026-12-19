# FIX-050 Contacts session merge

** Branch**: `FIX-050-contacts-session-merge` | **Date**: 2026-06-26 | ** Specification**: `specs/FIX-050-contacts-session-merge/spec.md`
**Input data**: owner report and attached Contacts table HTML.

## Summary

FB-057 Contacts so that table headsers are English and incremental contact extraction aggregates datacollected in one owner/session into one contact, including name captured outside the raw phone/email message.

## Technical context

**Language/version**: C# / .NET 8  
**Basic dependencies**: ASP.NET Core MVC, Razor Views, EF Core, Identity, Bootstrap/INSPINIA, Font Awesome  
**Warehouse**: existing MS SQL schema, no Database changes  
**Testing**: xUnit/FluentAssertions in `Portal.Tests`, Playwright in `Portal.UiTests` through `UiBrowserLauncher`  
**Target platform**: ASP.NET Core MVC Portal  
**Type of project**: modular monolith  
**Productivity objectives**: avoid broad contact scans beyond owner/session/key-scoped queries  
**Limitations**: no new UI framework, no EF migrations, no schema change, keep delete/session filter behavior unchanged  
**Scale/volume**: Contacts view, contact extraction/merge services, focused tests/spec docs

## Constitutional review

- **Architecture of MVC/Razor**: PASS - existing Razor view and scoped services.
- **BRD Product.Name counted**: PASS - owner contact data visibility.
- **Feature Backlog item selected**: PASS - `FB-057: Contacts`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE.
- **Bug Backlog item selected for bugfix**: PASS - `FIX-050` in `docs/Bug-Backlog.md`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `FIX-050-contacts-session-merge`.
- **Dedicated git branch created for bugfix**: PASS - current branch `FIX-050-contacts-session-merge`.
- **Final commit for bugfix scheduled**: PASS - `fix(FIX-050): contacts session merge`.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS - owner explicitly requested English headers.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: PASS - existing table/confirmation/notifications retained.
- **UILib examples reviewed for UI/navigation**: PASS - `UILib/table_basic.html`.
- **UI tests for UI changes scheduled**: PASS - `Portal.UiTests/FIX-050-contacts-session-merge.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS - expected failing UI test before production fix.
- **Post-fix UI regression scheduled for bugfix**: PASS.
- **Playwright browser-launch contract saved**: PASS - use `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE - no schema changes.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS - existing contact extraction logs remain.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

### Documentation of this feature

```text
specs/FIX-050-contacts-session-merge/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/Views/Contacts/Index.cshtml
Portal/Services/Contacts/ContactExtractionService.cs
Portal/Services/Contacts/ContactMergeService.cs
Portal.Tests/Contacts/
Portal.UiTests/FIX-050-contacts-session-merge.cs
Portal.UiTests/FB-057-contacts-section.cs
```

**Decision on structure**: keep changes in existing Contacts service/view/test files; no schema/config changes.

## Phase 0: Research

- Root cause 1: headers were implemented from original Russian spec text and locked by FB-057 UI test.
- Root cause 2: extraction uses only current message, so name/phone/email in separate turns are not one candidate.
- Root cause 3: merge only finds contacts by phone/email key; it does not consider contacts already linked to the same owner/session.
- Decision: enrich candidates from current session state/draft and merge existing owner/session-linked contacts when a new key arrives.

## Phase 1: Design

**Data model**: no model changes.  
**Contracts**: Contacts table headers change; contact extraction upsert semantics add session-linked merge candidate.  
**Quick start/checkout**: see `quickstart.md`.  
**Backlog closeout**: update `docs/Bug-Backlog.md` to `[x]` after pre/post UI trace, backend tests and build.  
**Agent context**: `AGENTS.md` points to this plan.

## Tracking complexity

| Violation | Why? | Why a simpler option was rejected |
|-----------|--------------|----------------------------------------|
| No. | No. | No. |
