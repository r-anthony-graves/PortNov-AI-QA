# Research: Chat link management

## Decision: Link UI lives as a tab inside Chat Template edit

**Rationale**: The product owner has explicitly chosen the tab inside `Chat Templates`. This preserves the template ownership context, does not add sidebar entry, and naturally supports multiple links for a single template.

**Alternatives considered**:
- Separate sidebar section `Chat Links`: useful for global management, but prematurely extends navigation.
- Separate `/Chats/{id}/Links` page: simpler in form, but less consistent with the agreed tab UX.

## Decision: Public URL has server base URL + identifier

**Rationale**: The user specified the link model: `https://chatby.link` as the server part and `/dfsiw33202ss` as the identifier. Server base URL should be database-backed with default row `https://chatby.link`, and UI shows dropdown.

**Alternatives considered**:
- Store a full URL in `ChatLinks`: It is easier, but makes it harder to change the server base URL and violates the dropdown requirement.
- Store server base URL in appsettings: It is forbidden for business-managed link settings.

## Decision: Multiple links per chat template

**Rationale**: The product owner has selected multiple links with different parameters for a single template. It supports different access rules and future distribution scenarios without redesign.

**Alternatives considered**:
- One link per template: simpler, but does not cover the owner's requirement.
- One active link plus history: saves history, but does not provide parallel links with different parameters.

## Decision: Identifier uniqueness is scoped to server base URL

**Rationale**: A public URL is defined by a server base URL + identifier pair. Therefore, the uniqueness should be case-insensitive within the selected server base URL, and the same identifier is potentially valid for different server base URLs.

**Alternatives considered**:
- Global uniqueness of identifier: easier to lookup, but more restricts future server pools.
- Case-sensitive uniqueness: Dangerous to URL UX and conflicting with user expectations.

## Decision: Reuse existing LinkGenerationRules for random identifiers

**Rationale**: FB-002 already introduced `LinkGenerationRules` for allowed characters, length and max uniqueness attempts. Reuse keeps business-managed generation rules in DB and avoids duplicate settings.

**Alternatives considered**:
- New random identifier settings table: duplicates existing concept.
- Hardcoded generator values: violates constitution and BRD 5.0.

## Decision: Portal-hosted API module with future extraction boundary

**Rationale*: The product owner wants an API for `ChatWebApp`, Swagger in dev mode, and future extraction option. Placing it in `Portal` avoids adding a distributed component now, while separate DTOs/services/routes keep the client contract independent from MVC UI.

**Alternatives considered**:
- Separate API app now: overbuild for FB-006 and violates "no distributed components without separate architecture decision".
- Direct database access from `ChatWebApp`: couples apps to schema and avoids explicit API contract.
- Reusing MVC actions as API: mixes UI and API contracts, making future extraction harder.

## Decision: Swagger/OpenAPI only in development mode

**Rationale**: development docs help inspect and test the API while keeping production surface smaller. The API contract file in specs remains the source for planning; Swagger is runtime developer visibility.

**Alternatives considered**:
- Swagger always enabled: unnecessary production exposure.
- No Swagger: conflicts with owner clarification.

## Decision: Password protection state only in FB-006 public resolver

**Rationale**: FB-006 must store/manage password protection and expose `passwordRequired`, but full password entry/check UX belongs to FB-007. This keeps this slice testable without launching full chat flow.

**Alternatives considered**:
- Implement password gate now: expands public UX and security flow beyond current scope.
- Ignore password in resolver: makes protected links impossible to verify end-to-end.

## Decision: Open count increments only on ready-state resolution

**Rationale**: spec says password-required, inactive, not found and limit-reached states do not increase counters. This avoids consuming one-time/limited links before password gate and avoids noisy counting of failed attempts.

**Alternatives considered**:
- Count every request: simple but can burn limits by bots/errors.
- Count only future chat session creation: not testable in FB-006 because chat sessions are FB-007+.

## Decision: Database project owns schema and default server row

**Rationale**: constitution requires `Database` as source of truth. New tables and default `https://chatby.link` row must be represented in schema/database deployment artifacts, then synced through controlled schema compare/sync.

**Alternatives considered**:
- Runtime seeding only: can drift from remote target DB and hides schema/data requirement.
- Manual ad hoc insert in remote DB: forbidden by constitution.
