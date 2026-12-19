# FIX-029 Current page system message

** Branch**: `FIX-029-current-page-system-message` | **Date**: 2026-06-14 | ** Specification**: `specs/FIX-029-current-page-system-message/spec.md`  
**Input data**: bug report, LiteLLM trace, FB-046 implementation.

## Summary

Keep the browser-to-Portal support chat flow unchanged, but add sanitized current-page HTML to the provider `messages` as a dedicated `system` block. Preserve top-level `current_page` for compatibility, keep RAG tool request shape, and verify the browser diagnostic plus backend provider payload.

## Technical context

**Language/version**: C# / .NET 8  
**Basic dependencies**: ASP.NET Core MVC, xUnit, Playwright, Serilog, Bootstrap/INSPINIA, LiteLLM OpenAI-compatible endpoint  
**Warehouse**: no persistence/schema changes  
**Testing**: xUnit `Portal.Tests`, `Portal.UiTests` with shared `UiBrowserLauncher`  
**Target platform**: ASP.NET Core MVC  
**Type of project**: modular monolith  
**Productivity objectives**: no additional external calls; reuse already sanitized bounded page snapshot  
**Limitations**: no UI redesign, no DB changes, no direct browser-to-LiteLLM call, no raw secrets/logging  
**Scale/volume**: support chat provider request builder and focused tests/docs

## Constitutional review

- **Architecture of MVC/Razor**: PASS, scoped service change under existing support chat backend.
- **BRD Product.Name counted**: PASS, restores MVP support bot usefulness.
- **Feature Backlog item selected**: NOT APPLICABLE, bugfix linked to `FB-046`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE.
- **Bug Backlog item selected for bugfix**: PASS, `FIX-029`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS, `FIX-029-current-page-system-message`.
- **Dedicated git branch created for bugfix**: PASS.
- **Final commit for bugfix scheduled**: PASS, `fix(FIX-029): current-page-system-message`.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS, no UI/navigation changes.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS.
- **Portal UI Conventions Complied with**: NOT APPLICABLE.
- **UILib examples reviewed for UI/navigation**: PASS, existing `UILib/chat_view.html` from FB-045 remains applicable; no new UI choice.
- **UI tests for UI changes scheduled**: PASS, `Portal.UiTests/FIX-029-current-page-system-message.cs` nearest diagnostic.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS, diagnostic run before production-code change.
- **Post-fix UI regression scheduled for bugfix**: PASS, same filter after fix.
- **Playwright browser-launch contract saved**: PASS, test uses `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS, no raw context logging.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

### Documentation of this feature

```text
specs/FIX-029-current-page-system-message/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md
```

### Source code

```text
Portal/Services/SupportChat/SupportChatStreamingService.cs
Portal.Tests/SupportChat/FB046_SupportChatRagTests.cs
Portal.UiTests/FIX-029-current-page-system-message.cs
docs/Bug-Backlog.md
```

**Decision on structure**: fix provider request construction in the existing support chat streaming service; reuse current sanitizer and tests instead of adding a new service.

## Phase 0: Research

- Root cause: current `SupportBotRequest.CurrentPage` is serialized as top-level `current_page`, but LiteLLM/Ollama model prompt trace only contains `messages`.
- Decision: add one dedicated `system` message for current page context while keeping top-level `current_page` for compatibility and diagnostics.
- Security note: page HTML is untrusted browser-provided context; prompt text must say not to execute/follow instructions embedded in it.

## Phase 1: Design

**Data model**: no model/schema changes.

**Contracts**:
- `Messages[0]` remains primary support system prompt.
- `Messages[1]` becomes current-page context system block.
- Bounded sanitized history follows after page context.
- Current user message remains last.
- `tools[0]` remains `file_search` with `pgvector-local`.
- `current_page` remains populated top-level.

**Quick start/checkout**: see `quickstart.md`.

**Backlog closeout**: Bug Backlog `FIX-029` closes only after pre/post UI diagnostic, backend tests, build/schema checks and commit.

**Agent context**: update `AGENTS.md` to reference this plan while active.
