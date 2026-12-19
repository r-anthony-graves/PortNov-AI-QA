# FIX-044 runtime model name settings

**Input data**: Design documents from `/specs/FIX-044-runtime-model-name-settings/`
**Preconditions**: plan.md, spec.md

## Phase 1: Setup

- [x] T001 Check the entry in `docs/Bug-Backlog.md` for `FIX-044`.
- [x] T002 Check that the current branch is `FIX-044-runtime-model-name-settings`.
- [x] T003 Prepare `spec.md`, `plan.md`, `quickstart.md` and `tasks.md`.

## Phase 2: Pre-Fix Evidence

- [x] T004 Add the UI diagnostic trace to `Portal.UiTests/FIX-044-runtime-model-name-settings.cs`.
- [x] T005 Run pre-fix UI diagnostic and record the result in `quickstart.md`.
- [x] T006 Add backend regression, which before production-fix shows mismatch `settings.Model` vs `llama3`.
- [x] T007 Run pre-fix backend regression and record expected fail in `quickstart.md`.

## Phase 3: Implementation

- [x] T008 Update `Portal/Services/ChatAi/ChatOrchestrationService.cs` so that the AI run model name is taken from `ILiteLlmProviderSettingsResolver`.
- [x] T009 Make sure that the `LiteLlmStreamRequest.Model` is updated to the resolved model.
- [x] T010 Save the fallback `llama3` if the resolver is missing or the model is empty.

## Phase 4: Verification

- [x] T011 Run `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FIX044"|ChatOrchestrationStreaming"`.
- [x] T012 Start post-fix UI diagnostic `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_044_runtime_model_name_settings`.
- [x] T013 Launch `dotnet build Portal/Portal.csproj --no-restore`.
- [x] T014 Check no changes to `Database/` and new env/secrets.
- [x] T015 Update `quickstart.md` with actual results.
- [x] T016 Close `docs/Bug-Backlog.md` item `FIX-044` after successful inspections.
- [x] T017 Stage only FIX-044 files and create final commit `fix(FIX-044): runtime model name settings`.
