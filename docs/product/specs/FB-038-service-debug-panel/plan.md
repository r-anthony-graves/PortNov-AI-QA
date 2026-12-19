# Implementation plan: Runtime debug panel of service messages

** Branch**: `FB-038-service-debug-panel` | **Date**: 2026-05-22 | ** Specification**: [spec.md](./spec.md)  
**Input data**: specification from `specs/FB-038-service-debug-panel/spec.md`

## Summary

FB-038 adds a common runtime-only service debug panel to the existing footer Portal. Access to link and panelis determined by authenticated login/email using an optional `ServiceDebugPanel__LoginPattern` template from environment/.env with support for `*`. Communicationsadded via reusable server-side service/sink, stored only in bounded in-memory process buffer, live-publishedc open panels through a separate SignalR debug hub/topic and do not affect the MS SQL/Database project.

## Technical context

**Language/version**: C# / .NET 8  
**Basic dependencies**: ASP.NET Core MVC, Razor Views, Identity, SignalR, Serilog, Bootstrap/INSPINIA, Font Awesome  
**Warehouse**: Runtime-only in-memory storage for service debug messages; MS SQL/EF Core/Database project not used  
**Testing**: `dotnet test Portal.Tests/Portal.Tests.csproj --filter FB038`; `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FB038` via `Portal.UiTests/UiBrowserLauncher.cs`  
**Target platform**: ASP.NET Core web application  
**Type of project**: ASP.NET Core MVC modular monolith  
**Productivity objectives**: footer render does not perform DB calls; buffer is limited to the number of messages on login  
**Limitations**: Save route `{controller=Home}/{action=Main}/{id?}`, layout/sidebar/topbar, Identity flow, Database-project schema workflow; do not add DB persistence, new frontend pipeline or separate admin page  
**Scale/volume**: shared service/debug component, dedicated debug SignalR hub, footer UI, CSS/JS, env examples, backend tests and feature-specific UI test file

## Constitutional review

GATE: passed to Phase 0 research. Retest after Phase 1 design: PASS. *

- **Architecture of MVC/Razor**: PASS is implemented via shared Razor ViewComponent/partial and existing footer.
- **BRD Product.Name counted**: PASS supports observability from `docs/Product.Name-BRD.md` sections 5.9 and 7.
- **Feature Backlog item selected**: PASS - `docs/Feature-Backlog.md`, `FB-038`.
- **Feature Backlog Closeout Planned**: PASS - after implementation and checks, update only the FB-038 string to `[x]`.
- **Bug Backlog item selected for bugfix**: NOT APPLICABLE.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `FB-038-service-debug-panel`.
- **Dedicated git branch created for bugfix**: NOT APPLICABLE.
- **Final commit for bugfix scheduled**: NOT APPLICABLE.
- **MVP/US market/out-of-scope checked**: PASS is an internal diagnostics helper that does not change the BRD out-of-scope.
- **UI/navigation agreed to plan**: PASS - owner prompt chose footer link and inline footer expansion.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: PASS - used by ZZXPH0ZZ/ZZXPH1ZZ; tabs/confirmation/notifications is not applicable.
- **UILib examples reviewed for UI/navigation**: PASS - `UILib/layouts.html`, `UILib/widgets.html`, `UILib/buttons.html`.
- **UI tests for UI changes scheduled**: PASS - `Portal.UiTests/FB-038-service-debug-panel.cs`, readiness `GET http://localhost:64921/Chats`.
- **Pre-fix UI reproduction for bugfix executed/planned**: NOT APPLICABLE.
- **Post-fix UI regression scheduled for bugfix**: NOT APPLICABLE.
- **Playwright browser-launch contract saved**: PASS - use `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS - no microservices/queues/storage.
- **Security/config/data Rules Complied with**: PASS - optional non-secret bootstrap env setting, no secrets, no PII-heavy messages.
- **`.env.example` Updated for New Connections/Integrations**: PASS - add optional `ServiceDebugPanel__LoginPattern`.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE - schema changes are missing.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE - debug access pattern is a bootstrap diagnostic setting, not a business setting.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS is debug messages sanitized and does not replace Serilog.
- **Runtime service debug panel applied correctly**: PASS is a feature target mechanism, runtime-only, gated login pattern, live updates go through a separate SignalR debug hub.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

### Documentation of this feature

```text
specs/FB-038-service-debug-panel/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── checklists/
│   └── requirements.md
├── contracts/
│   └── runtime-debug-panel-contract.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/
├── Hubs/
├── Services/Diagnostics/
├── ViewComponents/
├── Views/Shared/
│   ├── _Footer.cshtml
│   └── Components/ServiceDebugPanel/Default.cshtml
├── Models/Diagnostics/
├── wwwroot/css/style.css
└── Program.cs

Portal.Tests/
└── Diagnostics/

Portal.UiTests/
└── FB-038-service-debug-panel.cs
```

**Decision on structure**: Reusable runtime service lives in `Services/Diagnostics`, view model in `Models/Diagnostics`, display via shared ViewComponent in footer. The database, `ApplicationDbContext` and the Database project do not change.

## Phase 0: Research

- Login pattern: use case-insensitive wildcard ZZXPH0Z, escaped regex internally, empty pattern disables access.
- Runtime storage: singleton bounded in-memory store keyed by normalized login/email; no DB/file/browser persistence.
- Live updates: separate `ServiceDebugHub` `/hubs/service-debug`, authenticated + same login-pattern gate, group per normalized login hash.
- UI: shared footer link + Bootstrap collapse; no new navigation entry, no modal, no page.
- Config: `ServiceDebugPanel__LoginPattern` optional non-secret bootstrap setting in Portal local/compose env examples.

## Phase 1: Design

**Data model**: runtime-only `ServiceDebugMessage` record with timestamp, severity, source, message, optional detail strings and request path; no EF model.

**Contracts**: [runtime-debug-panel-contract.md](./contracts/runtime-debug-panel-contract.md) defines access, sink/store, SignalR live topic, and footer component behavior.

**Quick start/checkout**: [quickstart.md](./quickstart.md) documents build/test commands, env example checks, UI readiness/compose flow, Playwright command and Database no-change check.

**Backlog closeout**: After implementation and passing checks update only `docs/Feature-Backlog.md` FB-038 checkbox from `[ ]` to `[x]` before final commit. If any blocker remains, leave `[ ]` and document blocker.

**Agent context**: update `AGENTS.md` between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` to reference this plan.

## Tracking complexity

No violation of the constitution. No further agreed complications are required.
