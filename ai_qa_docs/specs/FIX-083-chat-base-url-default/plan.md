# FIX-083 Default chat link server from Server  ChatBaseUrl

** Branch**: `FIX-083-chat-base-url-default` | **Date**: 2026-07-25 | ** Specification**: `specs/FIX-083-chat-base-url-default/spec.md`
**Input data**: owner request to move default chat public base URL from DB hardcode to `.env` setting `Server__ChatBaseUrl`.

## Summary

Introduce a config-backed default chat link server option (`Default (<Server__ChatBaseUrl>)`) while preserving active non-default `ChatLinkServers` rows. New default links use a synthetic default server id and public URL/resolve/session/QR paths resolve the effective default base URL from configuration. Database project drops `FK_ChatLinks_ChatLinkServers`.

## Technical context

**Language/version**: C# / .NET 8
**Basic dependencies**: ASP.NET Core MVC/Razor, EF Core, IConfiguration, DotNetEnv, xUnit/FluentAssertions, Playwright
**Warehouse**: MS SQL for additional `ChatLinkServers` and `ChatLinks`; default chat base URL from environment config
**Testing**: focused `Portal.Tests` ChatLinks/ChatSessions plus `Portal.UiTests/FIX-083-chat-base-url-default.cs`
**Target platform**: ASP.NET Core MVC Portal plus ChatWebApp runtime
**Type of project**: modular monolith with shared `Portal` data model referenced by ChatWebApp
**Productivity objectives**: no extra hot-path work beyond simple config resolution and existing indexed link lookup
**Limitations**: no EF migrations, Database project remains source of truth for schema, no new UI framework/pipeline, no secrets in env examples
**Scale/volume**: ChatLinks service/options, public resolution, ChatWebApp session/password lookup, QR URL builder, env examples, schema FK removal, tests/spec docs

## Constitutional review

- **Architecture of MVC/Razor**: PASS, existing Links tab and services are extended.
- **BRD Product.Name counted**: PASS, public chat links remain configurable per environment.
- **Feature Backlog item selected**: NOT APPLICABLE, bugfix linked to `FB-006`/`FB-007`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE.
- **Bug Backlog item selected for bugfix**: PASS, `docs/Bug-Backlog.md` item `FIX-083`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS, `FIX-083-chat-base-url-default`.
- **Dedicated git branch created for bugfix**: PASS, current branch is `FIX-083-chat-base-url-default`.
- **Final commit for bugfix scheduled**: PASS, `fix(FIX-083): chat-base-url-default`.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS, owner provided target dropdown label.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS, existing select markup.
- **Portal UI Conventions Complied with**: PASS, no tab/confirmation/notification contract change.
- **UILib examples reviewed for UI/navigation**: PASS, existing form/select pattern; no new visual component.
- **UI tests for UI changes scheduled**: PASS, `Portal.UiTests/FIX-083-chat-base-url-default.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS, expected dropdown diagnostic fail.
- **Post-fix UI regression scheduled for bugfix**: PASS, same UI test.
- **Playwright browser-launch contract saved**: PASS, test uses `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS, public non-secret URL only.
- **`.env.example` Updated for New Connections/Integrations**: PASS, `Server__ChatBaseUrl` planned.
- **Database Project: Source of Truth for Schema**: PASS, FK removed in `Database/dbo/Tables/ChatLinks.sql`.
- **Database project does not include environment-specific SQL security bindings**: PASS.
- **SSDT/MSBuild check selected correctly**: PASS, DB/full solution check uses Visual Studio MSBuild with SSDT if available; `dotnet build Portal.sln` not used as DB validation.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE; this is runtime environment URL, while additional servers remain DB-backed.
- **Schema sync with remote target database planned**: PASS, expected drop FK diff documented.
- **EF Core Models and Database Project aligned**: PASS, no persisted column changes.
- **Logging and error handling planned**: PASS.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

```text
specs/FIX-083-chat-base-url-default/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md
```

```text
Portal/Services/ChatLinks/
ChatWebApp/Pages/Link.cshtml.cs
ChatWebApp/Services/ChatSessions/
Database/dbo/Tables/ChatLinks.sql
Portal.Tests/ChatLinks/
Portal.Tests/ChatSessions/
Portal.UiTests/FIX-083-chat-base-url-default.cs
Portal/.env.example
ChatWebApp/.env.example
Util/.env.portal.example
Util/.env.chatwebapp.example
```

**Decision on structure**: keep additional servers in `ChatLinkServers`; introduce shared helper for configured default base URL and effective default server id behavior.

## Phase 0: Research

- Existing `ChatLinkService.GetServerOptionsAsync` reads only active DB servers.
- Existing public URL builders use `link.ChatLinkServer?.BaseUrl`.
- Existing Portal API/ChatWebApp lookup resolves only through `ChatLinkServer.BaseUrlNormalized`.
- Decision: config-backed default uses synthetic id `0`; old DB default rows are treated as effective default when config is valid for compatibility.

## Phase 1: Design

**Data model**: no new persisted columns; `ChatLinkServerId = 0` identifies config-backed default links after `FK_ChatLinks_ChatLinkServers` removal.

**Contracts**:
- `Server__ChatBaseUrl` / `Server:ChatBaseUrl` is non-secret public ChatWebApp base URL.
- Dropdown default label: `Default (<normalized-url>)`.
- Active non-default DB servers remain listed as `<DisplayName> (<BaseUrl>)`.
- Public resolve/session/password lookup matches configured default requests to links with `ChatLinkServerId = 0` and legacy active DB default links.

**Quick start/checkout**: see `quickstart.md`.

**Backlog closeout**: Bug Backlog `FIX-083` closes only after pre/post UI trace, backend tests, env checks, schema/build checks and commit.

**Agent context**: update `AGENTS.md` to reference this plan while active.
