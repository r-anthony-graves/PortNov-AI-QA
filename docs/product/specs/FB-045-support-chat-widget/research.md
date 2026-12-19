# Research: Technical support chat

## Decision: Use production namespace `support-chat-*`

**Rationale**: `UILib/chat_view.html` gives a good reference for compact chat launcher/window, but demo selectors `#small-chat` and `.small-chat-box` alreadyhave global styles in `Portal/wwwroot/css/style.css` with right-corner placement. The new namespace allows you to adapt the appearance andBehavior without implicit influence on existing INSPINIA/demo small-chat code.

**Alternatives considered**:

- Reuse `#small-chat` and `.small-chat-box` directly. Right-corner CSS and generic click handler may conflict with the lower-left requirement.
- Add a new front-end component framework. Rejected: Violates Portal UI conventions and scope.

## Decision: Place the launcher and window in the lower left corner of fixed viewport

**Rationale**: The owner explicitly specified the lower-left floating placement. This does not change sidebar/topbar/navigation and maintains availability.Support on top of work pages. CSS must take mobile viewport into account so that the window stays inside the screen.override critical controls.

**Alternatives considered**:

- Default right-corner placement from UILib. Rejected by owner clarification.
- Sidebar/topbar menu item or separate support page. Rejected: The user requested the floating component.

## Decision: POST endpoint `/SupportChat/Message` returns fixed JSON response

**Rationale: Clarification selected server-side authenticated endpoint. This is the correct security/test contract.To replace stub with bot/streaming without introducing persistence or external integration.

**Alternatives considered**:

- Client-only stub. Rejected: poorer server-side readiness bot/streaming and no auth/antiforgery path.
- In-memory server conversation store. Rejected: Adds lifecycle/state complexity without user value to MVP.

## Decision: Use antiforgery token from partial form for AJAX submit

**Rationale: Portal is already using `[ValidateAntiForgeryToken]` for POST actions. Shared partial can render hidden antiforgery input, and JS sends it along with form data or request verification header.

**Alternatives considered**:

- Free endpoint from antiforgery. Rejected: Violates spec/constitution for state-changing POST.
- Full page POST/redirect. Rejected: Breaks floating-chat UX and is not required for stub response.

## Decision: Do not save messages to Database and do not change EF/ApplicationDbContext

**Rationale**: spec explicitly limits the FB-045 to a non-permanent MVP plug. No DB round-trip reduces risk and keeps future bot/persistence as a standalone feature.

**Alternatives considered**:

- Table support conversations/messages. Rejected: Outside scope, requires Database project/schema sync and retention/privacy decisions.
- Browser storage as persistence. Rejected: spec promises only current page-session, and browser storage can become a hidden source of data.

## Decision: Log sanitized metadata only through Serilog

**Rationale**: Support messages may contain PII or secrets, so full text should not be included in logs. ForMVP is sufficient for accepted/rejected/error events with user id correlation, message length, validation outcome and no runtime debug panel.

**Alternatives considered**:

- Runtime service debug panel. Rejected: Extended runtime diagnostics is not required.
- Log the text of the message for diagnosis. Rejected: Violates privacy/security constraints.

## Decision: Check UI with feature-specific Playwright test

**Rationale**: widget is a global UI overlay; regressions will most often be in placement, overlap, mobile layout,auth login and endpoint interaction. `Portal.UiTests/FB-045-support-chat-widget.cs` must use `UiBrowserLauncher`, check desktop/mobile, valid submit, validstates and exact `Message received`.

**Alternatives considered**:

- Just backend tests. Rejected: Does not cover floating placement and visual overlap risks.
- Generic smoke tests. Rejected: feature-specific UI test required by constitution.
