# Research: FB-057 Contacts

## Decision: Invoke contact extraction after each accepted client message

**Rationale**: The clarified requirement says extraction is incremental after each client message. `ChatOrchestrationService.StreamReplyAsync` already persists accepted client messages and then runs side effects such as structured data and appointment updates. Adding a best-effort contact extraction call in that same area keeps the feature tied to the current session and avoids waiting for completion/abandoned states.

**Alternatives considered**:

- Completion-only extraction: simpler scheduling, but violates the clarified incremental behavior.
- Background scanner/queue: operationally heavier and conflicts with the current modular monolith/no new distributed component constraint.
- Portal page-time extraction: makes list load unpredictable and duplicates write logic in read paths.

## Decision: Use a dedicated platform-managed contact extraction service

**Rationale**: Contacts must be extracted even when the chat template does not mention these fields in `Extraction rules`, and extraction must not modify clean business JSON. A dedicated `IContactExtractionService` can inspect the latest client message plus bounded session context, normalize key values, and upsert owner-scoped contacts without changing `StructuredDataState.BusinessDataJson`.

**Alternatives considered**:

- Reuse `StructuredDataState.BusinessDataJson`: misses chats whose prompt did not request contact fields and can pollute user-authored business JSON.
- Add mandatory contact fields to every prompt: changes to chat behavior and violates the "on top of the current dialogue" requirement.
- Deterministic regex-only extraction: good for email/phone but weak for full name/address association.

## Decision: Keep extraction best-effort and non-blocking for chat replies

**Rationale**: Contact extraction is an owner-facing convenience and must not break the end-client chat flow. Failures should log safe metadata and skip contact update for that turn. This matches existing safe-failure patterns around structured extraction and appointment draft updates.

**Alternatives considered**:

- Fail the chat turn if contact extraction fails: too much blast radius for a secondary feature.
- Retry inside the user turn until extraction succeeds: increases latency and can block AI response.

## Decision: Dedupe only by owner-scoped normalized email/phone values

**Rationale**: The spec explicitly limits dedupe keys to phone and email and only within the current account. Storing normalized key values in `ContactValues` with owner-scoped unique indexes gives stable matching and prevents cross-account disclosure. If a new extraction matches two contacts through different keys, merge them inside the same owner boundary.

**Alternatives considered**:

- Dedupe by name/address: rejected by spec and too prone to false positives.
- Global dedupe by phone/email: rejected by owner-scope requirement and privacy risk.
- No merge when phone/email match different contacts: leaves duplicates and weakens the user story.

## Decision: Normalize phones internally without a new package

**Rationale**: MVP targets the US market. A scoped normalizer can produce E.164 when possible: preserve already plus-prefixed 7-15 digit numbers, convert US 10 digits to `+1`, convert 11 digits starting with `1` to `+`, and preserve original display value. This satisfies the clarified E.164/US-default contract without adding a NuGet dependency.

**Alternatives considered**:

- Add libphonenumber package: more complete, but adds dependency/package-management risk for a narrow MVP need.
- Digits-only dedupe: simpler, but less canonical and conflicts with E.164 clarification.
- Do not dedupe non-US phones: acceptable fallback for unnormalizable values, but not sufficient as the main rule.

## Decision: Store address as full free-text value

**Rationale**: The spec requires "address" and no manual address form, validation or country-specific structure.Free-text storage keeps extraction faithful to the transcript and UI simple. Structured parsing can be added later ifcampaigns/CRM requires it.

**Alternatives considered**:

- Street/city/state/ZIP/country columns: overfits US addresses and adds parsing/validation scope.
- Raw plus structured optional fields: unnecessary for MVP and increases schema/UI complexity.

## Decision: Use server-side transactional delete audit snapshot, not SQL trigger by default

**Rationale**: The user allowed a trigger but did not require it. A `ContactDeletionService` can load the contact, values and session links under owner validation, write a `DeletedContacts` snapshot, delete the contact aggregate and commit in one transaction. This is easier to test with EF/in-memory or SQL-backed tests, easier to reason about, and avoids hidden trigger behavior. The Database project still owns the `DeletedContacts` table.

**Alternatives considered**:

- SQL trigger on `Contacts`: guarantees DB-level capture but makes application tests and owner/user metadata harder and hides business behavior.
- Soft-delete Contacts: contradicts the clarified no suppression/tombstone behavior and complicates Contacts queries.
- No audit table: rejected by owner clarification.

## Decision: `DeletedContacts` is internal audit only

**Rationale**: Deleted contact snapshots contain PII. The clarified MVP excludes owner-facing UI, search, restore and export, reducing privacy exposure and keeping scope limited to active Contacts and session references.

**Alternatives considered**:

- Owner-visible deleted history: useful later but creates a new PII surface.
- Restore flow: materially expands UX, dedupe and audit semantics.

## Decision: Extend existing Chat Sessions list with `ContactId` filter

**Rationale**: The user asked the Sessions button to redirect to the sessions section with a corresponding filter. Adding `ContactId` to `ChatSessionDashboardFilterViewModel` and joining through `ContactSessions` preserves the existing `GET /ChatSessions` route, pagination, empty states and owner checks.

**Alternatives considered**:

- New `/Contacts/{id}/Sessions` page: duplicates Sessions list behavior and navigation.
- Modal/drawer in Contacts: not requested and would require a new UI decision.

## Decision: Contacts UI uses existing Portal table/action patterns

**Rationale**: The spec records `UILib/table_data_tables.html`, `UILib/contacts.html`, `UILib/contacts_2.html`, `UILib/sweetalert.html`, `UILib/notifications.html` and `UILib/toast_notifications.html`. Portal implementation should adapt these into existing `_Layout`, `_Navigation`, `ibox`, Bootstrap table, Font Awesome buttons, shared confirmation dialog and notification stack.

**Alternatives considered**:

- Card/grid contact layout: less dense and not aligned with requested table columns.
- DataTables plugin: demo page includes extra plugin dependencies; Portal should avoid new frontend dependencies unless separately agreed.
