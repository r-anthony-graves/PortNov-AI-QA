# Research: FB-061 Inline Help Tips for Portal Elements

> **DEPRECATED / superseded**: DB-backed catalog, server-side catalog hydration and Database seed solutions are replaced by `FB-063`.
> For new works, use the resource-backed approach from `specs/inline-help.md`.

## Solution 1: DB-backed catalog with stable logic keys

**Decision**: create a `InlineHelpItems` directory where the help item is associated with the UI element via `HelpKey`, `PageKey`, `SectionKey` and `ElementKey`, rather than via CSS selector or DOM id.

**Rationale: Logical keys survive small Razor/layout changes better than CSS selectors. They are also easier for seed data, backend filtering and future UI management.

**Alternatives considered**:

- Hardcode text in Razor: Rejected because the requirement explicitly requires you to store text and metadata in a database.
- Store CSS selector in DB: Rejected as more fragile and potentially tied to internal markup.
- User-scoped help content: Rejected for FB-061 because the current scope requires a general first help item, not personalization.

## Solution 2: Plain text only rendering

**Decision: `HelpText` is stored as bounded text value and renders only as text content; HTML and Markdown-like characters are displayed literally.

**Rationale**: The user has specified variant A. This reduces XSS risk and keeps the first version simple.

**Alternatives considered**:

- Sanitized HTML: Rejected as unnecessary complexity and not requested.
- Markdown: Rejected because formatting is not needed for short inline hints.

## Solution 3: Server-side hydration in page view model

**Decision**: `ChatsController` loads active inline help items for the Chat Template editor context and passes them through the existing view model. Razor renders help buttons only when an active item exists.

**Rationale**: first scope needs one static page context, and server-side hydration avoids a new public read endpoint, extra client fetch, and auth surface. Failure can be handled by hiding help buttons while leaving the form usable.

**Alternatives considered**:

- Public AJAX endpoint for help text: deferred until there is a management UI or dynamic page-level loading need.
- Client-side embedded static JSON: rejected because DB remains runtime source of truth.

## Solution 4: Shared UI partial plus existing Bootstrap popover

**Decision**: create or reuse a small shared Razor partial/helper for the inline help button. The button uses primary `.btn-circle` styling at 70% of the reference size, Font Awesome question icon, and Bootstrap popover with top placement. Popover body uses an info-alert visual treatment matching `UILib/notifications.html`.

**Rationale**: this follows owner-provided references and keeps future help placements consistent without introducing a new UI framework.

**Alternatives considered**:

- Tooltip instead of popover: rejected, because the owner requested `Popover on top`.
- Permanent explanatory text under the field: rejected, because inline help should show on demand.
- New icon package: rejected because Portal already uses Font Awesome

## Solution 5: Seed through Database ZZXPH0Z pattern

**Decision**: add `Database/Scripts/SeedInlineHelpItems.sql` and include it from `Database/dbo/PostDeployment/SeedSettings.sql`. The seed uses MERGE/upsert style for `ChatTemplate.Title`.

**Rationale**: this matches the existing seed scripts for system/user prompt templates and keeps seed content with the Database project source of truth.

**Alternatives considered**:

- Seed from app startup: rejected, because schema/data catalog ownership belongs to Database project in this repo.
- Manual SQL in target DB only: rejected by constitution; schema/data setup must be repeatable.

## Decision 6: Focused verification strategy

**Decision**: backend tests cover catalog filtering, inactive/missing behavior, text constraints/plain-text contract and safe logging; UI tests cover create/edit Title button visibility, popover text/style/placement, keyboard activation, close behavior, and desktop/mobile overlap.

**Rationale**: the feature touches both DB-backed behavior and visible UI. Playwright coverage is required by project rules for new UI functionality.

**Alternatives considered**:

- Manual UI smoke only: rejected, because `Portal.UiTests` coverage is mandatory for UI changes.
- Full end-to-end database sync in automated UI test: deferred; schema sync is validated through Database project/SSDT and environment-specific checklist.
