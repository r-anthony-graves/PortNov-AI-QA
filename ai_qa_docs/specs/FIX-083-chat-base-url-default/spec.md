# bugfix specification: FIX-083 Default chat link server from Server  ChatBaseUrl

**Feature Branch**: `FIX-083-chat-base-url-default`
**Created.**: 2026-07-25
**Status**: Draft
**Input description**: "In Portal Chat Templates -> Links link https://chatby.link is now hardcoded in the database." It is necessary to introduce newparameter in.env Server  ChatBaseUrl. It should be used as the default value for the default server in the list.Server while retaining the ability to have other servers that are specified in the database. An example is Default (https://chatby.link). Just like that.In the database you need to delete FK ChatLinks ChatLinkServers.

## Purpose and boundaries

- **Purpose of the user script**: The Portal owner sees and uses the default public chat URL from the runtime configuration, not from the hardcoded/default row in `ChatLinkServers`.
- **Outside the region**: management UI for `ChatLinkServers`, migration/backfill existing production data, deletion of the `ChatLinkServers` table, change of tariffs/custom link entitlement, new frontend pipeline.
- **User roles affected**: Authorized Portal user opening `Chat Templates -> Edit -> Links`; anonymous ChatWebApp client opening public link
- **BRD compliance**: `docs/Product.Name-BRD.md`, public chat links and customizable client entry URLs.
- **backlog correspondence**: associated with `ZFB-006: Chat link management and runtime flow `FB-007`; separate bugfix `FIX-083`.
- **Backlog closeout**: Not applicable.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md` item `FIX-083`, status open, source of report - owner request 2026-07-25.
- **Git workflow**: Dedicated branch `FIX-083-chat-base-url-default` is created prior to changing Bug Backlog/spec/tests/production- code; final commit is mandatory.
- **MVP/US market/out-of-scope check**: config-backed public chat base URL remains MVP infrastructure; no new distribution component.

## Current defect

- **Observable behavior**: Links tab receives default server only from `dbo.ChatLinkServers`; default display is `Product.Name (https://chatby.link)` or equivalent DB row, so changing public chat base URL requires DB data changes.
- **Expected behaviour**: `Server__ChatBaseUrl` defines the default server option as `Default (<normalized-url>)`; DB-backed non-default servers remain selectable.
- **Reproducibility**: always when opening `Chat Templates -> Edit -> Links` with current implementation.
- **Influence on the user/business**: deployment-specific public chat host is tied to database contents, increasing environment drift and making platform/test/prod configuration harder.
- **Probable area of failure**: `Portal/Services/ChatLinks/ChatLinkService.cs`, public URL builders/resolvers, ChatWebApp DB lookup, Database `ChatLinks.sql` FK.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-083-chat-base-url-default.cs`, filter `FullyQualifiedName~FIX_083_chat_base_url_default`; expected fail before production fix because dropdown does not render `Default (<Server__ChatBaseUrl>)`.

## UI, navigation and coordination

- **Pages affected**: `Chat Templates -> Edit -> Links`.
- **Shapes affected**: create chat link form, `Server` dropdown only.
- **Affected tables/lists**: existing chat link list public URL rendering.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: No; owner provided target label `Default (https://chatby.link)`.
- **Selected and agreed decision**: first dropdown option is config-backed `Default (<Server__ChatBaseUrl>)`; active non-default DB rows remain listed.
- **UILib reference examples**: existing Portal select/form style in `UILib/forms.html`; no new UI pattern.
- **Component style**: existing Razor partial `_LinksTab.cshtml`, Bootstrap select/form group and inline help preserved.
- **Portal UI Conventions**: tabs/confirmation/notifications unchanged.

## User scenarios and verification

### User History 1 - Config-backed default server (Priority: P1)

Authorized user opens Links tab and sees default chat server from runtime env, with additional DB servers still available.

**Why is this a priority?**: fixes the owner-reported hardcoded DB default and keeps the existing multi-server list extensible.

**Independent verification**: set `Server__ChatBaseUrl`, open Links tab, assert dropdown contains `Default (<value>)` and the seeded non-default DB server.

**Acceptance scenarios**:

1. **Dano.** `Server__ChatBaseUrl=https://chatby.link`, ** when** the user opens the Links tab, **then** dropdown `Server` contains `Default (https://chatby.link)`.
2. **Dano.** `ChatLinkServers` has an active non-default server, **When** Links tab builds options, **then** that DB server stays in dropdown.
3. **Dano.** The user creates a link on the default option, ** when** link is displayed/QR is generated/ChatWebApp resolves, **then** the configured default base URL is used.

### Border cases

- Missing/invalid `Server__ChatBaseUrl`: Portal should not create misleading config-backed default links; DB-backed server options may still be used.
- Existing links that reference an old DB default row should render/resolve through configured default URL when config exists.
- Non-default DB servers must keep their DB URLs and server-scoped identifier uniqueness.

## Requirements

### Functional requirements

- **FR-001**: Portal MUST read non-secret `Server__ChatBaseUrl` / `Server:ChatBaseUrl`.
- **FR-002**: Links tab MUST render config-backed default option text `Default (<normalized Server__ChatBaseUrl>)` when the value is valid.
- **FR-003**: Links tab MUST continue rendering active non-default `ChatLinkServers` rows from DB.
- **FR-004**: New default links MUST persist without requiring a matching `ChatLinkServers` row.
- **FR-005**: Public URL builders, QR code and public resolve/session/password lookup MUST use the effective default chat base URL for default links.
- **FR-006**: Database project MUST remove `FK_ChatLinks_ChatLinkServers` from `Database/dbo/Tables/ChatLinks.sql`.
- **FR-007**: `.env.example` files MUST document `Server__ChatBaseUrl` without secrets.

### Authorization and security

- **AUTH-001**: Existing owner-scoped Chat Template and Chat Link authorization remains unchanged.
- **AUTH-002**: Existing state-changing POST/anti-forgery behavior remains unchanged.
- **AUTH-003**: Logs must not include secrets; public base URL is non-secret but diagnostics should avoid full session tokens/passwords.

### Data and models

- **Substances**: `ChatLink`, `ChatLinkServer`.
- **Changes to ApplicationDbContext/EF Core models**: no persisted property changes; relationship may remain as optional navigation for existing DB-backed servers.
- **Source of business data**: custom/additional servers remain in MS SQL; default server base URL moves to runtime config.
- **Business settings/tariffs/limits**: not changed.
- **File configuration**: add non-secret `Server__ChatBaseUrl=<public-chat-base-url>` to Portal/ChatWebApp and compose env examples.

### Database and Database Project

- **Affected Database Project Objects**: `Database/dbo/Tables/ChatLinks.sql` removes `FK_ChatLinks_ChatLinkServers`; `ChatLinkServers` table remains for additional DB-backed servers.
- **SQL security bindings**: not applicable; no users/logins/server principals.
- **Expected schema diff**: drop foreign key `FK_ChatLinks_ChatLinkServers` only.
- **Transfer/backfill/cleanup of data**: no automatic data cleanup; existing DB default rows may remain but runtime treats configured default as source of truth.
- **Risks of deleting/changing existing data**: FK drop is metadata-only; link rows remain.
- **Remote target database for sync**: owner-controlled target, NEEDS DEPLOYMENT/SYNC outside local verification.
- **Checking plan after schema sync**: schema compare should show drop of `FK_ChatLinks_ChatLinkServers`; verify existing links still query and new default links create/resolve.

## Observations and errors

- **Logated events**: existing chat link create/resolve logs remain; missing selected server returns safe user error.
- **Runtime service debug panel**: Not used.
- **User errors**: invalid/missing configured default should produce safe operation failure instead of creating broken public URL.
- **Developer/operational errors**: backend tests cover config normalization, default option, public URL and lookup behavior.

## Criteria for success

- **SC-001**: Pre-fix UI diagnostic fails on missing `Default (<Server__ChatBaseUrl>)` option.
- **SC-002**: Post-fix UI diagnostic passes and shows both config-backed default and non-default DB server.
- **SC-003**: Backend regressions prove default links create/render/resolve without a matching `ChatLinkServers` row.
- **SC-004**: `Database/dbo/Tables/ChatLinks.sql` no longer contains `FK_ChatLinks_ChatLinkServers`.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore -v minimal`; DB project check via Visual Studio MSBuild with SSDT if available.
- **Backend checks**: `dotnet test Portal.Tests/Portal.Tests.csproj --filter "ChatLin" k|ChatSession"`.
- **UI checks**: `Portal.UiTests/FIX-083-chat-base-url-default.cs`, filter `FullyQualifiedName~FIX_083_chat_base_url_default`.
- **Pre-fix UI Verification for Bugfix**: run UI diagnostic before production code change; expected fail.
- **Post-fix UI Verification for Bugfix**: rerun same UI diagnostic after fix; expected pass.
- **Git branch/commit for bugfix**: final commit `fix(FIX-083): chat-base-url-default` on `FIX-083-chat-base-url-default`.
- **Launching UI tests**: standard `/Chats` readiness/compose flow; Portal and ChatWebApp runtime env must include `Server__ChatBaseUrl`.
- **Testing `.env.example`**: verify `Server__ChatBaseUrl` appears in app/compose examples and no secrets are added.
- **Database checks**: schema file check for removed FK; SSDT/MSBuild if available; schema compare/sync plan documented in quickstart.
- **Feature Backlog Closeout**: Not applicable.

## Assumptions

- `Server__ChatBaseUrl` is the public base URL for customer ChatWebApp links, distinct from existing Portal `Server__BaseUrl` used for calendar ICS links.
- Existing DB default rows can remain for compatibility but stop being the source of truth when config is valid.
- Additional DB-backed servers remain managed outside this fix.
