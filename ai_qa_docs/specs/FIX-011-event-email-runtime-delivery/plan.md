# Runtime email event notification delivery

** Branch**: `FIX-011-event-email-runtime-delivery` | **Date**: 2026-05-17 | ** Specification**: [spec.md](spec.md)
**Input data**: specification from `specs/FIX-011-event-email-runtime-delivery/spec.md`

## Summary

Confirmation code delivery already works from Portal, but runtime events created by ChatWebApp can be accepted bylocal/test delivery or skipped before Portal's configured provider path sees them. Correction: route `SessionStarted` and `ClientAttachmentUploaded`via existing Portal internal realtime notification handler into `IChatEventSource` and remove ChatWebApp-side directevent-email dispatch for these events.

## Technical context

**Language/version**: C# / .NET 8
**Basic dependencies**: ASP.NET Core MVC/Razor Pages, EF Core, Identity, Serilog, Playwright UI tests
**Warehouse**: MS SQL via EF Core; no schema changes required
**Testing**: xUnit `Portal.Tests`, Playwright `Portal.UiTests` via `UiBrowserLauncher`
**Target platform**: Portal + ChatWebApp ASP.NET Core apps
**Type of project**: ASP.NET Core modular monolith/shared services
**Productivity objectives**: best-effort event dispatch after accepted internal notification; no blocking UI changes
**Limitations**: Do not change Events UI, add secrets, or transfer provider settings to ChatWebApp
**Scale/volume**: small runtime handoff fix in realtime/event notification services + tests/docs

## Constitutional review

- **Architecture of MVC/Razor**: PASS - fix in service layer/internal endpoint flow.
- **BRD Product.Name counted**: PASS - runtime operational notifications.
- **Feature Backlog item selected**: PASS - `FB-012`.
- **Bug Backlog item selected for bugfix**: PASS - `docs/Bug-Backlog.md` item `FIX-011`, closed status after pre/post verification.
- **Spec/branch naming complies with FB/FIX rule n**: PASS - `FIX-011-event-email-runtime-delivery`.
- **Dedicated git branch created for bugfix**: PASS - current branch `FIX-011-event-email-runtime-delivery`.
- **Final commit for bugfix scheduled**: PASS - `fix(FIX-011): event-email-runtime-delivery`.
- **MVP/US market/out-of-scope checked**: PASS - blocker for paid event notifications.
- **UI/navigation agreed to plan**: PASS - UI doesn't change.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: PASS - no UI changes.
- **Portal UI Conventions Complied with**: NOT APPLICABLE - no visual changes.
- **UI tests for UI changes scheduled**: PASS - bugfix UI diagnostic in `Portal.UiTests/FIX-011-event-email-runtime-delivery.cs`.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS - diagnostic should fail before production fix because Portal realtime handler does not dispatch FB-012 attempts.
- **Post-fix UI regression scheduled for bugfix**: PASS - same diagnostic should pass.
- **Playwright browser-launch contract saved**: PASS - use `UiBrowserLauncher` for readiness/login trace.
- **No accidental complication/distributed components**: PASS - reuse existing internal notification and event source.
- **Security/config/data Rules Complied with**: PASS - no new secrets or PII logs.
- **`.env.example` Updated for New Connections/Integrations**: NOT APPLICABLE - no new variables.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE - no schema diff.
- **Business settings/tariffs are stored in the database**: PASS - existing capability/provider settings unchanged.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS - best-effort warning without PII.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

### Documentation of this feature

```text
specs/FIX-011-event-email-runtime-delivery/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md
```

### Source code from the repository root

```text
Portal/Services/ChatSessions/ChatSessionRealtimeEventService.cs
ChatWebApp/Services/ChatSessions/ChatSessionService.cs
Portal/Services/Attachments/ChatSessionAttachmentService.cs
Portal.Tests/ChatSessions/
Portal.UiTests/
docs/Bug-Backlog.md
```

**Decision on structure**: Portal receives internal realtime notifications and already owns SMTP-enabled event delivery; ChatWebApp remains event source but not direct email sender.

## Phase 0: Research

- Solution: use existing `IChatEventSource` inside `ChatSessionRealtimeEventService`.
- Solution: `SessionStarted` maps to `DispatchChatStartedAsync(sessionId)`.
- Solution: `ClientAttachmentUploaded` maps to `DispatchAttachmentUploadedAsync(attachmentId)` after existing attachment availability check.
- Solution: remove direct `IChatEventSource` dependency from ChatWebApp session start and shared attachment upload service to avoid LocalTest accepted duplicate attempts.

## Phase 1: Design

**Data model**: Existing event notification and chat session tables; no schema changes.

**Contracts**: Existing internal POST `internal/chat-session-events` remains unchanged; accepted events now also trigger best-effort event notification dispatch.

**Quick start / check**: pre-fix UI diagnostic, backend 'FB012|FIX011|FB026`, post-fix UI diagnostic, `dotnet build Portal/Portal.csproj`, no schema diff.

**Agent context**: `AGENTS.md` updated to `specs/FIX-011-event-email-runtime-delivery/plan.md`.

## Tracking complexity

No violations.
