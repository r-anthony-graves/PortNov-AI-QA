# FB-068 Pre-chat notice for ChatWebApp

** Branch**: `FB-068-pre-chat-notice` | **Date**: 2026-07-29 | ** Specification**: [spec.md](spec.md)
**Input data**: specification from `specs/FB-068-pre-chat-notice/spec.md`

## Summary

Add a separate centered pre-chat notice to the public ChatWebApp before the actual AI-assisted chat: End CustomerSees disclosure, chat title, links to Terms/Privacy and the `Enter Chat` button. The implementation remains within the current ChatWebAppRazor Pages flow: `preChatNotice` state is entered before transcript/composer, `Enter Chat` is fixed per public link + current ChatWebAppsession token/browser session via protected HttpOnly browser-session cookie and message/attachment/stream actions receive server-side gateDB-backed legal acceptance history.

## Technical context

**Language/version**: C# / .NET 8
**Basic dependencies**: ASP.NET Core Razor Pages, ASP.NET Core antiforgery/Data Protection, EF Core runtime data access, Serilog, existing ChatWebApp `IChatSessionTokenService`, `IChatSessionService`, `IChatLinkPasswordVerifier`, `ChatOrchestrationClient`, ZZXPH4Z, Playwright via ZZXPH5Z
**Warehouse**: MS SQL via EF Core for existing link/session/template chat data; new DB schema, EF entity or DatabaseProject object is not planned. Session-scoped pre-chat entry is stored in a protected browser-session cookie, not in MS SQL andNot like a legal/audit ledger.
**Testing**: `Portal.Tests` for gate/service/page-model branches; `Portal.UiTests` Playwright in separate `Portal.UiTests/FB-068-pre-chat-notice.cs`; app-only build via `dotnet build ChatWebApp/ChatWebApp.csproj --no-restore` and at config/legal touchpoint `dotnet build Portal/Portal.csproj --no-restore`
**Target platform**: ASP.NET Core web application: ChatWebApp Razor Pages plus existing Portal public legal pages
**Type of project**: ASP.NET Core MVC/Razor modular monolith with a separate `ChatWebApp` project in the same solution
**Productivity objectives**: first render notice does not perform additional DB queries beyond existing link/sessionresolution; `Enter Chat` does not start the AI stream and completes the transition in one POST/redirect; cookie payload bounded so as not toCreate a notable request-size overhead
**Limitations**: save ChatWebApp route `/{identifier}`, existing password gate, unavailable/blocked/completed states, `cbl_session` token contract,antiforgery pattern, existing transcript/composer JS, Portal legal pages `/Terms` and `/Privacy`, Database-project schema workflow withoutchange
**Scale/volume**: ChatWebApp page model/view/view model/CSS, small pre-chat gate service/options, env examples only if public Portal legal base URL is added, targeted backend/UI tests, feature docs

## Constitutional review

GATE: Passed before Phase 0 research and retested after Phase 1 design. *

- **Architecture of MVC/Razor**: PASS features remain inside ChatWebApp Razor Pages and existing Portal legal MVC pages; distributed components are not added.
- **BRD Product.Name counted**: PASS spec refers to `docs/Product.Name-BRD.md`: End Customer public chat flow, AI-assisted dialogue, business data collection, and privacy/compliance expectations for US MVP.
- **Feature Backlog item selected**: PASS - `docs/Feature-Backlog.md` contains open item `FB-068: Pre-chat notice for AI-assisted chat`.
- **Feature Backlog Closeout Planned**: PASS - After successful implementation and validation of exactly item `FB-068` will be upgraded from `[ ]` to `[x]` to final commit.
- **Bug Backlog item selected for bugfix**: NOT APPLICABLE is a backlog feature, not a bugfix.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - spec directory `specs/FB-068-pre-chat-notice`, branch `FB-068-pre-chat-notice`.
- **Dedicated git branch created for bugfix**: NOT APPLICABLE.
- **Final commit for bugfix scheduled**: NOT APPLICABLE.
- **MVP/US market/out-of-scope checked**: PASS is a US MVP disclosure before AI-assisted public chat and does not add HIPAA-covered workflow, regulated health intake, or BAA flow.
- **UI/navigation agreed to plan**: PASS - owner requested a separate centered screen before opening the chat; spec captures the absence of unresolved UI alternatives.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS - Public ChatWebApp uses the existing standalone ChatWebApp style; authenticated Portal shell/INSPINIA is not affected.
- **Portal UI Conventions Complied with**: NOT APPLICABLE - tabs, confirmation dialog and notifications are not used; public ChatWebApp does not use Portal `_Layout`.
- **UILib examples reviewed for UI/navigation**: PASS - spec captures the absence of direct UILib interstitial pattern and `UILib/buttons.html` verification; layout is taken from existing `ChatWebApp/Pages/Index.cshtml`.
- **UI tests for UI changes scheduled**: PASS - add `Portal.UiTests/FB-068-pre-chat-notice.cs`, readiness `GET http://localhost:64921/Chats`, ChatWebApp URL via `CHATWEBAPP_UI_BASE_URL`, compose fallback `docker compose -f Util/docker-compose.yml up --build -d`.
- **Pre-fix UI reproduction for bugfix executed/planned**: NOT APPLICABLE.
- **Post-fix UI regression scheduled for bugfix**: NOT APPLICABLE.
- **Playwright browser-launch contract saved**: PASS - feature-specific UI tests use `Portal.UiTests/UiBrowserLauncher.cs`, without direct `playwright.Chromium.LaunchAsync(...)`.
- **No accidental complication/distributed components**: PASS - no DB table, no new backend service, no queues, no external providers; only local ChatWebApp gate and existing Portal legal pages.
- **Security/config/data Rules Complied with**: PASS - state-changing `Enter Chat` uses POST+antiforgery, direct chat actions validate gate server-side, cookie is protected/HttpOnly/SameSite, logs exclude transcript/attachments/PII-heavy payloads.
- **`.env.example` Updated for New Connections/Integrations**: PASS - if implementation adds ChatWebApp legal base URL config, update `ChatWebApp/.env.example` and `Util/.env.chatwebapp.example` with non-secret `Server__BaseUrl=<portal-public-base-url>`; no secrets are introduced.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE - schema changes are not planned.
- **Database project does not include environment-specific SQL security bindings**: PASS - SQL users/logins/server principals/role memberships are not added.
- **SSDT/MSBuild check selected correctly**: NOT APPLICABLE - `Database.sqlproj` and full-solution DB validation are not required; app-only `dotnet build` is sufficient.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE - No new business-managed settings/tariffs/limits.
- **Schema sync with remote target database planned**: NOT APPLICABLE - schema sync is not required.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE - EF/Database models do not change.
- **Logging and error handling planned**: PASS - sanitized notice shown/entered/direct-action-blocked logs, safe user errors and no hidden transcript/AI side effects.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE - Extended debug panel is not used.
- **Tests/tests added or scheduled**: PASS - backend gate tests and Playwright UI coverage are planned in quickstart.
- **Documentation and specifications in Russian**: PASS - plan/research/data model/contracts/quickstart are conducted in Russian.

