# Research: FB-068 Pre-chat notice for ChatWebApp

## Decision: Pre-chat entry is stored without DB-backed history

**Decision**: Use small ChatWebApp gate service that records the fact of `Enter Chat` in protected HttpOnlybrowser-session cookie. Marker keyed by normalized public link + hash/current value existing `cbl_session` token. Cookies are notHas persistent MaxAge, bound by the number of marker entries and protected by ASP.NET Core Data Protection.

*Rationale**: Spec prohibits database-backed history of acceptance of Terms/Privacy. Existing `IChatSessionTokenService` already creates `cbl_session`.The selected specification requires the scope "per public link + current ChatWebApp session token/browser session". Protected cookiesallows you to server-side check direct POST/stream actions, does not add DB schema and does not turn into legal/audit ledger.

**Alternatives considered**:

- DB table for accepted notices: rejected, contradicts "no database-backed history" and increases legal/audit semantics.
- `sessionStorage`/localStorage only: rejected, because server cannot trust it for direct POST/stream protection.
- Existing `cbl_session` only: rejected, because it identifies browser/session but does not store per-link entry state.
- Query string flag after `Enter Chat`: rejected, easy to forge and leaks flow state into URLs.

## Decision: introduce `preChatNotice` state before active chat UI

**Decision**: Add a ChatWebApp presentation state `preChatNotice` for chat-ready links when gate marker is absent. Render notice branch before transcript/composer/initial question JS. Keep password gate, unavailable, blocked, completed and abandoned states in their existing branches.

**Rationale**: The safest integration point is current `Link.cshtml(.cs)`, where link resolution, password gate and chat view model already converge. A dedicated state prevents transcript/composer rendering and prevents existing JavaScript from auto-starting `InitialQuestionStream` before `Enter Chat`.

**Alternatives considered**:

- Separate Razor Page route before `/{identifier}`: rejected, adds navigation complexity and risks bypassing existing link resolution/password gate behavior.
- Client-side overlay on top of chat: rejected, transcript/composer and initial stream could still render or start behind the overlay.
- Treat notice as password gate variant: rejected, conflates legal/privacy notice with access control and makes tests/error states less clear.

## Decision: `Enter Chat` is POST + antiforgery + redirect

**Decision**: Add an `OnPostEnterAsync` page handler on `LinkModel`. It resolves the same identifier/session token, verifies the resulting state is chat-ready, marks the gate cookie, logs a sanitized event and redirects back to the public link route. It does not call AI orchestration and does not write transcript/attachment data.

**Rationale**: The action changes server-recognized browser/session state and should use the existing Razor Pages POST/antiforgery pattern. Redirect-after-POST avoids duplicate submissions and lets normal GET render the active chat after marker exists.

**Alternatives considered**:

- GET link/button with query parameter: rejected as state-changing and forgeable.
- JavaScript-only transition: rejected because direct POST/stream endpoints need server-side knowledge.
- Auto-enter after password success: rejected because owner requested a visible page with `Enter Chat` before opening chat.

## Decision: guard all direct chat actions server-side

**Decision**: Existing handlers for `Message`, `Attachment`, `MessageStream` and `InitialQuestionStream` must verify the pre-chat gate before calling orchestration or attachment services. If gate is missing for a chat-ready link, no transcript turn, attachment record or AI response is created.

**Rationale**: The notice is only meaningful if direct POST/stream endpoints cannot bypass it. This is especially important for `InitialQuestionStream`, because current client JS can auto-start it when the composer renders.

**Alternatives considered**:

- Guard only UI rendering: rejected, direct HTTP calls could still create side effects.
- Guard only message send: rejected, attachments and initial AI stream also create user-visible or persisted effects.
- Return hard 403 for every direct bypass: acceptable for stream/API-like calls, but normal form POST can safely return the notice page; final behavior is specified in the contract.

## Decision: legal links use Portal public base URL config when hosts differ

**Decision**: Build Terms/Privacy links from a ChatWebApp-visible non-secret Portal public base URL, preferably existing canonical key `Server:BaseUrl` / `Server__BaseUrl`. If absent, fallback to same-origin `/Terms` and `/Privacy` only for same-host deployments, with sanitized logging or test coverage to prevent silent misconfiguration in split-host environments.

**Rationale**: Portal already hosts `/Terms` and `/Privacy`; `PortalApi:BaseUrl` may be internal and not browser-reachable in compose/production. `Server__BaseUrl` is already the canonical Portal public base URL in Portal env examples, so reusing it in ChatWebApp avoids inventing a second semantic setting.

**Alternatives considered**:

- Relative `/Terms` and `/Privacy` only: rejected for separate ChatWebApp/Portal hostnames.
- Use `PortalApi:BaseUrl`: rejected because it can point to internal Docker hostnames or private API endpoints.
- Duplicate legal pages in ChatWebApp: rejected because previous legal page work lives in Portal and duplicated legal content increases drift risk.

## Decision: notice UI follows current ChatWebApp Index style, not Portal shell

**Decision**: Render the notice as a centered standalone ChatWebApp screen using visual cues from `ChatWebApp/Pages/Index.cshtml` and button styling from current `ChatWebApp/wwwroot/css/chat.css` / checked `UILib/buttons.html`. Use stable selectors such as `data-fb068-pre-chat-notice` for tests.

**Rationale**: Owner explicitly selected centered page before chat and allowed using the current Index page style. Authenticated Portal UI conventions are not applicable to public ChatWebApp, but the implementation must still avoid text overlap, horizontal overflow and inaccessible links/buttons.

**Alternatives considered**:

- Portal `_PublicLegalLayout` or authenticated `_Layout`: rejected, wrong app shell for public ChatWebApp.
- Full chat shell with notice inside transcript area: rejected because it looks like chat content and risks initial stream side effects.
- Copy a UILib demo page: rejected because there is no direct public interstitial pattern and UILib is a reference catalog, not a new frontend dependency source.

## Decision: no Database project/schema changes

**Decision**: Do not add EF models, SQL tables, migrations, Database.sqlproj entries, schema compare or remote DB sync for this feature.

**Rationale**: The feature is a runtime UX gate, not persisted legal acceptance or business configuration. Existing chat link/session/template records are only read through current services.

**Alternatives considered**:

- Persist gate marker on `ChatSession`: rejected because it adds audit-like semantics and DB schema churn.
- Persist a new `ChatSessionLegalNoticeAcceptances` table: rejected for the same reason and explicitly outside scope.
