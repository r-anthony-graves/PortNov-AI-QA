# Research: Basic ChatWebApp client

## Session start and open-count semantics

**Decision**: In FB-007 successful open is considered to be the creation of a new valid `ChatSession`, and not a simple `ready` result from the link resolver. Refresh already started browser session does not increase `ChatLinks.OpenCount`.

**Rationale**: FB-006 resolver was sufficient for placeholder page, but real chat makes repeated GET/refresh common behavior. If you leave increment on resolve, single-use/open-limit links will run from preview/refresh to the actual customer message.

**Alternatives considered**:

- Keep FB-006 behavior where `ready` resolution increments open count: rejected because it violates SC-007 for refresh and makes password/chat entry brittle.
- Increment only on first message: rejected because opening a chat session is business-significant even if the client has not sent a message.

## Password gate

**Decision**: Protected link shows password gate. Password submit is verified server-side; success creates/continues session and stores only a browser-session marker or token reference. Failed attempts do not create active chat session and do not increment open count.

**Rationale**: BRD requires password before chat entry, and specification requires no plaintext password storage/logging. Keeping gate inside `ChatWebApp` preserves public no-login flow while relying on server-side verification.

**Alternatives considered**:

- Verify password in browser: rejected because secrets would leak to the client.
- Reuse Portal Identity login: rejected because the end user does not need to register.

## ChatWebApp UI flow

**Decision**: Keep `/{identifier}` route and render one of these states: unavailable, password gate, active chat. Composer is single-line input with Send; Enter submits. Accepted messages receive static system acknowledgement until FB-008.

**Rationale**: Owner clarified Q1=A and Q2=A. A single public route keeps shared links stable and avoids new navigation. Static acknowledgement gives the client visible feedback without pretending AI orchestration exists.

**Alternatives considered**:

- Multiline composer: rejected by owner choice for MVP.
- Pending AI state: rejected by owner choice.
- Block sending until FB-008: rejected because FB-007 must persist transcript.

## Existing session after link deactivation

**Decision**: If owner deactivates a link after a session started, the existing transcript remains preserved/readable for that browser session, but further message submit is blocked with a safe public unavailable message.

**Rationale**: Owner clarified Q3=B. This gives owners immediate stop control while preserving audit/history for future Portal dashboard features.

**Alternatives considered**:

- Let active sessions continue: rejected by owner choice.
- Hide transcript entirely: rejected because already collected transcript must remain stable and diagnostics-friendly.

## Data access boundary

**Decision**: Use the shared MS SQL database and keep EF model/schema alignment through `ApplicationDbContext` and `Database` project. `ChatWebApp` may register the shared context or a small feature-specific data access wrapper, but it must not introduce a new backend service or EF migrations.

**Rationale**: BRD and constitution explicitly state that `Portal` and `ChatWebApp` use the same MS SQL database in the same Solution. This is simpler than adding an API write path for FB-007 and keeps source of truth in `Database`.

**Alternatives considered**:

- Add Portal-hosted session API: deferred because it adds another contract and does not provide user value in this slice.
- Add separate chat backend: rejected by constitution.

## Business limits

**Decision**: Store message/session limits as database-backed settings, preferably `SystemLimits` keys such as `ChatMessage.MaxLength` and `ChatSession.MaxMessages`, with MVP defaults seeded through the Database project if absent.

**Rationale**: Constitution forbids business limits in JSON/static config. Existing settings tables from FB-002/FB-004 are the local pattern.

**Alternatives considered**:

- Hardcode message length in C#: rejected by constitution.
- Read from `appsettings.json`: rejected because it is a business rule.

## UI testing scope

**Decision**: Add Playwright diagnostics for the public ChatWebApp flows in `Portal.UiTests`. All UI tests for both `Portal` and `ChatWebApp` must live in `Portal.UiTests`. Tests should start/check Portal because link setup/API still depends on Portal and use ChatWebApp target URL for public interaction.

**Rationale**: Constitution currently mandates Playwright UI tests in `Portal.UiTests` for UI changes. Reusing the existing project avoids adding a test framework and keeps diagnostics conventions together.

**Alternatives considered**:

- Manual-only checks: rejected by constitution.
- New UI test project now: deferred because it adds structure before there is a repeated need.
