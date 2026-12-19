# Implementation Plan: FIX-057 User Templates table

**Branch**: `FIX-057-user-template-table` | **Date**: 2026-07-06 | **Spec**: `spec.md`

## Summary

Replace the FB-060 `User Templates` select/listbox with a fixed-height scrollable table/list. Preserve the existing client-side selection, load, save, update, delete, confirmation, notification, and antiforgery behavior. Move delete into each row as a compact trash button and remove the standalone delete action.

## Technical Context

**Language/version**: C# / .NET 8, Razor, JavaScript, CSS  
**Dependencies**: ASP.NET Core MVC, Razor Views, jQuery, Bootstrap/INSPINIA, Font Awesome, Playwright UI tests  
**Storage**: existing MS SQL user prompt template table; no schema changes  
**Testing**: `Portal.UiTests/FIX-057-user-template-table.cs`, adjacent `Portal.UiTests/FB-060-system-user-templates.cs`, relevant `Portal.Tests`, `dotnet build Portal/Portal.csproj --no-restore`

## Constitution Check

- **MVC/Razor architecture**: PASS - changes stay in existing view, JS, CSS, and UI tests.
- **Bug Backlog item selected**: PASS - `docs/Bug-Backlog.md` item `FIX-057`.
- **Dedicated git branch created before edits**: PASS - `FIX-057-user-template-table`.
- **UI/UILib reviewed**: PASS - `UILib/table_basic.html` and `UILib/modal_window.html`.
- **Portal UI Conventions**: PASS - destructive delete uses shared confirmation and notification patterns.
- **Playwright browser-launch contract**: PASS - new test uses `Portal.UiTests/UiBrowserLauncher.cs`.
- **Database/env changes**: NOT APPLICABLE.

## Project Structure

```text
docs/Bug-Backlog.md
specs/FIX-057-user-template-table/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md
Portal.UiTests/FIX-057-user-template-table.cs
Portal.UiTests/FB-060-system-user-templates.cs
Portal/Views/Chats/_Editor.cshtml
Portal/wwwroot/js/chat-template-editor.js
Portal/wwwroot/css/style.css
```

## Approach

1. Add pre-fix UI regression for table/no-select/row-delete behavior.
2. Run pre-fix UI test and record expected failure.
3. Change `_Editor.cshtml` from `select` to table container and row markup.
4. Update `chat-template-editor.js` to treat table rows as the list model while preserving the existing selected-id, load, save, update, and delete flow.
5. Update CSS for fixed 350px scroll, row selected state, compact delete button, empty/unavailable states, and mobile behavior.
6. Update FB-060 regression expectations away from `select` and external delete.
7. Run post-fix UI/build/backend checks and close backlog only after evidence is recorded.

## Risks

- Existing FB-060 tests rely on `SelectOptionAsync`; update them to click rows.
- Existing JS uses `.val()` on the select; replace with a small selected-id helper while keeping names and data attributes stable enough for tests.
- Delete row button click must not also trigger row selection in a way that changes the template intended for deletion.
