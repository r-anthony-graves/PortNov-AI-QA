# Specification of the feature: Correction of deleting the chat link

**Feature Branch**: `FIX-002-fix-chat-link-delete`
**Created.**: 2026-05-04  
**Status**: Draft  
**Input description**: “Fix the bug by removing a previously created chat link in Chat Template. When you try to delete a link, a `FK_ChatSessions_ChatLinks` error occurs if `ChatSessions` already has records with this `ChatLinkId`.

## Purpose and boundaries

- **Purpose of the user script**: the owner of the chat template can remove a previously created chat link from the list of links without the need tounhandled exception, even if chat sessions have already been created on this link; historical sessions remain available andConsistent.
- **Outside the region**: changing the link building model, adding new mailing actions, changing public chatUI, mass session deletion, session export/archivation, new tariff rules, new navigation or separate pagelink management.
- **User roles affected**: Authorized Portal user owning the chat template; end client affectedonly indirectly through the inaccessibility of the remote link for new discoveries; the administrator receives the diagnosable eventwithout a separate admin UI.
- **BRD compliance**: `docs/Product.Name-BRD.md`, Sections 5.2.2 "Reference and Access Settings", 6.2 US-006 "Configure Links", 6.3 US-009 "Open Chat by Link", 7 "Data Storage" in terms of saving session history.
- **backlog correspondence**: bugfix `FIX-002` associated with `docs/Feature-Backlog.md`, 'ZFB-006: Chat Link Management', as well as the already implemented `ChatSessions` client creation from ZZXPH4ZZ/ZZXPH5ZZ.
- **MVP/US market/out-of-scope check**: the fix is included in the MVP for the US market because link management is basicworking scenario. Out-of-scope BRD elements including team accounts, native mobile apps, formal SLANew distribution channels are not affected.

## Clarifications

### Session 2026-05-04

- Q: What does it mean to delete a chat link that already has sessions? A: Soft-delete: the link is hidden from the list and is not publicly available, sessions are saved.
- Q: Can identifier remote/soft-deleted links be reused? A: No, deleted/soft-deleted identifiers remain reserved forever.

## UI, navigation and coordination * (required for UI changes) *

- **Pages affected**: The existing Chat Template editing page, tab `Chat links`.
- **Shapes affected**: An existing POST form of chat link removal with antiforgery token and confirmation dialog.
- **Affected tables/lists**: an existing list of chat links in tab `Chat links`; once successfully deleted, the link no longer appears in the owner’s list of active/managed links.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: Bugfix retains the current UI removal pattern.
- **Selected and agreed decision**: use the existing delete button and the standard confirmation dialog;presence of related sessions operation performs soft-delete, hides the link from the list of managed links, makesThe public URL is inaccessible to new customers and does not remove historical sessions.
- **Component style**: keep the current `_Layout`, `_Navigation`, `_TopNavbar`, INSPINIA/Bootstrap `ibox`, reference table and Font Awesome icon `fa-trash`; no new UI components are added.
- **Portal UI Conventions**: Current destructive action must continue to use the common confirmation dialogZZXPH0ZZ/ZZXPH1ZZ; the result of the operation must be displayed through standard Portal notifications (`TempData["InfoMessage"]`, `TempData["WarningMessage"]` or`TempData["ErrorMessage"]`), not through page-width banner or native ZZXPH5ZZ/ZZXPH6ZZ.

## User scripts and check *(required)*

### User Story 1 - Delete used link without error (Priority: P1)

The authorized owner of the chat template opens tab `Chat links`, confirms the deletion of the link, which has already been createdchat sessions, and gets the normal result of the operation instead of the unhandled exception page.

**Why is this a priority?**: The current defect blocks basic link management and shows the user a technical database error.

**Independent verification**: create a chat link, open it so that `ChatSession` appears, then delete the link fromPortal and make sure that the user returns to the template page with a clear notification and the developer exception does notarises.

**Acceptance scenarios**:

1. **Dano.** The owner has a chat link with the associated `ChatSessions`, ** when** he confirms the removal of the link in tab `Chat links`,**The operation is terminated without an unhandled exception and the user sees an understandable notification of the result.
2. **Dano.** The link is deleted by the owner, ** when** the owner reopens tab `Chat links`, **then** this link does not appear in the list of links available for management.
3. **Dano.** The link is deleted by the owner, ** when** the end client tries to open the previous public URL, **then** the link does not start a new session and returns a secure public unavailability state.
4. **Dano.** The link has been removed via soft-delete, ** when** the owner or other user creates a new custom link with theThe same server base URL and identifier, **then** the system rejects identifier as occupied or reserved.

