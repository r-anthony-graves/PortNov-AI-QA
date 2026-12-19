# Research: Dashboard sessions

> **UPDATED BY FB-028 (2026-05-13)**: Portal Sessions collected fields now use simple `ChatSessionStructuredDataState`; historical `ChatSessionFieldValues` references are obsolete and must not be used for new dashboard work.
## Decision: Separate page of the `/ChatSessions` list

**Rationale**: The sessions list is a stand-alone working context, not part of the chat template editing. A separate page reduces the overload of the existing editor UI, gives a clear entry point from the sidebar and leaves room for future FB-011, ZZXPH1ZZ/ZZXPH2ZZ and FB-036 actions without reworking the navigation.

**Alternatives considered**:
- Tab inside `Chats` editor: Comfortable for a single template, but doesn’t work well as a global list of all active user sessions.
- Inline block on the links/templates page: overloads the existing workflow chat settings.
- Modal/drawer transcript preview from the list: speeds up cursory browsing, but adds density controls and complicates mobile layout for MVP.

## Decision: Detail view as a separate route page

**Rationale**: transcript, fields and attachments require readable vertical space. A single page better retains scroll, breadcrumbs, browser back, and mobile behavior than drawer/modal.

**Alternatives considered**:
- Deployable rows of the table: fast, but transcript makes the table heavy and breaks the scan.
- Right-side drawer: modern but increases the risk of overlap and is inconvenient on mobile without a separate route state.

## Decision: Minimum visible filters

**Rationale**: The combined UI-status, chat template and date range are sufficient for an MVP. UI-status is built from `ChatSessionStatus` + `AiState`, so that the user can see understandable Active, Completed, Blocked, Abandoned, Needs attention without technical crushing. These filters cover the main search without overloading the query builder page, saved views, transcript search, or multiple secondary controls.

**Alternatives considered**:
- Advanced filters panel: useful later, but contradicts the current goal of not overloading the UI.
- Global topbar search: changes the common navigation/search contract and requires separate approval.

## Decision: Anonymous session label on the list

**Rationale**: The current MVP does not yet have a robust personalized client context, and extracting a client name from transcript or collected fields increases PII risk and is unstable for tests. The list uses `Session #<short-id>` along with template/link and timestamps.

**Alternatives considered**:
- Client label from future context: refers to `FB-023` and is not yet a reliable source.
- Do not show a session label: reduces the scanability of the list for several sessions of the same template.

## Decision: Owner-only access via `ChatSession.OwnerUserId`

**Rationale**: `ChatSessions` already stores `OwnerUserId`, and `ChatSessionAttachmentsController` applies the same owner-only approach. The list and detail should be filtered by the current Identity user id and return `NotFound` for other people's sessions.

**Alternatives considered**:
- Role-only access: does not provide user isolation.
- Join ownership only via template/link: Possibly as additional protection, but `OwnerUserId` is a direct and indexed dashboard key.

## Decision: New scheme not required

**Rationale**: after FB-028 `Database` contains `ChatSessions`, `ChatMessages`, `ChatSessionStructuredDataStates`, `ChatSessionAttachments`, `ChatSessionSummaries` and indices for session/message access. `ChatSessionFieldValues` is removed and should not be used for new dashboard features.

**Alternatives considered**:
- SQL view for dashboard rows: can speed up future reporting, but is premature for MVP and adds Database surface.
- Denormalized Dashboard Table: Not required without sophisticated analytics and real-time aggregation.

## Decision: Read-only transcript and compact collected fields

**Rationale**: FB-010 should provide data viewing, not dialogue management. Read-only transcript reduces the risk of random state-changing flows, and compact field summary helps the user evaluate completion without viewing all transcript.

**Alternatives considered**:
- Inline edit collected values: changes the legal/audit meaning of transcript and is not included in the backlog item.
- Manual operator controls: refers to FB-011.
