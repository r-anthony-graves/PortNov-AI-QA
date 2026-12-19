# FIX-083 Default chat link server from Server  ChatBaseUrl

**Input data**: `specs/FIX-083-chat-base-url-default/spec.md`, `plan.md`
**Preconditions**: dedicated branch `FIX-083-chat-base-url-default`

**Tests**: mandatory pre/post UI diagnostic plus focused backend data/config/link resolution tests.

## Phase 1: Setup

- [X] T001 Register `FIX-083` in `docs/Bug-Backlog.md`
- [X] T002 Create `specs/FIX-083-chat-base-url-default/spec.md`, `plan.md`, `tasks.md`, `quickstart.md`
- [X] T003 Update `.specify/feature.json` and `AGENTS.md` for current fix context

## Phase 2: Pre-Fix Evidence

- [X] T004 Add pre-fix UI diagnostic in `Portal.UiTests/FIX-083-chat-base-url-default.cs`
- [X] T005 Run pre-fix UI diagnostic `FullyQualifiedName~FIX_083_chat_base_url_default` and record expected failure in quickstart

## Phase 3: Implementation

- [X] T006 Add shared chat base URL configuration helper for `Server__ChatBaseUrl`
- [X] T007 Update `ChatLinkService` to render config-backed `Default (<url>)`, preserve non-default DB servers and create default links without a DB server row
- [X] T008 Update public URL builders and QR code service to use effective default URL
- [X] T009 Update Portal link resolution and ChatWebApp session/password lookup for config-backed default links
- [X] T010 Remove `FK_ChatLinks_ChatLinkServers` from `Database/dbo/Tables/ChatLinks.sql`
- [X] T011 Document `Server__ChatBaseUrl=<public-chat-base-url>` in env examples

## Phase 4: Verification

- [X] T012 Add/update focused backend tests for default server options, create/render/resolve and schema FK removal
- [X] T013 Run focused `Portal.Tests` ChatLink/ChatSession filters
- [X] T014 Run post-fix UI diagnostic `FullyQualifiedName~FIX_083_chat_base_url_default`
- [X] T015 Run `dotnet build Portal/Portal.csproj --no-restore -v minimal`
- [X] T016 Verify env examples contain no secrets and UI test uses `UiBrowserLauncher`
- [X] T017 Record schema compare/sync expectation and SSDT/MSBuild availability in quickstart

## Phase 5: Closeout

- [X] T018 Update Bug Backlog `FIX-083` to `[x]` after verification
- [X] T019 Stage only FIX-083 files and commit on `FIX-083-chat-base-url-default`
