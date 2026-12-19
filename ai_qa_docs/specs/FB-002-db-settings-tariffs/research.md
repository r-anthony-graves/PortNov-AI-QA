# Research: Settings, tariffs and limits in the database

## Decision: Normalize tariffs, limits and capabilities

**Rationale**: Free/Basic/Gold have a stable set of plan-level limits and feature capabilities that will be used by different features: quota enforcement, link generation, attachments, campaigns, SMS/export/webhook availability. The standardized model with `Plan`, `PlanLimit` and `PlanCapability` gives verifiable keys, prevents duplication and does not require changing the code when updating values.

**Alternatives considered**:

- One JSON blob per tariff: Rejected because it violates testability constraints, complicates schema compare, and weakens SQL validation.
- Hardcoded enum/const in C#: Rejected because the BRD and the Constitution require database-backed business settings.
- Separate table for each limit: Rejected as redundant for MVPs and poorly scalable when new limits are added.

## Decision: Place business settings FB-002 in the `dbo` scheme

**Rationale**: The project owner specified that `chat` should only store information directly related to chat messages/sessions. Tariffs, limits, link generation rules, provider settings and runtime settings are common business settings of the platform and are therefore placed in `dbo`.

**Alternatives considered**:

- `chat` schema for all settings: rejected because it mixes chat message/session data with platform business settings.
- Separate `settings` scheme: Rejected because the owner explicitly selected `dbo` for this data.
- Split ZZXPH0ZZ/ZZXPH1ZZ by settings type: Rejected so as not to create ownership ambiguity and future task routing.

## Decision: Store provider/runtime settings as typed key/value records with scope

**Rationale**: SMS, email, AI and Logstash/ELK have different parameters, but the general rules are key, scope, value type, active status, validation and secret boundary. The key/value model provides flexibility for provider settings without creating a new table for each provider.

**Alternatives considered**:

- Provider-specific tables for each service: delayed until complex provider-specific data is available; for FB-002, this is premature.
- YAML/JSON/static config: rejected by the Constitution and BRD 5.0.
- Keep secrets directly in settings: rejected by security boundary; only secret references are allowed.

## Decision: The database stores secret references, not plaintext secrets

**Rationale**: Provider settings often require API keys, tokens, and passwords. FB-002 should prepare metadata and secrets references, but not introduce unsafe credentials storage in a shared database or repository.

**Alternatives considered**:

- Plaintext secrets in MS SQL: Rejected due to risk of leakage and violation of the Constitution.
- Encrypted secrets in DB in FB-002: Delayed because it requires a separate secret management solution, key rotation and operational policies.
- Environment variables only: Rejected for business-managed provider/runtime settings, but allowed as bootstrap/secret source.

## Decision: Seed/reference data managed through Database project

**Rationale**: Free/Basic/Gold and baseline settings are part of the business foundation. They must be reproduced in the local and remote database through the `Database` project and checked after schema sync.

**Alternatives considered**:

- EF migrations/HasData: Rejected because EF migrations are prohibited.
- Manual ad-hoc SQL on server: Rejected because schema and reference data must be tracked.
- Runtime auto-seeding when starting an application: permissible only as an explicitly agreed bootstrap pattern, but Database project workflow is preferred for FB-002.

## Decision: Runtime reading goes through read service with validation and serilog

**Rationale**: Settings will be critical for limits, links, provider behavior, and observability. Read service must detect missing/duplicate/invalid values and log any diagnosable errors without any secrets. Mandatory baseline settings give configuration error, and missing or inactive optional provider settings are treated as disabled capability so that an unconnected provider does not block MVP.

**Alternatives considered**:

- Direct ad-hoc queries from each feature module: Rejected due to the risk of duplicate rules and different error handling.
- Static in-memory constants: Rejected as hardcoded business rules.
- Aggressive cache without invalidation in FB-002: not required for an MVP foundation; you can start with a simple read-through pattern and add cache later if necessary.

## Decision: Lifecycle limited to `IsActive` and timestamps

**Rationale**: For an MVP foundation, soft deactivation and audit-friendly timestamps are sufficient. Future scheduling, effective date ranges and separate history tables increase schema/task complexity, but are not required for the first database-backed setting source.

**Alternatives considered**:

- ZZXPH0ZZ/ZZXPH1ZZ: Rejected until a realistic scenario for future tariff changes emerges.
- Full history tables: Rejected as a premature version of MVP settings.
- Physical deletion of old values: rejected because worse for diagnosis and schema/data safety.

## Decision: Baseline values for system limits and random links

**Rationale**: Specific baseline values reduce the risk of different interpretations in task generation and implementation. System limits: `MaxAttachmentSizeMb=10`, `MaxMessagesPerSession=100`, `MaxValidationRetryAttempts=3`. Random link baseline: `SlugLength=10`, `AllowedCharacters=A-Z a-z 0-9`, `MaxUniquenessAttempts=5`.

**Alternatives considered**:

- Higher limits: Deferred to real load and tariff policy.
- Do not see baseline values: Rejected because runtime foundation must be verifiable immediately after schema sync.
- Long random links: Delayed because MVP needs user-friendly URLs with sufficient entropy for early operation.

## Decision: Schema Sync Requires Manual Target DB Confirmation

**Rationale**: FB-002 adds new tables/reference data, so before sync you need to confirm the target database, check diff and make sure that there are no drop/alter operations with loss of existing data.

**Alternatives considered**:

- Automatically apply diff to any configured DB: Rejected as risky.
- Do not plan a remote database before implementation: rejected by the constitution; spec/plan must explicitly describe sync checks.
