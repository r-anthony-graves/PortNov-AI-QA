# Contract: Removing Inline Help from Database

## The Domain

The contract describes the intentional removal of the legacy DB-backed inline help catalog from the `Database` project and Portal runtime.

## Changes to Database Project

The implementation should remove:

- `Database/dbo/Tables/InlineHelpItems.sql`;
- `Database/Scripts/SeedInlineHelpItems.sql`;
- `<Build Include="dbo\Tables\InlineHelpItems.sql" />` of `Database/Database.sqlproj`;
- `<None Include="Scripts\SeedInlineHelpItems.sql" />` of `Database/Database.sqlproj`;
- `:r ..\..\Scripts\SeedInlineHelpItems.sql` of `Database/dbo/PostDeployment/SeedSettings.sql`.

## Changes to runtime

The implementation must remove production runtime dependency from:

- `InlineHelpItem` EF entity;
- `InlineHelpItems` DbSet;
- `ApplicationDbContext` entity configuration for `InlineHelpItems`
- `InlineHelpCatalogResult`;
- DB-derived `InlineHelpItemViewModel`;
- `IInlineHelpCatalogService` and `InlineHelpCatalogService`;
- DI registration for inline help catalog service
- `ChatsController` inline help service constructor dependency;
- `ChatsController.HydrateInlineHelpCatalogAsync`;
- `ChatTemplateEditorViewModel.InlineHelpItems`;
- `ChatTemplateEditorViewModel.InlineHelpCatalogLoadFailed`;
- `ChatTemplateEditorViewModel.GetInlineHelp`;
- stale `@using Portal.Models.InlineHelp` if namespace is no longer needed.

## Cleaning tests

The implementation should remove or replace tests that state DB-backed behavior:

- `Portal.Tests/InlineHelp/FB061_InlineHelpSeedTests.cs`;
- `Portal.Tests/InlineHelp/FB061_InlineHelpModelTests.cs`;
- `Portal.Tests/InlineHelp/FB061_InlineHelpCatalogServiceTests.cs`;
- `Portal.Tests/InlineHelp/FB061_InlineHelpLoggingTests.cs`;
- DB schema/upsert behavior in `Portal.UiTests/FB-061-inline-help.cs`;
- DB schema/upsert behavior in `Portal.UiTests/FIX-058-template-inline-help-items.cs`.

Replacement tests must validate resource-backed behavior and must not create, see, upsert, or query `dbo.InlineHelpItems`.

## Waiting for schema sync

Schema compare/sync against target DB should drop:

- table `dbo.InlineHelpItems`;
- `PK_InlineHelpItems`;
- `UX_InlineHelpItems_Active_HelpKey`;
- `IX_InlineHelpItems_Active_Page_Element`;
- all constraints/defaults tied to the table;
- all legacy inline help rows.

Destructive removal is accepted by scope. Backfill is not required.

## Post-sync verification

After schema sync, execute against target DB:

```sql
SELECT OBJECT_ID(N'dbo.InlineHelpItems', N'U') AS InlineHelpItemsObjectId;
```

Expected value: `NULL`.

Also check the source tree:

```powershell
rg "InlineHelpItems|SeedInlineHelpItems|IInlineHelpCatalogService|InlineHelpCatalogService" Portal Database Portal.Tests Portal.UiTests
```

Expected result after implementation: no production DB-backed references. Resource-backed names with `InlineHelp` are allowed unless they refer to DB storage, seed or catalog service.

## Validation commands

- App-only build: `dotnet build Portal/Portal.csproj --no-restore`
- DB/full solution validation: Visual Studio MSBuild with SSDT

`dotnet build Portal.sln` should not be used as a full solution validation because `.sqlproj` requires SSDT targets.
