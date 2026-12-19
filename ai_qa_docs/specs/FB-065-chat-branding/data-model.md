# Data Model: FB-065 Customer Chat Branding

## Entity: ChatTemplateBrandingSetting

Owner-scoped branding settings for one chat template. Absence of a row means full default Product.Name branding.

**Fields**

- `Id` (`uniqueidentifier`, required): primary key.
- `ChatTemplateId` (`uniqueidentifier`, required): target chat template.
- `OwnerUserId` (`nvarchar(450)`, required): owner isolation and authorization scope.
- `LogoOriginalFileName` (`nvarchar(260)`, nullable): sanitized original filename.
- `LogoStoredObjectKey` (`nvarchar(500)`, nullable): app-managed storage key, never shown to users.
- `LogoContentType` (`nvarchar(120)`, nullable): normalized `image/png`, `image/jpeg` or `image/gif`.
- `LogoByteSize` (`bigint`, nullable): accepted file size, max `1048576`.
- `LogoPixelWidth` (`int`, nullable): decoded image width.
- `LogoPixelHeight` (`int`, nullable): decoded image height.
- `HeaderBackgroundColor` (`char(7)` or `nvarchar(7)`, nullable): optional `#RRGGBB`.
- `MessagesBackgroundColor` (`char(7)` or `nvarchar(7)`, nullable): optional `#RRGGBB`.
- `WindowBackgroundColor` (`char(7)` or `nvarchar(7)`, nullable): optional `#RRGGBB`.
- `CreatedUtc` (`datetime2(7)`, required): creation timestamp.
- `UpdatedUtc` (`datetime2(7)`, required): last update timestamp.

**Relationships**

- `ChatTemplateBrandingSetting.ChatTemplateId -> ChatTemplates.Id`; delete behavior should remove branding when the template is deleted.
- `ChatTemplateBrandingSetting.OwnerUserId -> AspNetUsers.Id`; no SQL security objects/users/logins are added.
- Unique active row per `ChatTemplateId`. Because MVP has no history rows, a unique index on `ChatTemplateId` is sufficient; an additional query index on `(OwnerUserId, ChatTemplateId)` supports owner reads.

**Validation and constraints**

- `OwnerUserId` and `ChatTemplateId` must match the owner template checked by service code.
- Logo metadata is all-null when no logo exists.
- If `LogoStoredObjectKey` is not null, `LogoOriginalFileName`, `LogoContentType`, `LogoByteSize`, `LogoPixelWidth` and `LogoPixelHeight` are required.
- `LogoContentType` allowed values: `image/png`, `image/jpeg`, `image/gif`.
- `LogoByteSize` is `> 0` and `<= 1048576`.
- `LogoPixelWidth` and `LogoPixelHeight` are positive and equal.
- Each color is null or matches `#[0-9A-Fa-f]{6}`; service should normalize saved values to uppercase.

**State transitions**

- `Missing` -> `SavedPartial`: first save creates row with any subset of logo/colors.
- `SavedPartial` -> `SavedPartial`: save replaces changed fields and leaves omitted optional fields as posted.
- `SavedPartial` -> `LogoCleared`: clear logo nulls only logo metadata/object key.
- `SavedPartial` -> `ColorCleared`: clear a single color nulls only that color.
- `SavedPartial` -> `Reset`: reset all removes row or nulls all branding columns; runtime sees defaults.
- `SavedPartial` + capability disabled: settings remain persisted but Portal controls disabled and ChatWebApp returns defaults.

## View Model: ChatTemplateBrandingTabViewModel

Portal tab display model.

**Fields**

- `ChatTemplateId`
- `CanEditBranding`
- `CapabilityEnabled`
- `DisabledReason`
- `HasLogo`
- `LogoFileName`
- `LogoContentType`
- `LogoByteSize`
- `LogoPixelWidth`
- `LogoPixelHeight`
- `HeaderBackgroundColor`
- `MessagesBackgroundColor`
- `WindowBackgroundColor`

**Rules**

- For unsaved template: `ChatTemplateId = Guid.Empty`, `CanEditBranding = false`, reason explains saving is required.
- For saved template without capability: `CapabilityEnabled = false`, `CanEditBranding = false`, reason follows Webhooks-style paid feature messaging.
- For saved template with capability: fields reflect persisted settings and null means default.

## Input Model: SaveChatTemplateBrandingViewModel

Portal POST model for save/upload/colors.

**Fields**

- `ChatTemplateId`
- `IFormFile? LogoFile`
- `string? HeaderBackgroundColor`
- `string? MessagesBackgroundColor`
- `string? WindowBackgroundColor`

**Rules**

- POST requires antiforgery token.
- Service rechecks owner template, active/not archived state and `ChatBranding` capability.
- Empty color values normalize to null.
- Logo file is optional; when present, it is validated and replaces previous logo after successful save.

## Input Model: ClearChatTemplateBrandingFieldRequest

Single-field clear request.

**Fields**

- `ChatTemplateId`
- `Field` enum/string: `Logo`, `HeaderBackgroundColor`, `MessagesBackgroundColor`, `WindowBackgroundColor`

**Rules**

- Clearing an already empty field is a no-op success.
- Other fields remain unchanged.

## Runtime Model: ChatBrandingPresentation

ChatWebApp display model derived from settings only when state is active chat and capability is enabled.

**Fields**

- `IsCustom`
- `LogoUrl` or `LogoDataUrl` nullable
- `HeaderBackgroundColor`
- `MessagesBackgroundColor`
- `WindowBackgroundColor`
- `HeaderTextColor`
- `MessagesTextColor`
- `WindowTextColor`
- `BorderColor`

**Rules**

- Null background field means existing CSS default variable remains in effect.
- If logo binary is missing/unreadable, log sanitized diagnostic and use default logo.
- Text/border colors are derived from selected backgrounds; Portal does not store user-controlled foreground colors.

## Capability: ChatBranding

Existing DB-backed plan capability. No new table is needed.

**Rules**

- Missing plan assignment or missing disabled capability means disabled.
- Existing seed remains Free disabled, Pro disabled, Business enabled.
- Direct POSTs and ChatWebApp runtime both respect current capability, not only UI state.
