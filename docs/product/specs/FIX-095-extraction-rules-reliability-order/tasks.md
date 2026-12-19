# FIX-095 Extraction rules reliability order

**Input data**: `specs/FIX-095-extraction-rules-reliability-order/spec.md`, `plan.md`  
**Preconditions**: dedicated branch `FIX-095-extraction-rules-reliability-order`

## Phase 1: Setup

- [x] T001 Read `/speckit.fix`, backlog/templates and assign `FIX-095`.
- [x] T002 Create a dedicated branch `FIX-095-extraction-rules-reliability-order` before changing the Bug Backlog/spec/tests/production- code.
- [x] T003 Add open Bug Backlog entry `FIX-095`.
- [x] T004 Create `spec.md`, `plan.md`, `quickstart.md`, `tasks.md`.
- [x] T005 Update `AGENTS.md` plan pointer to `specs/FIX-095-extraction-rules-reliability-order/plan.md`.

## Phase 2: Pre-fix Evidence

- [x] T006 Add `Portal.UiTests/FIX-095-extraction-rules-reliability-order.cs` through shared `UiBrowserLauncher`.
- [x] T007 Run pre-fix UI diagnostic filter `FullyQualifiedName~FIX_095_extraction_rules_reliability_order` and record result in `quickstart.md`.

## Phase 3: Prompt Ordering Fix

- [x] T008 Update `docs/sample_prompt.txt` to reliability/extraction prose ahead of machine-readable and structured JSON blocks.
- [x] T009 Add focused backend ordering test in `Portal.Tests/Chats/FIX095_ExtractionRulesOrderingTests.cs`.
- [x] T010 Do local UI DB cleanup for affected template text so post-fix UI diagnostic can pass.
- [x] T011 Run remote `test` DB cleanup for affected template text and snapshots.

## Phase 4: Verification

- [x] T012 Run focused backend ordering tests.
- [x] T013 Build `Portal/Portal.csproj` and `Portal.UiTests/Portal.UiTests.csproj`.
- [x] T014 Rerun post-fix UI diagnostic filter and record result.
- [x] T015 Verify local and remote DB have zero bad-order rows.
- [x] T016 Close Bug Backlog `FIX-095` after checks pass or document blocker.
- [ ] T017 Stage only FIX-095 files and commit `fix(FIX-095): order extraction reliability rules`.
