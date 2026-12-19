# FIX-032 Support bot API key override

**Input data**: `specs/FIX-032-support-bot-api-key/spec.md`, `plan.md`
**Preconditions**: dedicated branch `FIX-032-support-bot-api-key`

**Tests**: deterministic backend resolver test plus nearest `/Chats` UI diagnostic trace.

## Phase 1: Setup

- [X] T001 Register `FIX-032` in `docs/Bug-Backlog.md`
- [X] T002 Create `specs/FIX-032-support-bot-api-key/spec.md`, `plan.md`, `tasks.md`, `quickstart.md`
- [X] T003 Update `.specify/feature.json` and `AGENTS.md` for current fix context

## Phase 2: Pre-Fix Evidence

- [X] T004 Add failing backend resolver test for `Bot__ApiKey` precedence in `Portal.Tests/Configuration/LiteLlmConfigurationTests.cs`
- [X] T005 Add nearest UI diagnostic trace in `Portal.UiTests/FIX-032-support-bot-api-key.cs`
- [X] T006 Run pre-fix backend test and record expected failure in quickstart
- [X] T007 Run pre-fix nearest UI diagnostic and record result in quickstart

## Phase 3: Implementation

- [X] T008 Add `Bot__ApiKey`/`Bot:ApiKey` secret constants in `Portal/Configuration/SecretConfiguration.cs`
- [X] T009 Update `Portal/Services/SupportChat/BotOptionsResolver.cs` to prefer `Bot__ApiKey` and fall back to `LiteLlm__ApiKey`
- [X] T010 Document `Bot__ApiKey=<support-bot-api-key>` in `Portal/.env.example` and `Util/.env.portal.example`
- [X] T011 Set ignored local runtime env files with `Bot__ApiKey` without changing existing `LiteLlm__ApiKey`

## Phase 4: Verification

- [X] T012 Run post-fix backend filter `FullyQualifiedName~LiteLlmConfigurationTests`
- [X] T013 Run post-fix nearest UI filter `FullyQualifiedName~FIX_032_support_bot_api_key`
- [X] T014 Run `dotnet build Portal/Portal.csproj --no-restore`
- [X] T015 Verify tracked files contain no real `sk-` secrets for `Bot__ApiKey`
- [X] T016 Check UI test uses `UiBrowserLauncher` and no direct `playwright.Chromium.LaunchAsync(...)`
- [X] T017 Record verification results and schema/config notes in quickstart

## Phase 5: Closeout

- [X] T018 Update Bug Backlog `FIX-032` to `[x]` after verification
- [X] T019 Stage only FIX-032 tracked files and commit on `FIX-032-support-bot-api-key`
