# Fee specification: Branding client chat

**Feature Branch**: `FB-065-chat-branding`  
**Created.**: 2026-07-22  
**Status**: Draft  
**Input description**: "It is necessary to implement the possibility of customizing the branding of chat chat (ChatWebApp) from Portal to Portal".Chat Templates -> Edit needs the Branding tab (always available but if the tariff does not allow it to be used you need to disablue).functionality and show a blue banner similar to Webhooks) the user can upload his logo in png format,jpeg, gif you need to check that the logo is square (since it is then displayed 50x50 pixels) when the logouploaded in the chat should display customized logo user can also change the background color for the titlechat, background color of the message area and background color of the entire window need a button to reset all parameters

## Purpose and boundaries

- **Purpose of the user script**: give the chat template owner a managed branding of an active client chat after login: the 50x50 px logo and three ChatWebApp background colors without changing the main AI/chat flow.
- **Outside the region**: white-label domains, favicon/apple-touch-icon/manifest, text/font/message colors customization, brandingPortal, email/SMS branding, commands/multi-accounts, AI behavior, billing checkout, change of tariff matrixIn addition to the existing `ChatBranding` capability.
- **User roles affected**: Authorized Portal user who owns chat template; end client who opens public chat link in ChatWebApp.
- **BRD compliance**: supports [docs/Product.Name-BRD.md](../../docs/Product.Name-BRD.md), Sections 4 “Review of the Decision”, 4.1 “Z`ChatWebApp` as a Separate Project”,5.2 "Creating and Configuring a Chat", 6.2 US-003 "Creating a Chat", 6.3 US-009/US-011 "End Customer Experience", 8 "Fare Plans"through paid capacity.
- **backlog correspondence**: implements [docs/Feature-Backlog.md](../../docs/Feature-Backlog.md) item `ZFB-065: Customer Chat Branding'; uses the existing capacity key `ChatBranding`, which is displayed in Usage/Subscription as a paid feature.
- **Backlog closeout**: After successful implementation of item `FB-065` in `docs/Feature-Backlog.md` should be upgraded from `[ ]` to `[x]`If a blocker is detected, the item remains open and the blocker is recorded in the final report.
- **Bug Backlog Compliance**: Not applicable.
- **Git workflow**: current branch of `FB-065-chat-branding`, created prior to changing Feature Backlog/spec/tests/production- code.
- **MVP/US market/out-of-scope check**: It is included in the MVP as paid business differentiation for public chat experience in the US market; does not affect out-of-scope mobile apps, custom domains, team accounts or direct billing.

## Clarifications

### Session 2026-07-22

- Q: What is the maximum size of a downloadable logo should be supported? A: Maximum 1 MB for the PNG/JPEG/GIF logo.
- Q: Should the branding setting be partial or require logo and all colors at once? A: Partial customization: logo and each color optional, empty values use default.
- Q: In what states should ChatWebApp show custom branding? A: Only active chat after login; password gate and unavailable states use default.
- Q: How to ensure the readability of the text on custom backgrounds? Automatically select readable text/border colors for selected backgrounds.
- Q: Can you clean individual branding options without a full reset? A: You can clean the logo and each color separately; `Reset all` clears everything at once.

## UI, navigation and coordination

- **Pages affected**: `Chat Templates -> Create/Edit` shared editor tabs; target user script is in `Chat Templates -> Edit -> Branding`. PublicThe ChatWebApp page on the chat link displays the applied branding only in the active chat state after logging in.
- **Shapes affected**: new form of branding settings for existing template: optional upload logo, optional headerbackground color, optional message area background color, optional window background color, save action, individualclear actions for logo and each color, reset all action. The empty value of each branding parameter independently meansdefault Product.Name value. If the shared editor shows a tab before template is saved, controls are disabled before it appears.backing entity.
- **Affected tables/lists**: Nope.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: no; the owner has explicitly selected the `Branding` tab within `Chat Templates -> Edit`, and the disabled entitlement state must repeat Webhooks.
- *Selected and agreed decision**: add `Branding` to the existing editor tabs set next to `Template`, `Links`,`Notifications`, `Events`, `Calendars`, `Webhooks`; tab is always visible, and availability of state-changing controls is determinedTemplate and capability `ChatBranding`.
- **UILib reference examples**: verified by `UILib/tabs.html` for tab layout, `UILib/form_basic.html` for form-group/control layout, `UILib/buttons.html` for save/resetaction style; the existing Webhooks tab is used as a local Portal reference for the `alert alert-info` entitlement banner anddisabled controls.
- **Component style**: use the current `_Layout`, `_Navigation`, `_TopNavbar`, `ibox`, Bootstrap rows/columns/forms/buttons and Font Awesome icons; do not add a new UI framework, icon package or frontend pipeline.
- **Portal UI Conventions**: tabs are followed by `Portal/Views/Chats/_EditorTabs.cshtml` and `_EditorScripts.cshtml`; operation result messages use notificationstack/TempData; reset all is destructive-like POST and must use common confirmation dialog; disabled paidCapacity banner uses `alert alert-info` as Webhooks.

## User scenarios and verification

### User Story 1 - Set up Chat Branding (Priority: P1)

The owner of chat template with available capacity `ChatBranding` opens `Chat Templates -> Edit -> Branding`, uploads a square logo and selects threebackground colors so that the end customer sees an active chat after logging in in the owner’s visual style.

**Why is this a priority?**: This is the main user result of the feature and the only way to create branding settings.

**Independent verification**: seed user with Business plan opens existing template, saves valid square PNG/JPEG/GIF and colors, then active chat state in ChatWebApp after login shows logo 50x50 px and applied backgrounds.

**Acceptance scenarios**:

1. **Dano.** The user owns the stored chat template and his current plan allows `ChatBranding`, ** when** he downloadssquare PNG/JPEG/GIF and saves branding, **then** Portal shows saved state without error, and ChatWebApp inThe active chat state displays the downloaded 50x50 px logo instead of the default logo.
2. **Dano.** The user owns the stored chat template and sets valid hex colors for header, messages area and window.background, ** when** the end client successfully logs into the active chat state, **then** the chat header, message area andThe windows use selected colors.
3. **Dano.** branding is already saved, ** when** the user reopens `Branding`, **then** the current logo and three colors are visible in the form as the saved state.
4. **Dano.** The user specifies only part of the branding parameters, ** when** the end client successfully logs in to the active chatstate, **then** the specified parameters apply, and the undefined logo/colors remain default ZZXPH1Z values.
5. **Dano.** The template has a logo and multiple colors, ** when** the user clears only one branding setting,**The cleaned parameter returns to default value and the remaining branding parameters remain unchanged.

---

### User history 2 - Restrict branding tariff (Priority: P1)

The user on the tariff without capacity `ChatBranding` sees the `Branding` tab, understands why it is not available, and cannot change branding settings.

**Why is this a priority?**: Capacity is already present in tariffs and must be enforced equally in UI, POST actions and public runtime.

**Independent verification**: seed user with Free/Pro plan opens `Chat Templates -> Edit -> Branding`; tab visible, banner `alert-info` displays unavailability, controls disabled, and POST save/upload/reset does not change data.

**Acceptance scenarios**:

1. **Dano.** The current user plan does not allow `ChatBranding`, ** when** he opens `Branding`, **then** the tab is visible,All state-changing controls are disabled, and the blue informational banner is shown using the Webhooks pattern.
2. **Dano.** A user without capability attempts to send branding POST directly, ** when** the request reaches the server,**The change is rejected with a secure user error, the template data does not change, and the eventlogged without the contents of the file.
3. **Dano.** template has retained custom branding, but the current owner plan no longer permits `ChatBranding`,**When the end client logs in to the active chat state, **Then ** ChatWebApp shows default Product.Name branding, andThe saved settings are not automatically deleted.

---

### User history 3 - Validate the logo (Priority: P2)

The template owner gets an understandable error if he tries to download an unsupported, empty, too large or unsquare file.

**Why is this a priority?**: The logo is displayed in a fixed 50x50 px slot; incorrect images break the appearance of the active chat state and create a security/storage risk.

**Independent verification**: Backend tests and UI tests send valid and non-valid files of different formats, check messages and no saving of a invalid file.

**Acceptance scenarios**:

1. **Dano.** The user selects a file with the extension/content type outside of PNG/JPEG/GIF, ** when** he saves branding, **then** the system rejects the file and shows an understandable error about the unsupported type.
2. **Dano.** The user selects a PNG/JPEG/GIF image with a width other than height, ** when** he saves branding, **then** the system rejects the file and tells the logo to be square.
3. **Dano.** The user selects a square animated GIF, ** when** the file passes the size and type restrictions, **then** the system accepts the file if the container dimensions are square.

---

### User Story 4 - Reset branding (Priority: P2)

The template owner can return default Product.Name logo/colors to active chat state with one command.

**Why is this a priority?**: Reset is needed to safely roll back customization without manually removing each field.

**Independent verification**: After saving custom logo/colors, the user clicks `Reset all`, confirms the action, Portal clears the branding state, and the active chat state in ChatWebApp again shows default logo/colors.

**Acceptance scenarios**:

1. **Dano.** Template retains custom logo and colors, ** when** the user clicks `Reset all` and confirms dialog,**Then** all branding settings are reset to default values and the saved logo is no longer used in active chat.state ChatWebApp.
2. **Dano.** The user has opened the confirmation dialog reset, ** when** he presses cancel, close, Escape or background, ** then** branding settings remain unchanged.

### Border cases

- Template is not saved: the tab can be seen through shared editor, but branding controls are disabled and explain the need to keep template.
- Template archived/deleted or owned by another owner: Portal does not show / save branding, ChatWebApp does not disclose the presence of other people's assets.
- ChatWebApp password gate, inactive, completed, blocked, abandoned, limit/quota, error, not found/deleted/unresolved states: always use default Product.Name branding
- The downloaded file has the correct extension, but is not decoded as an image of the specified type: the file is rejected.
- The image is 0/height 0, corrupted metadata or too large: the file is rejected.
- Logo file larger than 1 MB: file is rejected until metadata/settings. is saved
- The color is not `#RRGGBB`: the field deflects the server-side and stays in shape with an error.
- One or more branding fields are empty: empty fields are not considered errors and independently use default Product.Name values.
- Individual clear for the already empty logo/color: the operation is considered no-op success and does not change other branding parameters.
- Very dark, very light or saturated custom background colors: ChatWebApp automatically selects readable foreground/border colors instead of rejecting valid background colors.
- Logo object metadata is saved, but the binary file is missing or not readable: ChatWebApp uses default logo and logs sanitized diagnostic.
- When replacing the logo, the old logo object is no longer used; orphan cleanup/retention must be safely planned without deleting chat/session data.

