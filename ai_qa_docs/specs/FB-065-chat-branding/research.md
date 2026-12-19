# Research: FB-065 Customer Chat Branding

## Decision: Use existing `ChatBranding` capability

**Rationale**: `PlanCapabilities` already contains key `ChatBranding`, and seed shows Free/Pro disabled and Business enabled. This corresponds to the current Usage/Subscription UX and does not require a new billing matrix.

**Alternatives considered**:
- Add a new capability key. Rejected: would create duplicate business sense and migration risk.
- Only check your business hardcoded plan. Rejected: Violates the DB-backed override model.

## Decision: `Branding` tab follows Webhooks disabled pattern

**Rationale**: `_WebhooksTab.cshtml` already specifies the local Portal pattern: tab visible, `alert alert-info` when capability disabled, controls disabled, server-side POST rejects. For the new tab, this is the most predictable UX.

**Alternatives considered**:
- Hide the tab when unavailable ability. Rejected: The user explicitly asked for a tab that is always available.
- A separate Branding page. Rejected: Violates the selected owner workflow `Chat Templates -> Edit`.

## Decision: Store settings in SQL, logo binary in app-managed storage root

**Rationale**: Business settings must live in the MS SQL/Database project; binary must not fall into tracked `wwwroot`.Existing ZZXPH1ZZ/ZZXPH2ZZ is already available in both Portal and ChatWebApp via `AttachmentStorageOptions`, so you can add branding-specificservice/key prefix on top of existing storage root.

**Alternatives considered**:
- Save the logo in `wwwroot/uploads`. Rejected: Public static files are harder to protect against owner/template leak and easy to get into tracked assets.
- Store logo bytes directly in SQL. Rejected: Increases DB footprint for binary payloads without need.
- Add a new storage root/env var. Rejected for baseline: existing app-managed storage root already solves the problemA new env var is only acceptable if the implementation reveals a real operational need.

## Decision: separate owner-scoped table `dbo.ChatTemplateBrandingSettings`

**Rationale**: branding optional and may not be available for most templates, so a separate table with one activeRow per template is easier than expanding `ChatTemplates` nullable columns. OwnerUserId is duplicated for owner isolation queriesand constraints.

**Alternatives considered**:
- Add nullable columns directly to `ChatTemplates`. Rejected: mixes template core fields and paid branding extension.
- General key-value settings table. Rejected: weaker schema constraints for colors/logo metadata.

## Decision: logo validation via server-side signature/dimension parser for PNG/JPEG/GIF

**Rationale**: Current projects do not contain an image decoder package. For the requirements of the feature is safe enough to checkfile size, normalized content type/extension, format signature and image dimensions: PNG IHDR, GIF logical screen descriptorJPEG SOF markers. It is cross-platform and does not require `System.Drawing.Common`.

**Alternatives considered**:
- Add ImageSharp/SkiaSharp. Left as fallback if the internal parser proves to be insufficient, but basic is the new dependency and restore burden.
- Trust browser content type or extension. Rejected: spec requires you to check the actual image.

## Decision: partial customization with per-field defaults

**Rationale**: clarification confirmed logo and each color are optional. Settings row can exist with any subset; null means current Product.Name default for that field.

**Alternatives considered**:
- Require all fields in one save. Rejected: Contrary to clarification.
- Store defaults as concrete values. Rejected: Complicates future default brand updates.

## Decision: apply branding only to active chat state after entry

**Rationale**: spec requires default branding on password gate and unavailable states. Therefore ChatWebApp should attach branding only when `ChatSessionEntryResult.State == "chat"` and owner capability is enabled. Blocked/completed states reached from existing active session should use defaults per FR-017/clarification, even if a settings row exists.

**Alternatives considered**:
- Include branding in link resolution response. Would expose custom branding before password gate.
- Apply branding to all states for a known link. Rejected: Contrary to security clarification.

## Decision: derive readable foreground/border colors automatically

**Rationale**: Portal exposes only three background colors. ChatWebApp can derive text, muted and border colors from luminance/contrast and inject CSS variables, while preserving valid `#RRGGBB` backgrounds.

**Alternatives considered**:
- Reject low-contrast colors. Rejected: clarification says valid backgrounds should not be rejected only for contrast.
- Expose text/border controls. Outside current scope and would complicate UI.

## Decision: reset all deletes/clears branding settings without touching other chat data

**Rationale**: reset all must return logo/colors to defaults and not mutate template title, links, sessions, transcripts, attachments, events, webhooks or billing data. A delete of the branding row or full nullable clear both satisfy runtime defaults; implementation should choose the simpler approach that keeps orphan cleanup safe.

**Alternatives considered**:
- Soft-delete branding settings with historical rows. Rejected for MVP: no audit/history requirement in spec.
- Immediate binary delete in the same transaction. Optional best effort; failure must not corrupt DB state.
