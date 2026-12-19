# Implementation Plan: FIX-055 Client notification template save redirects to 404

**Branch**: `FIX-055-client-template-save-redirect` | **Date**: 2026-07-04 | **Spec**: `spec.md`

## Summary

The edit modal posts both route ids and hidden model fields. The hidden field `name="Id"` can be used by model binding for the simple action parameter `id`, so the controller can redirect to `/Chats/Edit/{clientNotificationTemplateId}`. The fix explicitly binds route ids from the route and keeps the service model populated with the intended ids.

## Technical Context

**Language/Version**: C# / ASP.NET Core MVC, Razor, Playwright UI tests
**Primary Dependencies**: Portal MVC, Entity Framework Core, Microsoft Playwright, xUnit
**Storage**: Existing Portal SQL Server database, no schema changes
**Testing**: `Portal.UiTests` regression and targeted `Portal.Tests` or `Portal` build
**Project Type**: Existing MVC web application

## Constitution Check

- Dedicated FIX branch exists before backlog/spec/test/production changes.
- Backlog entry created in `docs/Bug-Backlog.md`.
- Pre-fix UI test is added before production code changes.
- No Database, environment principal, or schema project changes are planned.
- UI convention impact is limited to preserving the current Notifications modal flow.

## Implementation Steps

1. Add `Portal.UiTests/FIX-055-client-template-save-redirect.cs` to reproduce the redirect bug.
2. Run the FIX UI test before production code when the local Portal/UI environment allows it.
3. Update client notification POST actions in `ChatsController` so ids are bound from route values.
4. Ensure the update model uses the route `templateId` and owning route `id`.
5. Run post-fix UI/build checks and record results in `quickstart.md`.
6. Close the backlog item only after verification.

## Risk

The main risk is accidentally changing create/delete/default behavior for client notification templates. The controller changes should be scoped to binding source annotations and model id assignment.