## Requirements

### Functional requirements

- **FR-001**: Portal MUST show the `Branding` tab in the existing editor tabs for chat template, including when the current tariff does not allow the use of branding.
- **FR-002**: The `Branding` tab MUST show the blue informational banner over Webhooks pattern when the `ChatBranding` capability is not available to the current plan.
- **FR-003**: All upload/save/reset controls in the `Branding` tab MUST be disabled if the template is not already saved or the current plan does not allow `ChatBranding`.
- **FR-004**: Server-side save/upload/reset actions MUST re-check owner access, template active state and `ChatBranding` capability, regardless of the disabled UI.
- **FR-005**: A user with available capability MUST be able to download the logo only in PNG, JPEG/JPG or GIF formats.
- **FR-006**: System MUST reject logo upload greater than 1 MB until branding metadata/settings. is saved
- **FR-007**: The system MUST check the actual image dimensions of the loaded logo and accept only square images where width equals height.
- **FR-008**: The accepted custom logo must appear in ChatWebApp instead of default logo in header slot 50x50 px only in the active chat state after logging in for the corresponding chat template links.
- **FR-009**: The user MUST be able to specify individual background colors for header, messages area and whole chat window via valid `#RRGGBB` values.
- **FR-010**: Logo and each of the three color fields MUST be optional; the empty value of each field MUST independently use default Product.Name value without validation error.
- **FR-011**: ChatWebApp MUST apply stored branding colors to the header, message areas and window background only in the active chat state after the corresponding template is logged in to links/sessions.
- **FR-012**: ChatWebApp MUST automatically select readable foreground and border colors for selected background colors so that title, transcript, form and status text remain readable.
- **FR-013**: Valid `#RRGGBB` background colors MUST NOT be deflected due to low contrast; contrast handling is performed via automatic readable foreground/border selection.
- **FR-014**: The user MUST have a `Reset all` button which, after confirmation, returns the logo and all three colors to default Product.Name branding.
- **FR-015**: Reset all MUST reset all branding parameters in one operation and must not change title, prompt, links, sessions, transcripts, attachments, events, webhooks or billing data.
- **FR-016**: If `ChatBranding` ChatWebApp is not available, it MUST use default branding even if previously saved settings remain in the database.
- **FR-017**: ChatWebApp MUST use default Product.Name branding on password gate and unavailable states, including:inactive, completed, blocked, abandoned, limit/quota, error, not found, deleted and unresolved link states.
- **FR-018: Operation result messages MUST be understandable to the user and must not disclose physical storage paths, internal object keys or raw exception details.
- **FR-019**: Portal MUST be allowed to clear logo and each of the three color fields separately; individual clear returnsOnly the selected parameter to default value and does not change the other branding parameters.