---

### User Story 2 - Preserve session history (Priority: P1)

The owner deletes the link, but previously created sessions, transcripts and collected data remain stored for future dashboard, analytics and audit.

**Why is this a priority?**: BRD requires you to store your chat history; removing a link should not result in loss of user data.

**Independent verification**: After deleting the link, verify that the associated `ChatSessions` remains in the database and retains communication with template/owner, and the existing session-dependent data is not deleted.

**Acceptance scenarios**:

1. **Dano.** The chat link has one or more `ChatSessions`, ** when ** the link is removed from template management, **then** existing sessions are not deleted.
2. **Dano.** The session has messages, field values or AI run history, ** when ** the linked link is removed from template management, **then** this data is stored according to existing storage rules.

---

### User Story 3 - Protection against removing someone else's link (Priority: P2)

The user cannot delete the link of someone else’s chat template through a direct POST URL, and the result does not disclose the presence of someone else’s link.

**Why is this a priority?**: The correction should not weaken existing ownership checks.

**Independent verification**: Attempting to delete another owner’s link returns an existing failure/access error without changing the link and associated sessions.

**Acceptance scenarios**:

1. **Dano.** The user does not own the chat template or chat link, ** when** he sends POST deletion, **then** linkand sessions do not change, and the user receives a secure message "not found" or equivalent opt-out without disclosureother people's data.

### Border cases

- Removing a link without linked sessions can continue to physically delete a record as long as it does not create a conflict with a single user result: the link disappears from the list and is not publicly available.
- A repeated attempt to delete an already deleted or unavailable link returns a managed “not found” result or an equivalent message without exception.
- Removing an inactive link with associated sessions is as safe as removing an active link with associated sessions.
- If saving a deletion result encounters a competing change, the user receives a recoverable error notification, and the exception is logged without PII and without secrets.
- Existing `ChatSessions.ChatLinkId` foreign key shall not lead to `DbUpdateException` on the user path.
- Remote/soft-deleted links remain reserved forever and cannot be reused for a new link so that old public URLs do not start to lead to a new chat.

## Requirements * (required)*

### Functional requirements

- **FR-001**: The system MUST allow the owner to perform the action of deleting the chat link from tab `Chat links` without unhandled exception if there are associated `ChatSessions`.
- **FR-002**: The system MUST perform soft-delete for chat link with associated `ChatSessions`, storing existing `ChatSessions` and dependent session data.
- **FR-003**: After removing the chat link from template management, the system MUST prevent the creation of new sessions on the previously public URL.
- **FR-004**: After successful removal of the chat link, the system MUST remove this link from the owner’s managed link list.
- **FR-005**: The system MUST return to the user an understandable notification of the deletion result instead of the developer exception page.
- **FR-006**: The system may physically delete links without associated sessions if the user result matches the soft-delete flow: the link disappears from the list and is not publicly available.
- **FR-007**: The system MUST handle the re-deletion, deletion of someone else’s link and removal of a missing link as managed business results without disclosing private data.
- **FR-008**: Public link resolution MUST consider a link removed from management to be unavailable to new end customers.
- **FR-009**: The system MUST cover the used link backend deletion scenario with a test that reproduces the presence of `ChatSessions` with `ChatLinkId`.
- **FR-010**: If the UI stream or notification-result changes, the system MUST add or update the Playwright UI test to remove the used link from tab `Chat links`.
- **FR-011**: The system MUST permanently reserve a pair of server base URL + identifier remote / soft-deleted link and reject the creation of a new link with the same identifier.

### Authorization and security

- **AUTH-001**: Only authenticated users via ASP.NET Core Identity can delete chat links.
- **AUTH-002**: POST remove chat link MUST require antiforgery validation and server-side ownership validation.
- **AUTH-003: The user can only delete the link associated with his or her own chat template; direct URLs must notDisclose other people's link identifiers, owner id, prompts, sessions or private settings.
- **AUTH-004**: Removing a link must not log end client PII, transcript content, password hash, session token hash, or secrets.

### Data and models

