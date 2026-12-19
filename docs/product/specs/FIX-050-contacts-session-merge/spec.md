# Fix specification: Contacts session merge

**Feature Branch**: `FIX-050-contacts-session-merge`  
**Created.**: 2026-06-26  
**Status**: Draft  
**Input description**: "Contacts headers should be English; contact data collected in one session is displayed as separate contacts, and provided name is missing."

## Purpose and boundaries

- **Purpose of the user script**: The owner of Portal sees a single contact for a single client / session, where the name, phone, email and address are collected from the dialogue and displayed in one line of Contacts.
- **Outside the region**: New database scheme, change of public ChatWebApp UI, new frontend pipeline, manual editing of contacts, change of dedupe rules between different sessions except safe session aggregation.
- **User roles affected**: Authorized owner of the Portal account.
- **BRD compliance**: `docs/Product.Name-BRD.md`, CRM/contact visibility for collected client data.
- **backlog correspondence**: `docs/Feature-Backlog.md`, `FB-057: Contacts`.
- **Backlog closeout**: Not applicable to bugfix.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md`, `FIX-050`.
- **Git workflow**: Dedicated branch `FIX-050-contacts-session-merge` is created prior to changing Bug Backlog/spec/tests/production- code; final commit is mandatory.
- **MVP/US market/out-of-scope check**: The fix supports the already completed MVP Contacts flow; headers must be English for US-facing Portal UI consistency.

## Current defect

- **Observable behavior**: After one chat flow Contacts shows two lines: one for email and one for phone.given in the dialog, not displayed in the contact row; table headers 'Name', 'Contacts (all found)', 'Update'remain Russians.
- **Expected behaviour**: Contact data collected during one session is aggregated into one contact row with English headers `Name`, `Contacts`, `Updated`.
- **Reproducibility**: always if phone/email/name appears in different client turns or a part of the fields is saved in runtime state/draft, rather than in one raw message.
- **Influence on the user/business**: Contacts become fragmented and lose the customer name, making the section unusable as a contact reference.
- **Probable area of failure**: `ContactExtractionService` analyzes only the current client message; `ContactMergeService` will only match on phone/email, but does not use existing contact linked to the same session for incremental enrichment.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-050-contacts-session-merge.cs`, filter `FullyQualifiedName~FIX_050_contacts_session_merge`, expected failure on split contact rows and Russian headers.

## UI, navigation and coordination

- **Pages affected**: `Portal/Views/Contacts/Index.cshtml`.
- **Shapes affected**: Nope.
- **Affected tables/lists**: Contacts table headers.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: Owner explicitly requested English headers.
- **Selected and agreed decision**: Replace the headers with English, retaining the current INSPINIA table layout.
- **UILib reference examples**: `UILib/table_basic.html` for `table table-striped` and `table-responsive`.
- **Component style**: existing `_Layout`, ibox, Bootstrap table, Font Awesome buttons retained.
- **Portal UI Conventions**: confirmation dialog and notifications unchanged; table remains responsive.

## User scenarios and verification

### User History 1 - English Contacts table headers (Priority: P1)

The owner opens Contacts and sees headers in English.

**Independent verification**: UI test opens `/Contacts` with seeded contact and asserts headers `Name`, `Contacts`, `Updated`, `Sessions`, `Delete`.

**Acceptance scenarios**:

1. **Dano.** contacts list with at least one contact, ** when** user opens `/Contacts`, ** then** table headers are in English.

### User history 2 - Session contact aggregation (Priority: P1)

The owner goes through a chat flow, where the name, phone and email are collected in different turns, and sees one contact row.

**Independent verification**: backend regression processes sequential messages/state for one session and asserts one contact with name, phone and email.

**Acceptance scenarios**:

1. **Dano.** one owner/session and separate client messages for name, phone and email, ** when** contact extraction runs after each turn, **then** database contains one contact linked to the session.
2. **Dano.** phone-only contact already linked to a session, ** when** the same session later provides email/name, **The existing linked contact is enriched instead of creating a separate contact.

### Border cases

- Contacts from different owner accounts must never merge.
- Existing phone/email dedupe remains authoritative across sessions for the same owner.
- A session without phone/email still must not create a contact.

## Requirements

### Functional requirements

- **FR-001**: Contacts table headers MUST be English: `Name`, `Contacts`, `Updated`, `Sessions`, `Delete`.
- **FR-002**: Contact extraction MUST enrich an existing contact already linked to the same owner/session when a later message adds phone/email/name/address.
- **FR-003**: If multiple contacts are already linked to the same owner/session due to pre-fix behavior, the next extraction with a phone/email key MUST merge them into one survivor without deleting the session.
- **FR-004**: Name from accumulated session state or appointment draft MUST be used when raw current message does not include the name.

### Authorization and security

- **AUTH-001**: Contacts remain accessible only to authenticated owner account.
- **AUTH-002**: Delete POST/CSRF behavior is unchanged.
- **AUTH-003**: No Identity user mutation.

### Data and models

- **Substances**: existing `Contact`, `ContactValue`, `ContactSession`.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: MS SQL via existing EF Core models.
- **Business settings/tariffs/limits**: Nope.
- **File configuration**: Nope.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: Existing split rows can be healed on next extraction for the same session.
- **Risks of deleting/changing existing data**: merge removes duplicate contact aggregate rows only when owner/session/key match under existing contact merge rules.
- **Remote target database for sync**: No need.
- **Checking plan after schema sync**: It doesn't apply.

## Observations and errors

- **Logated events**: existing contact extraction/merge logs remain PII-bounded by ids/counts/status.
- **Runtime service debug panel**: not used.
- **User errors**: unchanged shared notifications.
- **Developer/operational errors**: failed contact side-effect remains warning and does not block chat.

## Criteria for success

- **SC-001**: UI regression passes with English headers.
- **SC-002**: Backend regression proves one session with name/phone/email across turns produces one contact row.
- **SC-003**: Existing FB-057 contact tests remain passing.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore`.
- **Backend checks**: `dotnet test Portal.Tests/Portal.Tests.csproj --no-build --filter "FIX050"|FB057_Contact"`.
- **UI checks**: `Portal.UiTests/FIX-050-contacts-session-merge.cs`; adjacent `FB057` UI regression if runtime is available.
- **Pre-fix UI Verification for Bugfix**: run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_050_contacts_session_merge` before production fix.
- **Post-fix UI Verification for Bugfix**: rerun the same filter after production fix.
- **Git branch/commit for bugfix**: commit only FIX-050 files on `FIX-050-contacts-session-merge`.
- **Launching UI tests**: follow `AGENTS.md` readiness flow for `http://localhost:64921/Chats`; use `UiBrowserLauncher`.
- **Testing `.env.example`**: It doesn't apply.
- **Database checks**: no schema changes; verify no Database files staged for FIX-050.

## Assumptions

- Runtime state/draft contains client name/phone/email when the LLM or calendar flow has already extracted those values.
- Session-level aggregation is owner-scoped and should not merge contacts across accounts.