### Authorization and security

- **AUTH-001**: Access to `Branding` in Portal is available only to authenticated users through existing Identity authorization; only chat templates of the current owner can be read/changed.
- **AUTH-002**: All state-changing branding actions require POST, antiforgery token, and server-side validation.
- **AUTH-003**: Plan entitlement is verified via existing user plan assignment + `PlanCapabilities.CapabilityKey = 'ChatBranding'`; no active plan or capability is considered disabled.
- **AUTH-004**: Public ChatWebApp can show custom logo/colors only after successfully logging in to active chat statefor active chat link; password gate and unavailable states should not disclose custom branding, but direct logo accessDo not disclose other people's / archived/deleted template assets.
- **AUTH-005**: Uploaded image validation must not trust only the extension or browser-supplied content type; the file must be decoded by a secure image reader path without SVG/scriptable content.

### Data and models

- **Substances**: `ChatTemplateBranding` for owner-scoped branding settings: `ChatTemplateId`, `OwnerUserId`, optional `LogoOriginalFileName`, optional `LogoStoredObjectKey`,optional `LogoContentType`, optional `LogoByteSize`, optional `LogoPixelWidth`, optional `LogoPixelHeight`, optional `HeaderBackgroundColor`, optional ZZXPH10Z.optional `WindowBackgroundColor`, `CreatedUtc`, `UpdatedUtc`.
- **Changes to ApplicationDbContext/EF Core models**: add owner-scoped EF model/DbSet for branding settings; link to existing `ChatTemplate` without changing chat/session runtime entities.
- **Source of business data**: Shared MS SQL database via EF Core for Portal and ChatWebApp; ChatWebApp reads and applies branding only for the current template in the active chat state after login.
- **Business settings/tariffs/limits**: existing `PlanCapabilities.ChatBranding` seed: Free/Pro disabled, Business enabled; the new feature does not change the schedule matrix, but must respect DB-backed overrides.
- **File configuration: No new secrets required. Logo binaries must not be included in tracked `wwwroot`; storage mustuse an existing app-managed upload/storage pattern or other plan confirmed by DB-backed/runtime storage without realsecrets. If planning proves the need for a new storage env variable, `.env.example` should be updated securely.non-secret placeholder.

