# Research: FB-014 Sending Links to Customers

## Decision: Email delivery uses SMTP-backed provider abstraction

**Rationale**: Clarification selected SMTP for MVP. This gives real email delivery without choosing a vendor API provider now, while keeping `ILinkDeliveryProvider`/email provider contracts replaceable for future SendGrid/Mailgun/API provider work.

**Alternatives considered**: API email provider in FB-014 rejected to avoid premature vendor choice; local/test-only delivery rejected because BRD requires real link sending.

## Decision: SMS delivery uses Twilio-backed provider abstraction

**Rationale**: BRD names Twilio as SMS provider on start, with logic abstracted for future providers. FB-014 should implement the real SMS path behind a provider interface and gate it through plan capability and provider settings.

**Alternatives considered**: SMS stub only rejected by clarification that real SMS delivery is in scope; generic SMS provider UI rejected as provider admin UI is out of scope.

## Decision: Local/test adapter is a first-class delivery mode

**Rationale**: Local and UI tests must not send external email/SMS. A local/test adapter can return provider-accepted semantics for deterministic tests while logging `local/test delivery adapter used` and keeping production behavior explicit.

**Alternatives considered**: Mock only in tests would not help manual local verification; silent fallback to no-op rejected by constitution because hidden runtime-only behavior is unsafe.

## Decision: Templates are database-backed user/system records

**Rationale**: BRD and constitution require business-managed templates/settings in MS SQL. A single table can represent user-owned templates and system fallback templates, with transport-specific constraints and default behavior.

**Alternatives considered**: YAML/static templates rejected by constitution; separate email/SMS tables rejected because shared lifecycle/default logic would be duplicated.

## Decision: Default template policy blocks deletion of current user default

**Rationale**: Clarification selected blocking deletion until another default is assigned. This avoids surprise automatic default switching and keeps send modal behavior predictable.

**Alternatives considered**: Auto-fallback on delete rejected by owner; automatically choosing newest template rejected as hidden behavior.

## Decision: Email HTML is sanitized on save and stored sanitized

**Rationale**: The management UI previews the same content that will be sent, and storing only sanitized HTML reduces XSS risk. Sanitization should use a safe allowlist for common email markup/attributes and remove scripts/event handlers.

**Alternatives considered**: Store raw and sanitize only preview rejected because send path could leak dangerous markup; plain-text-only email rejected because spec requires HTML email templates.

## Decision: Recipient is stored normalized, displayed masked, never logged raw

**Rationale**: Owner selected full normalized email/phone storage in `LinkSendAttempt` for history and diagnostics. UI should default to masked display, and Serilog must not write raw recipient values.

**Alternatives considered**: hash-only or masked-only storage rejected by owner; no recipient storage rejected because it weakens user-facing send history.

## Decision: Quota is checked before provider call and consumed after provider acceptance

**Rationale**: FB-014 must count sent messages in plan quota. Existing `IQuotaService` supports `CheckAsync` and `ConsumeAsync` for `QuotaKeys.MonthlyMessages`; provider-unavailable/validation failures before acceptance should not consume quota.

**Alternatives considered**: consume before provider rejected because failed provider attempts would spend quota; defer all quota work to provider callbacks rejected because delivery receipt lifecycle is out of scope.

## Decision: Provider settings use DB records plus bootstrap secret references

**Rationale**: `ProviderSettings` already stores provider keys/settings and supports `SecretReference`. Managed settings such as enabled flags, host/port/from sender references and transport limits belong in DB; actual SMTP/Twilio secrets must live in environment/user secrets/secret store with safe `.env.example` placeholders.

**Alternatives considered**: hardcoded credentials rejected by constitution and existing security policy; full provider settings in appsettings rejected because business settings must be DB-backed.

## Decision: UI remains Portal MVC/Razor with one new sidebar page

**Rationale**: Owner explicitly selected sidebar `Templates` and send modal from `Edit chat -> Links -> Actions`. Existing `Chats/Edit` tabs remain the link context, and `Templates` uses standard INSPINIA/Bootstrap tables/forms.

**Alternatives considered**: drawer/inline template editor, template tab under chat edit, bulk/campaign UI all rejected or out of scope.