## Structure of the project

### Documentation of this feature

```text
specs/FB-068-pre-chat-notice/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── pre-chat-notice-contract.md
├── checklists/
│   └── requirements.md
└── tasks.md
```

### Source code from the repository root

```text
ChatWebApp/
├── Models/ChatPageViewModels.cs
├── Pages/Link.cshtml
├── Pages/Link.cshtml.cs
├── Services/ChatSessions/ChatSessionTokenService.cs
├── Services/PreChatNotice/...
├── wwwroot/css/chat.css
├── .env.example
└── Program.cs

Portal/
├── Controllers/LegalController.cs
├── Views/Legal/Terms.cshtml
└── Views/Legal/Privacy.cshtml

Portal.Tests/
└── ChatWebApp or ChatSessions gate tests as appropriate

Portal.UiTests/
└── FB-068-pre-chat-notice.cs
```

**Decision on structure**: pre-chat notice belongs to ChatWebApp public link entry flow, so rendering and gating live in `ChatWebApp/Pages/Link.cshtml(.cs)` and a small ChatWebApp service. Portal legal pages already exist and are linked as external/public targets; Portal authenticated UI and Database project are not touched except optional public base URL env example alignment.

## Phase 0: Research

- Pre-chat entry persistence without DB-backed legal history - resolved in [research.md](research.md).
- Placement in existing ChatWebApp state machine and password gate flow - resolved in [research.md](research.md).
- Server-side protection for direct message/attachment/stream actions - resolved in [research.md](research.md).
- Terms/Privacy URL resolution across separate ChatWebApp/Portal hosts - resolved in [research.md](research.md).
- Public notice UI style and UILib reference handling - resolved in [research.md](research.md).
- Database/schema impact - resolved in [research.md](research.md) and [data-model.md](data-model.md).
- Test strategy for ChatWebApp public link states - resolved in [quickstart.md](quickstart.md).

## Phase 1: Design

**Data model**: No persisted DB entity. Runtime model additions are `preChatNotice` ChatWebApp state, notice URLs/title fields on `ChatPageViewModel`, and a protected browser-session cookie marker keyed by public link + current ChatWebApp session token hash. Details are in [data-model.md](data-model.md).

**Contracts**: UI, Razor Page handler, existing POST/stream guard behavior, legal URL config and test selectors are documented in [contracts/pre-chat-notice-contract.md](contracts/pre-chat-notice-contract.md).

**Quick start/checkout**: implementation/build/test/UI validation flow is documented in [quickstart.md](quickstart.md). Minimum checks include `dotnet build ChatWebApp/ChatWebApp.csproj --no-restore`, relevant `Portal.Tests`, `Portal.UiTests` with standard readiness/compose flow, and no Database schema sync.

**Backlog closeout**: after implementation and successful checks, update exactly `FB-068` in `docs/Feature-Backlog.md` from `[ ]` to `[x]` before final commit. If any blocker remains, keep `[ ]` and record blocker in final report.

**Agent context**: `AGENTS.md` updated between `<!-- SPECKIT START -->` and `<!-- SPECKIT END -->` to point to `specs/FB-068-pre-chat-notice/plan.md`.

## Tracking complexity

| Violation | Why? | Why a simpler option was rejected |
|-----------|--------------|----------------------------------------|
| No. | Not applicable. | Not applicable. |
