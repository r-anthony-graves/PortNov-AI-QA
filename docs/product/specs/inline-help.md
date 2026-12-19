# Inline help: canonical implementation guide

## Status

Current canonical approach: resource-backed inline help introduced by `FB-063`.

Deprecated approach: DB-backed inline help from `FB-061` (`dbo.InlineHelpItems`, seed script, EF entity, catalog service and controller hydration). Do not use the DB-backed design for new work unless a new approved backlog item explicitly reintroduces runtime-editable help content.

## Scope

Inline help is short Portal UI copy shown on demand next to a specific form label/control. It is not business data, not tenant/user configuration, and not runtime-managed content.

Use this guide for any future Portal feature or fix that adds, changes or verifies inline help.

## Storage and localization

- Store inline help text in standard .NET localization resources under `Portal/Resources`.
- Use `Portal.InlineHelpResources` as the marker class for type-based `IStringLocalizer<InlineHelpResources>`.
- Configure localization in `Portal/Program.cs` with `ResourcesPath = "Resources"`.
- Resource keys must use the pattern `<CanonicalHelpKey>.HelpText`.
- Canonical help keys must omit the `.HelpText` suffix, for example `ChatTemplate.Title`.
- Keep default English text in the default `.resx`; add culture-specific `.resx` files only when localization work explicitly requires them.

## Rendering contract

- Reuse `Portal/Views/Shared/_InlineHelpButton.cshtml`.
- Pass an `InlineHelpButtonDefinition` with:
  - `HelpKey`: canonical key without `.HelpText`;
  - `ElementLabel`: accessible label target;
  - `Placement`: optional Bootstrap placement, default `top`.
- `_InlineHelpButton.cshtml` resolves `HelpKey + ".HelpText"` via `IStringLocalizer<InlineHelpResources>`.
- Render nothing when the definition is missing, `HelpKey` is blank, the resource is missing, the resource is empty/whitespace, or the localized value equals the resource key.
- Preserve `data-inline-help-key` as the canonical key without `.HelpText`.
- Help text is plain text only. Razor attribute encoding and Bootstrap popover `html: false` must remain in place.

## Visual and interaction contract

- Use the existing primary circular question button pattern:
  - `btn btn-primary btn-circle inline-help-button`;
  - Font Awesome question icon;
  - Bootstrap popover, default placement `top`;
  - existing `.inline-help-label-row`, `.inline-help-button` and `.inline-help-popover` styling.
- Do not add a new frontend framework, icon package or build pipeline for inline help.
- Preserve existing behavior in `Portal/wwwroot/js/chat-template-editor.js`: click/keyboard activation, one open popover, outside click close and Escape close.
- Opening/closing help must not mutate form values.

## Explicitly deprecated DB-backed design

Do not add or restore these artifacts for inline help:

- `dbo.InlineHelpItems`;
- `Database/Scripts/SeedInlineHelpItems.sql`;
- Database project includes for inline help table/seed files;
- `InlineHelpItem` EF entity or `InlineHelpItems` `DbSet`;
- `IInlineHelpCatalogService` or `InlineHelpCatalogService`;
- controller/viewmodel hydration dictionaries for inline help catalog rows;
- UI tests that create, seed, upsert or query `dbo.InlineHelpItems`.

If future requirements need runtime editing, owner/tenant/role-specific help, enable/disable flags or management UI, create a new backlog feature first. That feature must explicitly justify why static localized UI copy is insufficient and must define a new storage contract instead of silently reviving FB-061.

## Tests and verification

For any inline help change:

- Add/update backend tests in `Portal.Tests` for resource keys, default values and missing-resource fail-closed behavior.
- Add/update Playwright UI tests in `Portal.UiTests` for visible buttons, exact popover text, keyboard/click behavior, close behavior, no layout overlap and no form value mutation.
- UI tests must use `Portal.UiTests/UiBrowserLauncher.cs`; do not call `playwright.Chromium.LaunchAsync(...)` directly in feature tests.
- Run source scan:

```powershell
rg "InlineHelpItems|SeedInlineHelpItems|IInlineHelpCatalogService|InlineHelpCatalogService" Portal Database Portal.Tests Portal.UiTests
```

Expected result: no DB-backed inline help runtime/test/schema references.

## Reference specs

- Canonical migration and implementation: `specs/FB-063-inline-help-resources/`
- Current UI/resource contract: `specs/FB-063-inline-help-resources/contracts/inline-help-resource-ui.md`
- DB removal contract: `specs/FB-063-inline-help-resources/contracts/database-removal.md`
- Historical deprecated DB-backed design: `specs/FB-061-inline-help/`
