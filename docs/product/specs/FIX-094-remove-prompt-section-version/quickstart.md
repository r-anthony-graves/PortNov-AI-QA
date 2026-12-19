# Quickstart: FIX-094 Remove prompt section version

## Pre-fix UI Diagnostic

- **Date**: 2026-08-14
- **Readiness**: `GET http://localhost:64921/Chats` returned unavailable, then `docker compose -f Util/docker-compose.yml up --build -d` completed and `/Chats` returned `200`.
- **Sandbox attempt**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_094_remove_prompt_section_version --logger "trx;LogFileName=FIX-094-prefix.trx"` failed before execution because sandbox could not read `%APPDATA%\NuGet\NuGet.Config`.
- **Command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_094_remove_prompt_section_version --logger "trx;LogFileName=FIX-094-prefix.trx"` with escalation.
- **Result**: failed as pre-fix evidence. `SystemPromptTemplates` still surfaced `prompt_section_version` in the General - Contact request template body.
- **Artifact**: `Portal.UiTests/TestResults/FIX-094-prefix.trx`

## Post-fix UI Diagnostic

- **Date**: 2026-08-14
- **Readiness**: compose was rebuilt after production changes with `docker compose -f Util/docker-compose.yml up --build -d`; `/Chats` returned `200`.
- **Command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_094_remove_prompt_section_version --logger "trx;LogFileName=FIX-094-postfix.trx"` with escalation.
- **Result**: passed `1/1`.
- **Artifact**: `Portal.UiTests/TestResults/FIX-094-postfix.trx`

## Backend And Build Checks

- **Focused backend tests**: `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FullyQualifiedName~FIX046|FullyQualifiedName~FIX047|FullyQualifiedName~FIX045|FullyQualifiedName~FIX076|FullyQualifiedName~FB053" --logger "trx;LogFileName=FIX-094-backend.trx"` passed `48/48`; artifact `Portal.Tests/TestResults/FIX-094-backend.trx`.
- **Builds**:
  - `dotnet build Portal/Portal.csproj --no-restore -v minimal` passed with `0 warnings/0 errors`.
  - `dotnet build Portal.UiTests/Portal.UiTests.csproj --no-restore -v minimal` passed with `0 warnings/0 errors`.
- **No-schema check**: no Database project changes planned.
- **Reference scan**: `rg -n "prompt_section_version|PromptSectionVersion|fb053-runtime-v1|legacy-fallback" Portal/Services Portal.Tests docs Database specs -S` shows no runtime/parser/test/default prompt references; remaining occurrences are FIX-094 evidence/spec text.

## Branch And Commit

- **Branch**: `FIX-094-remove-prompt-section-version`
- **Expected commit**: `fix(FIX-094): remove prompt section version`
- **Commit**: recorded in final report because amending a commit to include its own hash changes that hash.
