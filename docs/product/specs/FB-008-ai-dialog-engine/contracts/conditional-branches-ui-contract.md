# Contract: Portal Conditional Branch Rules UI

> **SUPERSEDED BY FB-028 (2026-05-13)**: advanced required fields, strict collection state, `ChatSessionFieldValues`, validation/retry loops and conditional branching were removed from MVP. Treat advanced-related content in this historical artifact as obsolete; new feature work must use simple prompt flow (`Dialog instructions` + `Extraction rules`) and `ChatSessionStructuredDataState` only.
## Purpose

Define Portal editor behavior for creating and maintaining conditional branch rules on chat templates.

## Location

Existing chat template editor under `/Chats/Create` and `/Chats/Edit/{id}`.

Expected placement:

- A tab or section in the existing chat template editor.
- No new sidebar/topbar/profile/search item.
- Existing `_EditorTabs.cshtml` pattern is reused.

## Rule Fields

| Field | Type | Required | Rules |
|-------|------|----------|-------|
| Source field | Select | Yes | Existing required field from same template |
| Operator | Select | Yes | Equals, NotEquals, Contains, GreaterThan, LessThan, MatchesRegex, IsTrue, IsFalse |
| Compare value | Text | Conditional | Required for value/pattern operators; omitted for boolean operators |
| Dependent fields | Multi-select/repeated select | Yes | One or more existing required fields from same template |
| Sort order | Number/hidden ordering | Yes | Positive integer |
| Active | Toggle/checkbox | Yes | Inactive rule does not affect runtime |

## Actions

- Add rule.
- Edit rule.
- Disable/enable rule.
- Delete rule with shared Portal confirmation dialog.
- Save using normal POST with antiforgery.

## Validation

- Source and dependent fields must belong to current user's template.
- At least one dependent field is required.
- Source field cannot be the same dependent field.
- Obvious cycles must be rejected server-side.
- Operator/value compatibility is validated server-side.
- Custom regex condition must compile before save.
- Direct URL or tampered IDs for another user's template/rule return safe not found or forbidden behavior.

## Notifications

- Save success uses shared Portal notification stack.
- Validation errors stay inline near the affected rule/field.
- Delete/disable uses shared confirmation dialog, not native `alert` or `confirm`.

## Empty State

If no branch rules exist, the tab/section shows an empty state with an Add rule action. Existing required fields must exist before controls are enabled; otherwise show disabled controls with a clear validation message.

## Playwright Coverage

- Empty state.
- Add valid rule.
- Validation error for missing dependent field.
- Delete confirmation.
- Reload editor and verify persisted rule.
- Ownership/tampered access covered by backend tests; UI test may include safe navigation check if practical.
