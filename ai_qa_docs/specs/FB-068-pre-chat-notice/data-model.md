# Data Model: FB-068 Pre-chat notice for ChatWebApp

## Overview

Ficha does not add a persistent business entity. All existing persisted data remains in the current `ChatLink`, `ChatSession`.`ChatTemplate`, transcript and attachment models. New model changes are runtime/view/session-gate concerns inside ChatWebApp.

## Runtime entities

### PreChatNoticeState

Presentation state on ChatWebApp public link page.

Fields:

- `State`: string value `preChatNotice`.
- `Identifier`: public link identifier from route.
- `TemplateTitle`: title shown as `[Chat Title]`; fallback `Chat` if blank.
- `TermsUrl`: absolute or same-origin URL for Terms of Service.
- `PrivacyUrl`: absolute or same-origin URL for Privacy Policy.
- `SessionToken`: existing ChatWebApp session token value used only for server-side gate checks, not rendered as legal evidence.

Validation rules:

- Only shown when resolved entry is chat-ready and pre-chat gate marker is absent.
- Must not contain transcript items, composer forms, attachment form or `data-initial-question-url`.
- Must not be shown for `passwordGate`, `notFound`, `inactive`, `limitReached`, `quotaExhausted`, `blocked`, `completed`, `abandoned` or `error`.

### PreChatEntryMarker

Runtime marker stored in a protected browser-session cookie.

Fields:

- `GateKey`: protected value derived from normalized public link identifier + current ChatWebApp session token hash.
- `EnteredUtc`: optional UTC timestamp for bounded pruning/logging only; not audit/legal evidence.

Validation rules:

- Marker is valid only for the same public link identifier and same current `cbl_session` token.
- Marker expires when browser session cookie is gone, the marker is pruned, or the ChatWebApp session token changes.
- Cookie payload must be bounded to avoid request-size growth. If many markers exist, prune oldest entries.
- Cookie must be HttpOnly, SameSite=Lax, Secure when request is HTTPS and protected through ASP.NET Core Data Protection.
- Marker must not be stored in MS SQL, localStorage or transcript/business data.

### LegalLinkOptions

Runtime configuration for public legal links.

Fields:

- `PortalPublicBaseUrl`: optional non-secret value from `Server:BaseUrl` / `Server__BaseUrl`.
- `TermsPath`: `/Terms`.
- `PrivacyPath`: `/Privacy`.

Validation rules:

- If `PortalPublicBaseUrl` is configured, it must be an absolute HTTP/HTTPS URL and links are built as `<base>/Terms` and `<base>/Privacy`.
- If missing, implementation may fallback to same-origin `/Terms` and `/Privacy`, but split-host deployments should set `Server__BaseUrl`.
- Do not use `PortalApi:BaseUrl` for browser-visible legal links.

## State transitions

```text
GET /{identifier}
  invalid identifier -> Index
  not found/inactive/limit/quota/abandoned/error -> existing unavailable state
  password protected and password not passed -> existing passwordGate
  blocked/completed -> existing blocked/completed readable transcript state
  chat-ready + no PreChatEntryMarker -> preChatNotice
  chat-ready + PreChatEntryMarker -> existing chat state

POST /{identifier}?handler=Password
  invalid password -> passwordGate
  valid password + no PreChatEntryMarker -> preChatNotice
  valid password + PreChatEntryMarker -> chat

POST /{identifier}?handler=Enter
  resolves chat-ready -> write PreChatEntryMarker -> redirect GET /{identifier}
  resolves unavailable/blocked/completed/passwordGate -> do not write marker -> show existing safe state

POST /{identifier}?handler=Message|Attachment|MessageStream|InitialQuestionStream
  missing PreChatEntryMarker for chat-ready link -> no transcript/attachment/AI side effect
  valid PreChatEntryMarker -> existing handler behavior
```

## Relationships to existing models

- `ChatPageViewModel` may gain `IsPreChatNotice`, `TermsUrl`, `PrivacyUrl` and/or computed notice title helper.
- `ChatSessionTokenService.CookieName` remains `cbl_session`; its token participates in the gate key.
- Existing `ChatSessionEntryResult` and `PasswordGateResult` remain source of truth for chat-ready/password/unavailable states.
- Existing `ChatSession`, transcript and attachment records are not mutated by notice display or `Enter Chat`.

## Database impact

- `ApplicationDbContext`: no changes.
- `Database.sqlproj`: no changes.
- SQL tables/indexes/constraints/views/procedures: no changes.
- Schema diff/sync: none.
- Backfill/cleanup: none.
- Environment-specific SQL users/logins/role memberships: not touched.
