# Tasks: FIX-094 Remove prompt section version

**Input data**: `specs/FIX-094-remove-prompt-section-version/spec.md`, `plan.md`  
**Preconditions**: dedicated branch `FIX-094-remove-prompt-section-version`

## Phase 1: Setup

- [x] T001 Read `/speckit.fix`, backlog/templates and assign `FIX-094`.
- [x] T002 Create a dedicated branch `FIX-094-remove-prompt-section-version` before changing the Bug Backlog/spec/tests/production- code.
- [x] T003 Add open Bug Backlog entry `FIX-094`.
- [x] T004 Create `spec.md`, `plan.md`, `quickstart.md`, `tasks.md`.
- [x] T005 Update `AGENTS.md` plan pointer to `specs/FIX-094-remove-prompt-section-version/plan.md`.

## Phase 2: Pre-fix Evidence

- [x] T006 Add `Portal.UiTests/FIX-094-remove-prompt-section-version.cs` through shared `UiBrowserLauncher` as the nearest UI diagnostic trace.
- [x] T007 Run pre-fix UI diagnostic filter `FullyQualifiedName~FIX_094_remove_prompt_section_version` and record result in `quickstart.md`.

## Phase 3: Runtime Contract Fix

- [x] T008 Delete `PromptSectionVersion`, `legacy-fallback` and `prompt_section_version` parsing from `Portal/Services/ChatAi/ChatRuntimePromptDeclarationParser.cs`.
- [x] T009 Delete version marker from runtime `prompt_declarations` in `Portal/Services/ChatAi/ChatRuntimePromptContractBuilder.cs`.
- [x] T010 Update `Portal.Tests/ChatAi/*` prompts/assertions to remove `prompt_section_version` while maintaining supported declaration assertions.
- [x] T011 Update `docs/Chat-Runtime-Prompt-Contract.md`, `docs/sample_prompt.txt` and historical FB-053 data-model note so docs no longer describe versioned prompt sections.

## Phase 4: Verification

- [x] T012 Run focused backend tests for parser/runtime contract.
- [x] T013 Build `Portal/Portal.csproj` and `Portal.UiTests/Portal.UiTests.csproj`.
- [x] T014 Rerun post-fix UI diagnostic filter and record result.
- [x] T015 Run no-schema/no-secret/reference scan for `prompt_section_version|PromptSectionVersion|fb053-runtime-v1|legacy-fallback`.
- [x] T016 Close Bug Backlog `FIX-094` only after checks pass or document blocker.
- [x] T017 Stage only FIX-094 files and commit `fix(FIX-094): remove prompt section version`.
