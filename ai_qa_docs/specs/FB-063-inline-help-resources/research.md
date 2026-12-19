# FB-063 inline helps localized resources

## Solution: standard ASP.NET Core localization for inline help copy

**Decision**: connect built-in localization to `Portal/Program.cs` via `builder.Services.AddLocalization(options => options.ResourcesPath = "Resources")` and use type-based `IStringLocalizer<InlineHelpResources>` to obtain inline help text.

**Justification**: this is a standard `.NET` resource/localization mechanism, does not require runtime DB storage, management UI, externalA new front-end pipeline or service. Resources become tracked source-controlled UI copy and can be retrieved laterculture-specific `.resx` files without data migration.

**Alternatives considered**:

- Leave DB-backed `InlineHelpItems`: Owner decision rejected, as update without restart, enable/disable, tenant/role rules and management UI are not required.
- JSON/YAML/static config: Rejected because it is not a standard.NET localization path and creates a third source of truth.
- Use custom localization service/helper: Rejected at this stage because the owner has agreed no new helper/component/service and accepts limited duplication.

## Solution: placement of resource marker

**Decision**: Create a marker class `Portal.InlineHelpResources` in root namespace and default resource file `Portal/Resources/InlineHelpResources.resx`.

**Justification**: `ResourcesPath = "Resources"` root-namespace marker gives a predictable base name for `IStringLocalizer<InlineHelpResources>` and avoids random `Resources.Resources.*` naming. Marker class is not a helper/service; it is only a standard localization anchor.

**Alternatives considered**:

- Marker class inside namespace `Portal.Resources`: risk of incorrect or less obvious resource base name if file placement is also `Resources/`.
- View-localizer resources tied to `_Editor.cshtml` or `_InlineHelpButton.cshtml`: harder to reuse because the same five keys are shared by Create/Edit and partial rendering, and key names are domain/UI contracts rather than view-only labels.

## Solution: key mapping and canonical diagnostics

**Decision**: canonical help keys remain:

| Help key | Text resource key |
|----------|-------------------|
| `ChatTemplate.Title` | `ChatTemplate.Title.HelpText` |
| `ChatTemplate.DialogInitiator` | `ChatTemplate.DialogInitiator.HelpText` |
| `ChatTemplate.SystemPrompt` | `ChatTemplate.SystemPrompt.HelpText` |
| `ChatTemplate.SystemTemplates` | `ChatTemplate.SystemTemplates.HelpText` |
| `ChatTemplate.UserTemplates` | `ChatTemplate.UserTemplates.HelpText` |

**Justification**: canonical help keys remain stable for markup diagnostics/UI tests via `data-inline-help-key`, while resourceValues use the revised convention `<HelpKey>.HelpText`. This keeps the explicit semantics of localization keys unchanged.existing UI/test identity.

**Alternatives considered**:

- Use full resource key in `data-inline-help-key`: rejected, because it changes canonical diagnostics and mixes localization storage identity with UI target identity.
- Use short keys like `Title.HelpText`: rejected, because future resources for other pages could collide or become ambiguous.

## Solution: missing resource fails closed

**Decision**: `_InlineHelpButton.cshtml` renders nothing when localized text is missing, whitespace, `ResourceNotFound`, or equal to the requested text resource key. Resource key must not appear in `data-content`, `data-inline-help-text`, popover body or visible text.

**Justification**: ASP.NET Core localizers may return key as fallback. Hide the optional help button lessIt is more risky than showing the user `ChatTemplate.Title.HelpText`. This is in accordance with the accepted requirement: missing resources should notCreate a broken UI.

**Alternatives considered**:

- Render disabled icon for missing text: rejected, because it exposes an implementation failure in user UI and adds an unapproved UI state.
- Show a generic fallback message: rejected, because it can mislead users and still hides the actual missing translation problem from tests.

## Preserve existing partial and popover behavior

**Decision**: keep/adapt existing `Portal/Views/Shared/_InlineHelpButton.cshtml`; keep current `.inline-help-label-row`, `.inline-help-button`, `.inline-help-popover` CSS and `initializeInlineHelpPopovers()` behavior unless implementation tests expose a narrow issue.

**Justification: UI Owner has made a decision without visible pattern change. Existing JavaScript already initializes popoverswith `html: false`, one-open-popover behavior, click/keyboard support and body container. Razor attribute encoding plus `html: false`keep HTML/Markdown-like resource values literal.

**Alternatives considered**:

- Introduce a tag helper/view component/helper: rejected per clarification.
- Move popover text resolution into controller service: rejected because it would recreate a runtime abstraction that the feature explicitly avoids.

## Solution: UI-only inline help contract instead of DB DTO

**Decision**: remove `InlineHelpItem`, `InlineHelpCatalogResult`, `IInlineHelpCatalogService` and DB-derived `InlineHelpItemViewModel`. If a model remains, it should be a minimal UI-only contract for the partial, such as `HelpKey`, `ElementLabel` and `Placement`; it must not include `PageKey`, `SectionKey`, `IsActive`, `DisplayOrder`, `RowVersion`, DB availability or load-failed state.

**Justification**: You only need to know which label gets which canonical help key and placement. Text resolved by localization, so DB catalog concepts are no longer valid.

**Alternatives considered**:

- Keep current `InlineHelpItemViewModel` and populate only some fields: rejected because stale DB-shaped fields preserve the old mental model and encourage future DB fallback.
- Resolve resources directly inline five times in `_Editor.cshtml`: acceptable if implementation stays simple, but partial-level resolution better centralizes missing-resource hiding while still respecting no new helper/service.

## Database cleanup destructive and intentional

**Decision**: delete `Database/dbo/Tables/InlineHelpItems.sql`, delete `Database/Scripts/SeedInlineHelpItems.sql`, remove both includes from `Database/Database.sqlproj`, and remove `:r ..\..\Scripts\SeedInlineHelpItems.sql` from `Database/dbo/PostDeployment/SeedSettings.sql`.

**Justification: DB storage is no longer the source of truth. Keeping table/seed will leave dual ownership behind.schema sync recreates unused legacy data. Owner explicitly accepted discarding legacy inline help rows.

**Alternatives considered**:

- Keep table unused for one release: rejected because it preserves stale schema and seed obligations without runtime value.
- Drop only seed and leave table: rejected, because runtime no longer reads it and post-sync verification requires `OBJECT_ID` to be null.

## Solution: Replace DB-backed tests, not save them as-is

**Decision**: remove or retire DB-backed `Portal.Tests/InlineHelp/FB061_*` tests that assert table/seed/service behavior; add resource-backed tests for keys/resources/missing fallback/plain-text contract. Replace `Portal.UiTests/FB-061-inline-help.cs` and `Portal.UiTests/FIX-058-template-inline-help-items.cs` with `Portal.UiTests/FB-063-inline-help-resources.cs` coverage that does not create or upsert `dbo.InlineHelpItems`.

**Justification: old tests validate behavior that is deleted. Their preservation will lead to a fall afterImplement or keep DB compatibility. The new test contract must prove that the resources are workingNo table.

**Alternatives considered**:

- Modify old FB-061/FIX-058 tests in place: acceptable only for shared helpers, but feature-specific coverage should use `FB-063-inline-help-resources.cs` per constitution.
- Skip UI tests because visual pattern is changed: rejected, because storage migration affects rendered popover data and missing-resource behavior.
