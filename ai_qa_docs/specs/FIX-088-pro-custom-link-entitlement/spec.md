# Bugfix specification: FIX-088 Pro Custom Link Entitlement

**Feature Branch**: `FIX-088-pro-custom-link-entitlement`
**Date.**: 2026-07-26
**Input description**: On the Pro, it is now possible to create a custom link (although this should not be); exclude the possibility of creating on the Pro.

## Scenarios & Testing

### User Story 1 - Pro owner cannot select or create custom links

As a Pro owner I must see custom link creation as unavailable and any forged POST with `IdentifierType=Custom` must be rejected.

**Acceptance Scenarios**:
1. **Given** an owner assigned to Pro and local DB contains legacy plural `CustomLinks=true`, **When** the Links tab renders, **Then** the `Custom` identifier option is disabled and Business upsell copy is visible.
2. **Given** an owner assigned to Pro and only legacy plural custom-link capability rows are enabled, **When** a custom-link create request is submitted, **Then** creation fails with the Business-plan message and no `ChatLink` is persisted.

### User Story 2 - Business custom links remain allowed

As a Business owner I can still create custom links using the canonical `CustomLink=true` capability.

**Acceptance Scenario**:
1. **Given** an owner assigned to Business with canonical `CustomLink=true`, **When** a valid custom identifier is submitted, **Then** the link is created successfully.

## Requirements

- **FR-001**: `ChatLinkService` MUST unlock custom links only from canonical `CustomLink=true`.
- **FR-002**: Legacy plural capability keys `CustomLinks` and `CustomChatLinks` MUST NOT grant custom link entitlement.
- **FR-003**: The Links tab MUST render Pro owners with the `Custom` identifier option disabled.
- **FR-004**: POST-side validation MUST reject custom identifier creation for Pro even if legacy plural rows exist.
- **FR-005**: Local DB cleanup MUST remove or deactivate active plural custom-link capability rows for canonical plans.
- **FR-006**: Business canonical `CustomLink=true` behavior MUST remain unchanged.

## Out Of Scope

- No pricing change.
- No schema change.
- No UI copy redesign beyond existing Business-plan message.
- No change to random link creation.

## Verification

- Pre-fix UI diagnostic: `Portal.UiTests/FIX-088-pro-custom-link-entitlement.cs` expected to fail while `Pro.CustomLinks=true` is accepted.
- Backend tests: `Portal.Tests.ChatLinks.ChatLinkValidationTests`.
- Post-fix UI diagnostic: same focused UI test expected to pass.
- DB verification: no active `CustomLinks`/`CustomChatLinks` rows remain; Pro canonical `CustomLink=false`, Business canonical `CustomLink=true`.
