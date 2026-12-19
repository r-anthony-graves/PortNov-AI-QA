# Feature specification: Support chat triage instructions

**Feature Branch**: `FIX-037-support-chat-triage-instructions`  
**Created.**: 2026-06-14  
**Status**: Draft  
**Input description**: Plan and make changes to Clauses 1 and 3: Improve prompt instructions and documents so that the support bot does not repeat general refinements and works for the small model mistral-small3.2:24b.

## Purpose and boundaries

- **Purpose of the user script**: Support bot must respond diagnostic-first when the user has already given a feature, symptom, and context, especially for attachment upload failures in public chat links.
- **Outside the region**: Do not change LiteLLM endpoint/model/API key/tools/vector store id, do not implement helpdesk ticket backend, do not add operator inbox, do not change ChatWebApp upload runtime behavior.
- **User roles affected**: Authorized Portal user who asks a question in support-chat widget.
- **BRD compliance**: `docs/Product.Name-BRD.md`, sections about web-first Portal UX, LiteLLM AI dependency, support/debuggability and safe handling.
- **backlog correspondence**: associated with `FB-045`, `FB-046` and `FB-009`.
- **Backlog closeout**: Not applicable.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md`, item `FIX-037`, owner transcript associated with ZZXPH2ZZ/ZZXPH3ZZ/ZZXPH4ZZ.
- **Git workflow**: Dedicated branch `FIX-037-support-chat-triage-instructions` is created prior to changing Bug Backlog/spec/tests/production- code; final commit is mandatory.
- **MVP/US market/out-of-scope check**: The fix improves MVP support bot without new platform components and without changing billing/runtime contracts.

## Current defect * (required for bugfix/FIX-XXX) *

- **Observable behavior**: Support bot asks the user to re-describe the problem after they have already reported “new chat link”, “someone sends attached document”, “PDF/PFD” and “I don’t have an error message”.
- **Expected behaviour**: Bot uses history as one case, gives probable causes and next steps, does not repeat questions already asked, and asks a maximum of one targeted follow-up.
- **Reproducibility**: Owner-provided support-chat transcript; exact wording LLM response depends on model/RAG state.
- **Influence on the user/business**: Support chat feels useless, increases frustration, and does not help diagnose real-world tariff/quota/attachment causes.
- **Probable area of failure**: `SupportChatPromptBuilder` too generic; KB attachment troubleshooting lacks small-model answer templates and reindex/smoke-test operational contract.
- **Pre-fix UI evidence**: nearest diagnostic through `Portal.UiTests/FIX-037-support-chat-triage-instructions.cs` verifies the multi-turn attachment context is sent in `HistoryJson`; generated-answer behavior is covered by backend prompt/KB regression.

## UI, navigation and coordination * (required for UI changes) *

- **Pages affected**: floating support-chat widget only as diagnostic path; no layout/copy change planned.
- **Shapes affected**: support-chat form transport only in UI diagnostic; no form behavior change.
- **Affected tables/lists**: Nope.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: Nope.
- **Selected and agreed decision**: prompt and KB/documentation fix; no visual UI change.
- **UILib reference examples**: Not applicable, visual UI does not change.
- **Component style**: The existing support-chat widget remains without visual/layout changes.
- **Portal UI Conventions**: Not applicable.

## User scripts and check *(required)*

### User history 1 - Diagnostic-first support answer (Priority: P1)

An authorized Portal user reports an issue with attachment upload from a public chat link. The Bot should be used already.Provided context and history, name likely causes and next steps, and only then ask at most one targetedquestion if required.

**Why is this a priority?**: This directly fixes the owner-reported annoying support flow.

**Independent verification**: backend prompt test asserts explicit small-model triage rules; support KB test asserts attachment upload answer template exists.

**Acceptance scenarios**:

1. **Dano.** The user said feature, symptom and context, ** when ** he adds "PFD, I don't have an error message",Support bot instructions require treating it as likely PDF and providing attachment triage instead of askingfor generic context again.
2. **Dano.** attachment upload is blocked from a public chat link, ** when RAG retrieves attachment troubleshooting,**Then** retrieved content includes plan/capability, `MonthlyMessages`, file size/type, session/link status and storage/runtime causes.

### User history 2 - RAG indexing discipline (Priority: P2)

Maintainer updates `support_kb` and needs a documented reindex/smoke-test contract so the support model actually sees new KB content in `pgvector-local`.

**Why is this a priority?**: file changes alone do not update the external vector store; without reindex, small models continue answering generically.

**Independent verification**: KB contract test asserts an English runbook references `support_kb`, `pgvector-local`, reindexing, smoke query for PDF attachment upload and the provided `scripts/ingest_md_pgvector.py` workflow.

**Acceptance scenarios**:

1. **Dano.** `support_kb` articles changed, ** when** maintainer prepares runtime deployment, **then** docs require running runningthe Markdown ingestion script and smoke-testing retrieval before relying on the new answers.

### Border cases

- User says `PFD`; bot should assume likely PDF and not restart the conversation.
- User has no exact error message; bot should continue with known likely causes and ask for the failed attachment item text or screenshot only as a targeted follow-up.
- RAG is unavailable; bot should still use prompt-level triage rules and say what is missing without inventing exact account state.

## Requirements * (required)*

### Functional requirements

- **FR-001: System prompt MUST instruct the model to treat support-chat history as a single active case.
- **FR-002**: System prompt MUST forbid repeating clarifications already answered in the current conversation.
- **FR-003: System prompt MUST require diagnostic-first answers when feature + symptom + context are already known.
- **FR-004: System prompt MUST limit clarification to at most one targeted follow-up after practical next steps.
- **FR-005**: Attachment-specific instructions MUST cover probable PDF typo, allowed PDF type, plan/capability, `MonthlyMessages`, size/type, session/link status and storage/runtime failure.
- **FR-006**: KB docs MUST include a small-model-friendly answer template for public chat link attachment upload failure.
- **FR-007**: KB docs MUST include a reindex/smoke-test contract for `support_kb` -> `pgvector-local` using the provided Markdown ingestion script.

### Authorization and security

- **AUTH-001**: No authorization behavior changes.
- **AUTH-002**: No new POST/state-changing actions.
- **AUTH-003**: No Identity API changes.

### Data and models

- **Substances**: Nope.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: Not applicable.
- **Business settings/tariffs/limits**: existing plan/quota/capability facts only; no data changes.
- **File configuration**: No new environment variables.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: No need.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: Not applicable.
- **Checking plan after schema sync**: Not applicable.

## Observations and errors

- **Logated events**: existing support-chat diagnostics remain unchanged.
- **Runtime service debug panel**: existing diagnostics remain; no new debug fields required.
- **User errors**: no UI copy changes.
- **Developer/operational errors**: KB runbook documents that changed `.md` files must be reindexed into `pgvector-local` and smoke-tested.

## Success criteria * (required)*

### Measurable results

- **SC-001**: Backend prompt regression confirms the prompt contains explicit triage/history/no-repeat rules for small models.
- **SC-002**: KB regression confirms attachment upload troubleshooting has a ready answer template and reindex/smoke-test contract.
- **SC-003**: Existing support-chat request shape tests continue to pass; no `current_page`/raw HTML regression.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore`.
- **Backend checks**: `dotnet test Portal.Tests/Portal.Tests.csproj --filter' FullyQualifiedName~SupportChat|FullyQualifiedName~FIX037"`.
- **UI checks**: `Portal.UiTests/FIX-037-support-chat-triage-instructions.cs` nearest diagnostic for multi-turn support-chat history transport.
- **Pre-fix UI Verification for Bugfix**: run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_037_support_chat_triage_instructions`; diagnostic may pass because transport/history is not the defect.
- **Post-fix UI Verification for Bugfix**: rerun the same diagnostic and record pass.
- **Git branch/commit for bugfix**: final commit on `FIX-037-support-chat-triage-instructions`, message `fix(FIX-037): support-chat-triage-instructions`.
- **Launching UI tests**: follow standard `/Chats` readiness and compose fallback.
- **Testing `.env.example`**: Not applicable.
- **Database checks**: Not applicable.
- **Feature Backlog Closeout**: Not applicable.

## Assumptions

- `mistral-small3.2:24b` benefits from explicit bullet-style instructions and answer templates over implicit support-agent behavior.
- Exact user account plan/quota state cannot be inferred by the bot unless the user provides it or a future tool exposes it.
- The provided ingestion script is an external operational tool; repo docs will reference env-var usage without committing real keys.