### Database and Database Project

- **Affected Database Project Objects**: new `dbo.ChatTemplateBrandingSettings` table or equivalent owner-scoped Database project objectfor branding settings/logo metadata; `Database.sqlproj` must include a new object. Existing ZZXPH2ZZ/ZZXPH3ZZ used without modificationseed values, other than testing for `ChatBranding`.
- **SQL security bindings**: SQL users/logins/server principals/role memberships are environment-specific and are not included in `Database.sqlproj`, DACPAC or schema sync.
- **Expected schema diff**: add table + FK to `dbo.ChatTemplates`, owner-scope FK/constraint to `dbo.AspNetUsers` or validated owner column,unique constraint/index on active `ChatTemplateId`, constraints for nonblank storage key/content type when logo exists, positive byte sizeup to 1 MB, square dimensions, valid supported content types and valid `#RRGGBB` color values when color fields arepresent.
- **Transfer/backfill/cleanup of data**: backfill not required; existing templates receive default branding through no settingsrow or default values. When reset/replace may appear orphan logo binary, a safe cleanup policy should be described.In the plan.
- **Risks of deleting/changing existing data**: Existing chat templates, links, sessions, transcripts, event/webhook settings or billing records do not change. Reset removes/cleanses only branding settings of the current template.
- **Remote target database for sync**: The standard MS SQL target base is Portal/ChatWebApp for the current release environment; no separate new database target is entered.
- **Checking plan after schema sync**: Check for a new table, FK/index/constraints, no SQL security bindings in diff, successful write/read branding for owner template and default behavior for template without settings.

## Observations and errors