- **Substances**: `ChatLink`, `ChatSession`, related session entities for messages, field values and AI run history.
- **Changes to ApplicationDbContext/EF Core models**: soft-delete/archive-state must be supported for used chat links; direct cascading session deletion for link deletion is not allowed.
- **Source of business data**: Common MS SQL database via EF Core ZZXPH0Z.
- **Business settings/tariffs/limits**: They don't change.
- **File configuration**: It does not change; `.env.example` is not affected.

### Database and Database Project

- **Affected Database Project Objects**: `dbo.ChatLinks`, `dbo.ChatSessions`, constraint `FK_ChatSessions_ChatLinks`; add soft-delete/archive state for `ChatLinks` only through the `Database` project.
- **Expected schema diff**: add a soft-delete/archive-state feature for `dbo.ChatLinks` with secure default for existing records;`FK_ChatSessions_ChatLinks` retains historical connection and does not receive cascade delete on sessions; uniqueness/reservation pair server base URL +identifier should consider soft-deleted links as busy.
- **Transfer/backfill/cleanup of data**: Existing links must have an active/unremoved default state without data loss; historical sessions are not cleared.
- **Risks of deleting/changing existing data**: High risk of history loss in cascading session deletion; such a solution is not allowed for this bugfix without separate owner approval.
- **Remote target database for sync**: Use the same controlled remote target and schema compare/sync workflow as for previous Portal Database changes.
- **Checking plan after schema sync**: check the new soft-delete/archive column or equivalent state, default/backfill forexisting links, saving FK without cascade delete on sessions, inability to reuse deleted identifier andThe ability to delete the used link without FK conflict on the target schema.

## Observations and errors

- **Logated events**: successful deletion/archivation of chat link, attempt to delete someone else's or missing link,prevented by FK-conflict/use-case with existing sessions, persistence error when saved; logs contain `LinkId`, `TemplateId`, `UserId`, andcount/sessions but do not contain transcript, session token hash, password hash or PII of the end client.
- **User errors**: success/info notification on successful deletion; warning/error notification on unavailable link, someone else's link or recoverable persistence issue; developer exception page is not shown.
- **Developer/operational errors**: Unexpected `DbUpdateException`, concurrency conflicts and broken relationship assumptions are logged through Serilog with correlation context and no secrets.

## Success criteria * (required)*

### Measurable results

- **SC-001**: 100% of the owner’s attempts to delete the chat link with associated sessions end in a managed result with no unhandled exception.
- **SC-002**: 100% of previously created sessions and dependent session data are stored after the associated link is removed/hidden from template management.
- **SC-003**: Removed from the management of the link in 100% checks does not create new sessions when you open the previous public URL.
- **SC-004**: The user receives the deletion result and returns to the edit page/chat links tab in less than 3 seconds under normal local load.
- **SC-005**: 100% of attempts to delete someone else's or missing link do not alter data or disclose private information.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal.sln`.
- **Backend checks**: add/update tests in `Portal.Tests` for `ChatLinkService.DeleteAsync`: link without sessions, link with related sessions, alien owner, re-delete/missing link, public resolver behavior for remote link.
- **UI checks**: if the visible UI/result-flow changes, add/update the Playwright UI test to `Portal.UiTests`: create/find templatec link, provide session, delete link via confirmation dialog, check notification and noexception page.
- **Launching UI tests**: check `GET http://localhost:64921/Chats` before UI tests; if Portal is not running, raise the `docker compose -f Util/docker-compose.yml up --build -d` stack, wait`/Chats`, run `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter <filter>`, then stop the compose stack if it has been raised just for the test. If Docker/composeUnavailable, explicitly state that UI tests require a pre-launched application.
- **Testing `.env.example`**: not applicable; connection/integration is not added.
- **Database checks**: Check Database project diff for soft-delete/archive state, schema compare/sync and post-sync remove used link without FK conflict.

## Assumptions

- Existing chat sessions are historical data and should not be deleted when a link is removed from template management.
- Deleting the chat link in a custom UI means “remove the link from further use and management list” rather than “erase the entire session history.”
- For an MVP, it is acceptable that existing sessions continue to refer to a link identity or retain sufficient historical connection until this breaks FK and future dashboard.
- The fix uses a minimum schema change for the soft-delete/archive state because the user result requires you to hide the used link without removing the associated historical sessions.
