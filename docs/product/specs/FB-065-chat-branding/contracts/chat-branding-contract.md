# Contract: FB-065 Chat Branding

## Portal UI Contract

`Chat Templates -> Edit` must include a `Branding` tab in the existing chat template tab set.

- Tab header: `href="#branding-tab"`.
- Query string: `?tab=branding` activates the tab through `_EditorScripts.cshtml`.
- Partial: `_BrandingTab.cshtml`.
- The tab is always visible for saved and unsaved templates.
- For unsaved templates, state-changing controls are disabled and a save-template explanation is shown.
- For saved templates without `ChatBranding`, show `alert alert-info` with `data-chat-template-tab-notification` and disable state-changing controls.
- For saved templates with `ChatBranding`, controls are enabled.

Expected controls:

- Logo upload: PNG/JPEG/GIF, max 1 MB, square dimensions.
- Current logo preview/status when saved logo exists.
- Header background color input, optional `#RRGGBB`.
- Messages area background color input, optional `#RRGGBB`.
- Window background color input, optional `#RRGGBB`.
- Save button with Font Awesome save icon.
- Individual clear controls for logo and each color.
- `Reset all` button using the shared confirmation dialog (`data-confirm-form`, `data-confirm-message`).

Operation results:

- Redirect-after-POST uses TempData notification stack keys (`StatusMessage`, `ErrorMessage`, `WarningMessage` as appropriate).
- User messages never expose physical storage paths, internal object keys, raw bytes or raw exception details.

## Portal POST Contract

All state-changing endpoints require authenticated owner, POST and antiforgery token.

### Save Branding

`POST /Chats/{id}/Branding`

Form fields:

- `LogoFile`: optional file.
- `HeaderBackgroundColor`: optional string.
- `MessagesBackgroundColor`: optional string.
- `WindowBackgroundColor`: optional string.

Server behavior:

- Set `ChatTemplateId = id` from the route.
- Reject if template is missing, archived or not owned by current user.
- Reject if `ChatBranding` is disabled for current owner plan.
- Reject unsupported, empty, over-1-MB, corrupted or non-square logo.
- Reject non-empty colors that are not `#RRGGBB`.
- Save provided logo and colors; empty colors persist as null/default.
- Redirect to `Edit/{id}?tab=branding`.

### Clear Branding Field

`POST /Chats/{id}/Branding/Clear`

Form fields:

- `Field`: `Logo`, `HeaderBackgroundColor`, `MessagesBackgroundColor`, `WindowBackgroundColor`.

Server behavior:

- Recheck owner/template/capability.
- Clear only the selected field.
- Treat already-empty field as success.
- Redirect to `Edit/{id}?tab=branding`.

### Reset Branding

`POST /Chats/{id}/Branding/Reset`

Server behavior:

- Recheck owner/template/capability.
- Clear logo and all three colors in one operation.
- Do not mutate template content, links, sessions, transcripts, attachments, events, webhooks or billing data.
- Redirect to `Edit/{id}?tab=branding`.

## ChatWebApp Runtime Contract

Branding applies only when the customer has successfully entered active chat state for a link whose owner currently has `ChatBranding` enabled.

Active chat behavior:

- Header logo renders custom logo in the existing 50x50 slot when a readable logo exists.
- Header background uses `HeaderBackgroundColor` when present.
- Transcript/messages area background uses `MessagesBackgroundColor` when present.
- Body/window background uses `WindowBackgroundColor` when present.
- Readable foreground and border CSS variables are derived server-side from selected backgrounds.

Default behavior:

- Password gate uses default Product.Name logo/colors.
- Unavailable states use default Product.Name logo/colors: inactive, completed, blocked, abandoned, limit/quota, error, not found, deleted and unresolved.
- Capability disabled at runtime uses default Product.Name logo/colors even if settings remain stored.
- Missing logo binary falls back to default logo and logs sanitized diagnostic.

Suggested view output:

- `body` or `.chat-shell` receives inline CSS variables only for active custom branding.
- Logo `src` uses a controlled branding asset endpoint or safe data URL; it must not reveal raw storage keys.
- Tests should assert custom values through DOM/CSS and that default states contain no custom asset URL.

## Test Contract

Backend tests must cover:

- Owner isolation.
- Capability disabled direct POST rejection.
- Logo type/size/dimension/corruption validation.
- Color validation and normalization.
- Partial save, individual clear, reset all.
- Runtime active-chat branding resolution and default fallback states.
- Database schema object included in `Database.sqlproj`.

UI tests must cover:

- Branding tab visibility in saved edit view.
- Disabled banner and disabled controls for plan without `ChatBranding`.
- Enabled save flow for plan with `ChatBranding`.
- Invalid logo error without persisted settings.
- Individual clear and reset confirmation behavior.
- ChatWebApp active chat custom logo/colors on desktop and mobile.
- Password gate/unavailable states default branding.
