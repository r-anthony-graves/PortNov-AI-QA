# Quickstart: Setting up a chat template

> **PARTIALLY SUPERSEDED BY FB-028 (2026-05-13)**: historical required-field builder, field validation/criticality/retry controls and `ChatTemplateRequiredFields` were removed from MVP. Retain only the simple template concepts: title, system prompt, dialog initiator, opening message, completion message and links. New feature work must use simple prompt flow (`Dialog instructions` + `Extraction rules`) and `ChatSessionStructuredDataState`.
## Local build and tests

```powershell
dotnet build Portal/Portal.csproj --no-restore
dotnet test Portal.Tests/Portal.Tests.csproj --no-restore
```

If SSDT tooling is unavailable locally, `dotnet build Portal.sln` may not validate `Database.sqlproj`; verify SQL files with schema text tests and Visual Studio schema compare when SSDT is available.

## Manual UI checks

1. Sign in as a regular user.
2. Open `/Chats`.
3. Verify empty state and `New template` action.
4. Create a template with Bot initiator and no opening message; verify validation error.
5. Add required fields for email and US phone; save.
6. Reopen edit page and verify fields, order, validation type, criticality and retry values.
7. Try invalid regex and verify inline error without losing entered data.
8. On edit page, verify Delete is in the same action row as Save/Cancel, right-aligned, confirmed before submit, and removes the template from the list.
9. Check desktop and mobile widths for table, editor, inline rows, buttons, breadcrumbs and validation messages.

## Authorization checks

1. Create a template as user A.
2. Sign in as user B.
3. Request `/Chats/Edit/{templateIdFromUserA}`.
4. Verify `404 NotFound` or equivalent non-disclosing result.

## Database checks

1. Confirm `Database/dbo/Tables/ChatTemplates.sql` exists.
2. Confirm `Database/dbo/Tables/ChatTemplateRequiredFields.sql` exists.
3. Confirm constraints for ownership, enum values, field key uniqueness and order uniqueness.
4. Run schema compare/sync against the same remote target workflow used for FB-004.
5. Confirm schema diff only adds FB-005 objects and does not modify/drop existing FB-001..FB-004 tables.

## No-go checks

- No EF migrations were added.
- No new frontend dependencies or build pipeline were added.
- No link management, ChatWebApp runtime UI, AI orchestration or conditional branches were implemented in FB-005.