- **Logated events**: branding save accepted/rejected, logo upload validation rejected with reason category, logo storage/readfailure, reset accepted, entitlement blocked, ChatWebApp fallback to default because capability disabled or logomissing. Logs contain safe template/user identifiers, reason category, content type, byte size and dimensions; do not containraw file bytes, physical paths, storage root, secrets or full exception details in user-facing messages.
- **Runtime service debug panel**: not used.
- **User errors**: are shown via ModelState/TempData/notification stack in Portal; ChatWebApp silently falls back to default branding for missing/unavailable custom asset.
- **Developer/operational errors**: storage/DB/decode failures with sanitized context and exception object server-side.

## Criteria for success

### Measurable results

- **SC-001**: The Business plan user can configure the logo, any subset of 3 colors or logo + 3 colors.set parameters in active chat state ChatWebApp in one edit/save cycle in less than 2 minutes in local verification.
- **SC-002**: 100% of invalid upload cases from the set of unsupported type, empty file, file larger than 1 MB, corrupted image and non-square image are rejected without saving branding.
- **SC-003**: On tariffs without `ChatBranding`, the `Branding` tab remains visible, shows the informational banner and does not allow data to be changed via UI or direct POST.
- **SC-004**: After `Reset all` active chat state ChatWebApp returns to default logo/colors at the next page load without changing other template settings.
- **SC-005**: Desktop and mobile UI checks confirm that header logo 50x50 px, title, transcript, message form andDisabled banner does not overlap, and foreground/border colors remain readable for dark, light and saturated custombackgrounds plus reset/default states.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore` and `dotnet build ChatWebApp/ChatWebApp.csproj --no-restore`; if ZZXPH2ZZ/DACPAC/full solution is involved, use Visual Studio MSBuild with SSDT (Z`MSBuild.exe Portal.sln /restore:false`) rather than `dotnet build Portal.sln`.
- **Backend checks**: add `Portal.Tests` coverage for branding service/controller authorization, capability disabled direct POSTrejection, logo type/content/1 MB size/dimension validation, color validation, automatic readable foreground/border selection, individualclear behavior, reset behavior, Database schema inclusion/constraints and ChatWebApp branding resolution/fallback.
- **UI checks**: add `Portal.UiTests/FB-065-chat-branding.cs` with `UiBrowserLauncher`; check `Chat Templates -> Edit -> Branding` for Business enabled state, Free/Pro disabled banner,invalid logo errors, individual clear actions, save/reset confirmation, Portal no-overlap, ChatWebApp active chat customlogo/colors with readable foreground/borders on desktop and mobile, and default branding on password gate/unavailable states. Use it.`UILib/tabs.html`, `UILib/form_basic.html`, `UILib/buttons.html` and existing `_WebhooksTab` as reference.
- **Launching UI tests**: check `GET http://localhost:64921/Chats`; if Portal is not running, pick up Portal and ChatWebApp via `docker compose -f Util/docker-compose.yml up --build -d`,wait for `/Chats`, run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FB_065_chat_branding`, then stop the compose stack if it was raised for the test only. AllPlaywright tests should use `Portal.UiTests/UiBrowserLauncher.cs`.
- **Testing `.env.example`**: not applicable if the implementation uses the existing storage/runtime configuration; if a new storage env variable is added, update the `.env.example` canonical name, required/non-secret status and safe placeholder.
- **Database checks**: `Database.sqlproj` includes, SSDT build/schema compare plan for new branding table, no environment-specific SQL security bindings, post-sync constraints/indexes and default behavior for templates without rows.
- **Feature Backlog closeout**: After successful checks, update `docs/Feature-Backlog.md` item `FB-065` to `[x]` and enable itchange to final commit; if item remains `[ ]`, specify blocker and do not call feature completed.

## Assumptions

- `ChatBranding` remains paid capability: Free and Pro disabled, Business enabled by existing DB seed, with DB-backed overrides allowed by current plan capability model.
- Branding scope per chat template, not account-wide; one owner can configure different branding for different templates.
- Default branding is the current Product.Name logo/colors already used by ChatWebApp.
- Accepted color input format is `#RRGGBB`; alpha, gradients, images and custom text colors are outside this feature.
- ChatWebApp derives readable text and border colors from selected backgrounds; Portal does not expose separate foreground color controls in this feature.
- Logo upload limit is 1 MB for PNG/JPEG/GIF files and must be enforced server-side before metadata/settings are saved.
