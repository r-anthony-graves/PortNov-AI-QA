# FIX-055: Client notification template save redirects to 404

**Created**: 2026-07-04
**Status**: Complete
**Input**: Owner report: "Save is not working - This localhost page can't be found... `/Chats/Edit/db71568b-c071-4527-b99a-6b1653c06016?tab=client-templates` HTTP ERROR 404"

## User Scenarios & Testing

### User Story 1 - Save existing email notification template (Priority: P1)

As a Portal user editing a saved Chat Template, I can open an existing email client notification template in the Notifications tab, change it, save it, and return to the same Chat Template edit page.

**Why this priority**: The current flow loses the user on a 404 after save, blocking notification template editing.

**Independent Test**: Seed a Chat Template with an email client notification template, open `/Chats/Edit/{chatTemplateId}?tab=client-templates`, save the modal, and verify the final URL still contains `{chatTemplateId}` rather than `{clientNotificationTemplateId}`.

**Acceptance Scenarios**:

1. **Given** a saved Chat Template with an email client notification template, **When** the template is edited and saved from the Notifications tab, **Then** the user lands on `/Chats/Edit/{chatTemplateId}?tab=client-templates` and sees the saved changes.
2. **Given** the same setup, **When** the edit form contains hidden model fields, **Then** route parameters for the Chat Template and client notification template ids are taken from the route and cannot be replaced by form fields.

### User Story 2 - Preserve adjacent notification actions (Priority: P2)

As a Portal user, I can still create, delete, and set default client notification templates after the routing fix.

**Why this priority**: The fix touches the same controller action group and must not regress adjacent actions.

**Independent Test**: Existing FB-014/FIX UI coverage for client notification templates remains passing or compile-covered.

## Requirements

### Functional Requirements

- **FR-001**: Updating a client notification template must redirect using the owning Chat Template id.
- **FR-002**: The update action must bind Chat Template id and client notification template id from route values, not from posted form fields.
- **FR-003**: The update action must continue to pass the posted body, subject, name, transport, enabled/default flags, and trigger values to the service.
- **FR-004**: Create, delete, and set-default notification actions must keep their existing redirects and behavior.
- **FR-005**: The fix must include a regression UI test under `Portal.UiTests` that fails on the reported redirect bug.

### Key Entities

- **ChatTemplate**: Parent template edited at `/Chats/Edit/{id}`.
- **LinkMessageTemplate**: Client notification template edited in the Notifications tab.

## Success Criteria

- **SC-001**: Saving an existing email notification template returns HTTP 200 on the owning Chat Template edit page.
- **SC-002**: The browser URL after save contains the Chat Template id and does not contain the client notification template id as the edit route id.
- **SC-003**: The saved template change is visible after redirect.

## Scope

In scope: client notification template POST route binding and redirect behavior.

Out of scope: WYSIWYG editor behavior, notification layout redesign, email rendering changes, Database schema changes.
