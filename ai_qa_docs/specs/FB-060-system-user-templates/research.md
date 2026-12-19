# Research: FB-060 System Templates and User Templates for System Prompt

## Decision: User templates are stored in a separate owner-scoped table

**Rationale**: The existing `dbo.SystemPromptTemplates` is a global read-only/system-managed catalog from FB-059. Addition of owner fields and userCRUD in the same table would mix different life cycles and access rules. A separate `dbo.UserPromptTemplates` is clearer for authorization.soft delete, owner-scoped uniqueness and future cleanup.

**Alternatives considered**:
- Expand `SystemPromptTemplates` with ZZXPH1ZZ/ZZXPH2ZZ fields: rejected due to mixing of system catalog and user-authored data.
- Store user templates inside `ChatTemplates`: Rejected because user templates must be account-level and reusable across create/edit screens.

## Decision: Delete is executed as soft delete via `DeletedUtc`

**Rationale: Clear chose soft delete. This protects user-authored prompt text from irreversible loss, allows safe audit/recovery and does not change saved `ChatTemplate.SystemPrompt`.

**Alternatives considered**:
- Hard delete: Simpler physically, but increases the risk of losing user-generated content.
- `IsActive=false` only: does not distinguish disabled/inactive from user-requested delete as explicitly as `DeletedUtc`.

## Decision: Active non-deleted owner/name unique index

**Rationale**: Users should understand the list by unique names within their account, but differentUsers can use the same names. Filtered unique index on `(OwnerUserId, Name)` where active and `DeletedUtc IS NULL` enforcethis at DB level and supports duplicate validation.

**Alternatives considered**:
- Case-sensitive uniqueness only in app service: not reliable enough for concurrent requests.
- Global unique template names: rejected because names are personal.

## Decision: Service layer plus small authenticated JSON endpoints

**Rationale**: `Save current prompt`, list refresh, load body and delete are local interactions inside the existing editor. JSON endpoints keep the user on the page, avoid losing unsaved `System Prompt`, and still allow antiforgery/server validation for state-changing actions.

**Alternatives considered**:
- Full page POST/redirect for every user template action: risk of losing unsaved editor state and awkward tab restoration.
- Client-only persistence: violates DB-backed business/user data requirements and owner scoping.

## Decision: Load user template fetches the selected body by id before replacement

**Rationale**: unlike system presets, user templates can be deleted in another browser tab. Fetching by id at load time gives a recoverable stale/missing error before replacement and keeps owner checks server-side.

**Alternatives considered**:
- Embed all user template bodies in the page and never refetch: simpler, but stale delete handling becomes weak.
- Store selected template id on `ChatTemplate`: rejected by spec because runtime source of truth remains saved `SystemPrompt`.

## Decision: UI remains inside existing Template tab

**Rationale**: spec and Portal UI Conventions favor keeping related functionality in the current context. Existing `Chat Templates -> Template` tab already owns prompt authoring; adding a separate page would add navigation cost and require additional owner agreement.

**Alternatives considered**:
- Separate `User Templates` management page: explicitly outside scope.
- New tab in Chat Templates editor: more structure than needed for a small personal list and actions.

## Decision: Use existing Portal confirmation and notification APIs

**Rationale**: `docs/Portal-UI-Conventions.md` requires shared confirmation dialog for replacement/delete and notification stack for operation result messages. Existing `window.Portal.confirm` and `window.Portal.notify` keep behavior consistent.

**Alternatives considered**:
- Native `confirm`/`alert`: prohibited by conventions.
- New modal/dialog dependency: unnecessary and violates no-new-frontend-pipeline constraint.

## Decision: Database verification requires SSDT MSBuild for DB/full solution

**Rationale**: feature adds an application schema object, so `Database.sqlproj` must remain source of truth. The constitution states `dotnet build Portal.sln` is not valid for `.sqlproj`; use Visual Studio MSBuild with SSDT for DB/full solution validation.

**Alternatives considered**:
- EF migrations: prohibited.
- Ad-hoc SQL only in UI tests: useful as test setup fallback, but not source of truth.
