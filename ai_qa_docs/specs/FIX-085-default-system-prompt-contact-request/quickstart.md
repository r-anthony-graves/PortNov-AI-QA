# Quickstart: FIX-085 Default System Prompt from Contact request

## Pre-Fix UI Trace

- **Status**: expected fail captured on 2026-07-26.
- **Command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --output TestResults/FIX-085-prefix/out --results-directory TestResults/FIX-085-prefix --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_085_default_system_prompt_contact_request --logger "trx;LogFileName=FIX-085-prefix.trx"`.
- **Result**: failed 1/1 with product diagnostics: `/Chats/Create` still showed the previous hardcoded default beginning with `### Dialog instructions ###` instead of `General - Contact request`.
- **Artifact**: `TestResults/FIX-085-prefix/FIX-085-prefix.trx`.
- **Note**: final pre-fix UI run was executed outside the filesystem sandbox because Playwright needs Windows browser/profile/temp path access.

## Post-Fix UI Trace

- **Status**: passed on 2026-07-26.
- **Command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --no-restore --output TestResults/FIX-085-postfix/out --results-directory TestResults/FIX-085-postfix --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_085_default_system_prompt_contact_request --logger "trx;LogFileName=FIX-085-postfix.trx"`.
- **Result**: passed 1/1 after the create page default matched `General - Contact request`.
- **Artifact**: `TestResults/FIX-085-postfix/FIX-085-postfix.trx`.

## Backend And Build

- **Focused backend tests**: passed 2/2 on 2026-07-26.
- **Backend command**: `dotnet test Portal.Tests/Portal.Tests.csproj --no-restore --output TestResults/FIX-085-backend/out --results-directory TestResults/FIX-085-backend --filter FullyQualifiedName~ChatTemplateDefaultsTests --logger "trx;LogFileName=FIX-085-backend.trx"`.
- **Backend artifact**: `TestResults/FIX-085-backend/FIX-085-backend.trx`.
- **Portal build**: passed 0 warnings/0 errors on 2026-07-26.
- **Build command**: `dotnet build Portal/Portal.csproj --no-restore --output TestResults/FIX-085-build/out`.
- **Browser launch contract**: `rg -n "Chromium\.LaunchAsync|UiBrowserLauncher|Playwright\.CreateAsync" Portal.UiTests/FIX-085-default-system-prompt-contact-request.cs` shows `Playwright.CreateAsync` plus `UiBrowserLauncher.LaunchAsync`; no direct `Chromium.LaunchAsync`.
- **No schema/env changes**: `git status --short --branch` showed only `AGENTS.md`, `docs/Bug-Backlog.md`, `Portal/Services/Chats/ChatTemplateDefaults.cs`, `Portal.Tests/Chats/ChatTemplateDefaultsTests.cs`, `Portal.UiTests/FIX-085-default-system-prompt-contact-request.cs` and `specs/FIX-085-default-system-prompt-contact-request/`.
- **Whitespace**: `git diff --check` passed with existing LF-to-CRLF git warnings only.
- **Compose refresh**: `docker compose -f Util/docker-compose.yml up --build -d` completed; `/Chats` returned HTTP 200 before post-fix UI trace.

## Closeout

- **Branch**: `FIX-085-default-system-prompt-contact-request`.
- **Expected commit**: `fix(FIX-085): default system prompt contact request`.
- **Commit**: final branch commit `fix(FIX-085): default system prompt contact request`.
