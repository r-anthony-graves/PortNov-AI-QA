# Research: Chat investments

## Decision: Private filesystem storage for binary files

**Rationale**: MVP does not require an external storage service, and Portal and ChatWebApp already run in the same Solution/compose- context and can use a common mounted/local root. The database stores only metadata and object key/path, which keeps MS SQL as a source of business data without inflating tables with binary payload.

**Alternatives considered**:
- MS SQL `varbinary(max)`: Simpler transactional, but quickly increases the size of the database and complicates backup/restore for files.
- Azure Blob/S3-compatible storage: better for production scale, but adds external integration, secrets and operational surface not required for MVP.

## Decision: `CHAT_ATTACHMENTS_STORAGE_ROOT` as bootstrap non-secret config

**Rationale**: The path to private storage is needed before reading the business settings from the database and depends on the environment/compose volume. This is bootstrap runtime config, not business setting. The value should be in `.env.example` as a safe placeholder without secrets.

**Alternatives considered**:
- Hardcoded Path: Violates Portability and Constitution.
- RuntimeSetting in the database: inconvenient to connect the database and does not solve the file-system mount path for different environments.

## Decision: Metadata in `ChatSessionAttachments`

**Rationale**: A separate table from FK to `ChatSessions` allows owner-only queries, list/download actions, session indexing and lifecycle `Available/Rejected/DeletedPlaceholder/Failed`. `ChatMessages.MetadataJson` remains for messages and is not mixed with file metadata.

**Alternatives considered**:
- Store attachment rows in `ChatMessages.MetadataJson`: easier UI-wise, but poorly validated, more difficult owner/list queries and schema checks.
- Add file columns to `ChatMessages`: mixes different entities and complicates future multi-attachment/message behavior.

## Decision: Tariff access via `PlanCapabilities.Attachments`, size via DB-backed limit

**Rationale**: `QuotaKeys.Attachments` and `PlanCapabilities` already exist; current Free/Basic/Gold plans receive enabled capability. The maximum size should be business-managed in DB according to BRD/constitution, preferably through the existing ZZXPH2ZZ/ZZXPH3ZZ pattern.

**Alternatives considered**:
- Hardcoded size in code: Violates business settings rule.
- New JSON config: violates the "limits in MS SQL" rule.

## Decision: Allowlist validation by extension and server-observed content type

**Rationale: browser-provided MIME may be incomplete or erroneous, and extension alone is not enough. MVP allowlist: PDF, JPEG, PNG, DOC, DOCX, HEIC. The server saves normalized content type and rejects empty/executable/unknown files.

**Alternatives considered**:
- Check only `ContentType`: the risk of bypassing the wrong MIME.
- Check magic bytes for all formats: better, but DOCX/HEIC requires a neat parser-level approach; you can add later as hardening.

## Decision: File picker without camera capture

**Rationale**: the owner has confirmed "leave as is"; the current specification guarantees the gallery/files via file picker, but does not make `capture` mandatory acceptance criteria. Mobile browsers may offer the camera themselves, but this is not considered mandatory.

**Alternatives considered**:
- Add ZZXPH0ZZ/direct camera flow: higher UX-value, but different behavior iOS/Android and additional acceptance surface.

## Decision: Owner-only access through `ChatSession.OwnerUserId`

**Rationale**: `ChatSessions` already contains `OwnerUserId`; Portal list/download actions must filter by current Identity user and session id, and direct id access of another owner returns forbidden/not found without file disclosure.

**Alternatives considered**:
- Role-only access: Not enough for tenant/user isolation.
- Public signed URLs: Out of scope and increases the risk of guessed/leaked links.

## Decision: Schema via Database project + EF model

**Rationale: Constitution prohibits EF migrations and ad-hoc schema edits. Add `Database/dbo/Tables/ChatSessionAttachments.sql`, add it to `Database.sqlproj`, then add EF entity/DbSet/mapping..

**Alternatives considered**:
- EF migration: Prohibited by the project.
- Runtime CREATE TABLE in app/tests as source of truth: only as a local UI-test helper, not as production schema workflow.
