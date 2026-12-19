# Tasks: Support chat triage instructions

**Input data**: `spec.md`, `plan.md`  
**Preconditions**: dedicated branch `FIX-037-support-chat-triage-instructions`

## Phase 1: Setup

- [X] T001 Read `/speckit.fix` skill and mandatory templates/backlogs.
- [X] T002 Create a dedicated branch `FIX-037-support-chat-triage-instructions`.
- [X] T003 Add `FIX-037` entry to `docs/Bug-Backlog.md`.
- [X] T004 Create `spec.md`, `plan.md`, `quickstart.md`, `tasks.md`.

## Phase 2: Pre-Fix Evidence

- [X] T005 Add backend regression tests for small-model prompt/KB contract to `Portal.Tests/SupportChat/FB046_SupportChatRagTests.cs`.
- [X] T006 Add the nearest UI diagnostic to `Portal.UiTests/FIX-037-support-chat-triage-instructions.cs`.
- [X] T007 Run pre-fix backend tests and fix expected fail in `quickstart.md`.
- [X] T008 Run or explicitly block pre-fix UI diagnostic and record the result in `quickstart.md`.

## Phase 3: Implementation

- [X] T009 Strengthen the `Portal/Services/SupportChat/SupportChatPromptBuilder.cs` diagnostic-first rules for a small model.
- [X] T010 `support_kb/06-attachments.md` public chat link upload failure runbook.
- [X] T011 Update `support_kb/15-common-troubleshooting.md` attachment blocked answer template.
- [X] T012 Add the English RAG indexing/ingestion runbook to `support_kb` and include it in `support_kb/index.md`.
- [X] T013 Update `support_kb/14-portal-support-chat.md` with model behavior and indexing notes.

## Phase 4: Verification

- [X] T014 Start post-fix backend support-chat tests.
- [X] T015 Start post-fix UI diagnostic or fix local environment blocker.
- [X] T016 Perform dry-run ingestion via provided `scripts/ingest_md_pgvector.py` or lock blocker.
- [X] T017 Run real ingestion for `support_kb` in `pgvector-local` if LiteLLM/pgvector endpoints and keys are reachable in this environment.
- [X] T018 Launch `dotnet build Portal/Portal.csproj --no-restore`.
- [X] T019 Check no-secret/no-PII tracked changes for prompt/KB docs.
- [X] T020 Update `quickstart.md` with actual results.
- [X] T021 Close `FIX-037` in `docs/Bug-Backlog.md` after successful checks or leave open with blocker.
- [X] T022 Stage only FIX-037 files and create final commit.
