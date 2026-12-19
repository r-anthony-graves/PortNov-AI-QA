# Feature specification: ChatWebApp message scroll

**Feature Branch**: `FIX-004-chatwebapp-message-scroll`
**Created.**: 2026-05-11
**Status**: Draft
**Input description**: “In ChatWebApp, scroll should only be in the message area; header and composer remain visible; remove unnecessary edge indentations; message bubble like WhatsApp.”

## Purpose and boundaries

- **Purpose of the user script**: The user of a public chat on a mobile device should read long correspondence without losing the header and input field.
- **Outside the region**: Change backend orchestration, auth, Portal admin UI, database schemes, routes, and business message logic.
- **User roles affected**: Public user of ChatWebApp.
- **BRD compliance**: `docs/Product.Name-BRD.md`, client public chat flow and mobile-first intake.
- **backlog correspondence**: `docs/Feature-Backlog.md`, `ZFB-007: Basic ChatWebApp client'.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md`, item `FIX-004`, draft status, associated with `FB-007`.
- **MVP/US market/out-of-scope check**: The fix is included in the MVP because public mobile chat is the primary intake surface.

## Current defect

- **Observable behavior**: With a large number of messages, the entire page grows, page-level scroll appears, header and composer can leave viewport.
- **Expected behaviour**: Header and composer remain on the screen; only `.chat-transcript` scrolls.
- **Reproducibility**: Always with a long transcript or a large number of messages.
- **Influence on the user/business**: Deterioration of mobile UX and loss of input field availability in long chats.
- **Probable area of failure**: CSS layout `ChatWebApp/wwwroot/css/chat.css`.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-004-chatwebapp-message-scroll.cs`, filter `FullyQualifiedName~FIX_004_chatwebapp_message_scroll`; expected fail until corrected: `documentElement.scrollHeight` more viewport and/or composer/header do not remain visible.

## UI, navigation and coordination

- **Pages affected**: `ChatWebApp/Pages/Link.cshtml`.
- **Shapes affected**: The composer form stays visually on the screen; the POST behavior does not change.
- **Affected tables/lists**: Nope.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: No; the requirement explicitly specifies fixed header/composer and message-area scroll.
- **Selected and agreed decision**: Fixed-height chat shell, compact header/composer padding, WhatsApp-like green outgoing and white incoming speech bubbles.
- **Component style**: ChatWebApp uses its own lightweight CSS without a new framework; Portal INSPINIA conventions are not affected.
- **Portal UI Conventions: Tabs, confirmation dialog and notifications are not applicable.

## User scenarios and verification

### User Story 1 – Long chat remains mobile friendly (Priority: P1)

The public user sees the title of the chat and the input field regardless of the length of the correspondence, and scrolls only the messages.

**Why is this a priority?**: This is the main mobile scenario of a public link.

**Independent verification**: Playwright mobile viewport 390x844, add many messages to transcript and check for no page-level scroll.

**Acceptance scenarios**:

1. **Dano.** Open public chat, ** when** transcript becomes longer than viewport, ** then** header and composer remain visible.
2. **Dano.** Long transcript, ** when ** the user scrolls messages, ** then ** `window.scrollY` page does not change.

### User Story 2 - Messages look like chat bubbles (Priority: P2)

The user visually distinguishes their messages from the system's responses through WhatsApp-like bubbles and colors.

**Why is this a priority?**: The requirement increases the readability of correspondence.

**Independent verification**: Playwright checks the classes and calculated colors of outgoing/incoming bubbles.

**Acceptance scenarios**:

1. **Dano.** client and system messages, ** when** they are displayed in transcript, ** then** client bubble has a green WhatsApp-like background and system bubble white background with speech-tail.

### Border cases

- Very long words and file names do not create horizontal overflow.
- Empty transcript does not add extra upper or lower gaps.
- Completed/blocked alert does not push the composer beyond viewport.

## Requirements

### Functional requirements

- **FR-001**: ChatWebApp MUST limit the height of the chat shell to the viewport height.
- **FR-002**: ChatWebApp MUST only scroll through `.chat-transcript` for long correspondence.
- **FR-003**: Header and composer MUST remain visible in mobile viewport.
- **FR-004**: The first and last visible elements must have minimal edge offsets.
- **FR-005**: Message bubbles MUST use WhatsApp-like outgoing green and incoming white colors, rounded bubble shape and tail.

### Authorization and security

- **AUTH-001**: Doesn't change.
- **AUTH-002**: POST forms and antiforgery remain unchanged.
- **AUTH-003**: Identity APIs are not affected.

### Data and models

- **Substances**: There are no new entities.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: Doesn't change.
- **Business settings/tariffs/limits**: Nope.
- **File configuration**: Nope.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: Nope.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: Not applicable.
- **Checking plan after schema sync**: Not applicable.

## Observations and errors

- **Logated events**: No new developments.
- **User errors**: They don't.
- **Developer/operational errors**: UI regression is diagnosed through Playwright screenshot/html artifacts.

## Criteria for success

- **SC-001**: On 390x844 document-level vertical scroll is missing with long transcript.
- **SC-002**: `.chat-transcript` has vertical overflow and scrolls independently.
- **SC-003**: Header, input and Send button are visible after adding long correspondence.

## Verification plan

- **Minimum local inspection**: `dotnet build ChatWebApp/ChatWebApp.csproj`.
- **Backend checks**: No need, backend logic does not change.
- **UI checks**: `Portal.UiTests/FIX-004-chatwebapp-message-scroll.cs`, mobile layout, fixed header/composer, bubble colors, no horizontal overflow.
- **Pre-fix UI Verification for Bugfix**: Run filter `FullyQualifiedName~FIX_004_chatwebapp_message_scroll` to CSS-fix and write the result to `quickstart.md`.
- **Post-fix UI Verification for Bugfix**: Repeat the same filter after CSS-fix.
- **Launching UI tests**: According to the project standard through readiness `http://localhost:64921/Chats`, compose if necessary, browser through `UiBrowserLauncher`.
- **Testing `.env.example`**: Not applicable.
- **Database checks**: Not applicable.

## Assumptions

- `CHATWEBAPP_UI_BASE_URL` indicates the launched ChatWebApp; fallback `http://localhost:2515`.
- The design should be close to WhatsApp, but without copying brand assets or third-party images.
- Correction is performed by CSS-only if the examination does not reveal the need to change the markup.
