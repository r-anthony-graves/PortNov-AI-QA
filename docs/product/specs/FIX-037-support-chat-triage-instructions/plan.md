# Support Chat Triage Instructions

** Branch**: `FIX-037-support-chat-triage-instructions` | **Date**: 2026-06-14 | ** Specification**: [spec.md](spec.md)  
**Input data**: specification from `specs/FIX-037-support-chat-triage-instructions/spec.md`

## Summary

Strengthen support-chat system prompt and English KB articles so that a small model answers diagnostic-first by knownattachment upload failures, used history, did not repeat refinements, and let maintainers run ingestion scriptplus smoke test for `support_kb` in `pgvector-local`.

## Technical context

**Language/version**: C# / .NET 8  
**Basic dependencies**: ASP.NET Core MVC, xUnit/FluentAssertions, Playwright UI tests, LiteLLM-compatible support bot route  
**Warehouse**: no Database schema changes; external `pgvector-local` vector store remains outside repo  
**Testing**: `Portal.Tests` for prompt/KB contract, `Portal.UiTests` for nearest support-chat history diagnostic  
**Target platform**: ASP.NET Core Portal support-chat widget  
**Type of project**: ASP.NET Core MVC modular monolith  
**Productivity objectives**: no runtime perf change  
**Limitations**: preserve model/endpoint/tools/vector store request shape; no direct browser-to-LiteLLM call; no raw page HTML or secrets in prompt/debug output  
**Scale/volume**: prompt text, support KB docs, focused tests, no UI redesign

## Constitutional review

- **Architecture of MVC/Razor**: PASS - no MVC route/layout changes.
- **BRD Product.Name counted**: PASS - support/RAG troubleshooting for MVP Portal.
- **Feature Backlog item selected**: PASS - linked `FB-045`, `FB-046`, `FB-009`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE.
- **Bug Backlog item selected for bugfix**: PASS - `FIX-037` in `docs/Bug-Backlog.md`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `FIX-037-support-chat-triage-instructions`.
- **Dedicated git branch created for bugfix**: PASS - current branch `FIX-037-support-chat-triage-instructions`.
- **Final commit for bugfix scheduled**: PASS - `fix(FIX-037): support-chat-triage-instructions`.
- **MVP/US market/out-of-scope checked**: PASS - no new product surface.
- **UI/navigation agreed to plan**: NOT APPLICABLE - no visual UI change.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: NOT APPLICABLE.
- **Portal UI Conventions Complied with**: NOT APPLICABLE.
- **UILib examples reviewed for UI/navigation**: NOT APPLICABLE.
- **UI tests for UI changes scheduled**: PASS - nearest diagnostic only because visual UI is unchanged.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS - `Portal.UiTests/FIX-037-support-chat-triage-instructions.cs`.
- **Post-fix UI regression scheduled for bugfix**: PASS - same test after fix.
- **Playwright browser-launch contract saved**: PASS - uses `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS - no secrets/config changes.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE.
- **Business settings/tariffs are stored in the database**: PASS - no changes, docs reference existing DB-backed plan/quota truth.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS - no logging changes; existing diagnostics preserved.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE - no new debug output.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS - Spec Kit docs in Russian; KB support docs in English per user request.

## Structure of the project

### Documentation of this feature

```text
specs/FIX-037-support-chat-triage-instructions/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/Services/SupportChat/SupportChatPromptBuilder.cs
Portal.Tests/SupportChat/FB046_SupportChatRagTests.cs
Portal.UiTests/FIX-037-support-chat-triage-instructions.cs
support_kb/
```

**Decision on structure**: keep behavior rules in the existing prompt builder; put factual/runbook material in `support_kb` so RAG retrieval can support the prompt; guard with tests.

## Phase 0: Research

- Root cause: existing prompt is too short and generic for small models; it does not encode case memory, no-repeat clarification policy, diagnostic-first answer order or attachment-specific triage.
- KB gap: attachment article lists facts but does not provide a ready answer template for public chat link upload failures.
- RAG ops gap: repo has no local ingestion script, but owner supplied `scripts/ingest_md_pgvector.py`; docs should require that script or equivalent environment-owned ingestion workflow.

## Phase 1: Design

**Data model**: no data model changes.

**Contracts**:
- Prompt contract: small-model-friendly rules, explicit "if X then Y" attachment triage.
- KB contract: English runbook with answer template and `support_kb` -> `pgvector-local` ingestion smoke test.
- UI diagnostic contract: browser still sends multi-turn attachment context in `HistoryJson`.

**Quick start/checkout**:
- Pre-fix backend fail: prompt/KB contract tests fail before prompt/KB changes.
- Pre-fix UI diagnostic: run `FIX_037_support_chat_triage_instructions` if Portal test environment is available.
- Post-fix: backend prompt/KB tests pass, UI diagnostic passes, build passes.

**Backlog closeout**: bug backlog entry closes only after tests/build and final commit.
