# Tasks: FIX-058 Template inline help items

**Input data**: `spec.md`, `plan.md`
**Preconditions**: dedicated branch `FIX-058-template-inline-help-items`

## Setup

- [x] T001 Create dedicated branch `FIX-058-template-inline-help-items`.
- [x] T002 Add `FIX-058` entry to `docs/Bug-Backlog.md`.
- [x] T003 Create bugfix spec/plan/quickstart/tasks files.

## Pre-Fix Evidence

- [x] T004 Add `Portal.UiTests/FIX-058-template-inline-help-items.cs` before production changes.
- [x] T005 Run pre-fix UI test with filter `FullyQualifiedName~FIX_058_template_inline_help_items`.
- [x] T006 Record pre-fix result in `quickstart.md`.

## Implementation

- [x] T007 Add inline help constants for priority keys in `Portal/Models/InlineHelp/InlineHelpModels.cs`.
- [x] T008 Add four priority seed rows to `Database/Scripts/SeedInlineHelpItems.sql`.
- [x] T009 Render `_InlineHelpButton` next to labels in `Portal/Views/Chats/_Editor.cshtml`.
- [x] T010 Add/update backend seed tests in `Portal.Tests/InlineHelp`.

## Verification

- [x] T011 Run `dotnet test Portal.Tests/Portal.Tests.csproj --filter "FB061|FIX058|InlineHelp"`.
- [x] T012 Run `dotnet build Portal/Portal.csproj --no-restore`.
- [x] T013 Run post-fix UI test with filter `FullyQualifiedName~FIX_058_template_inline_help_items`.
- [x] T014 Verify no direct Playwright launch outside `UiBrowserLauncher`.
- [x] T015 Verify no SQL security bindings, no `.env.example` change and no hardcoded help text in Razor/JS.
- [x] T016 Record post-fix results in `quickstart.md`.
- [x] T017 Close `FIX-058` in `docs/Bug-Backlog.md`.
- [x] T018 Stage only FIX-058 files and commit `fix(FIX-058): template-inline-help-items`.
