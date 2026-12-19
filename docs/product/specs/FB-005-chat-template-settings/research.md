# Research: Setting up a chat template

> **PARTIALLY SUPERSEDED BY FB-028 (2026-05-13)**: historical required-field builder, field validation/criticality/retry controls and `ChatTemplateRequiredFields` were removed from MVP. Retain only the simple template concepts: title, system prompt, dialog initiator, opening message, completion message and links. New feature work must use simple prompt flow (`Dialog instructions` + `Extraction rules`) and `ChatSessionStructuredDataState`.
## MVC routing and navigation

**Decision**: use `ChatsController` with conventional routes `/Chats`, `/Chats/Create`, `/Chats/Edit/{id}` and new sidebar `Chat Templates`.

**Rationale**: This is the owner-agreed version of Q1=A, it scales for FB-006 and FB-010 and saves the default route.

**Alternatives considered**: dashboard entry without sidebar was easier but worse for future chat features; wizard/tabs increased UI scope.

## Required fields editor

**Decision**: mandatory fields are edited inline on the create/edit page as indexed collection.

**Rationale**: The user sees the entire template, and the server can validate the entire object graph in one submission.

**Alternatives considered**: modal editor would add more JavaScript and edge cases; a separate field page would slow down the main MVP-flow.

## Conditional logic

**Decision**: conditional branches are not part of FB-005.

**Rationale**: the owner has selected Q2=A; the basic field setting and validation is a stand-alone MVP slice.

**Alternatives considered**: including conditional logic would extend the schema/UI/runtime contract; placeholders would complicate the model before runtime feature.

## Ownership and access control

**Decision**: `ChatTemplate.OwnerUserId` associates the template with the Identity user; alien templates return `NotFound`.

**Rationale**: Users must not see or determine the existence of other people's templates.

**Alternatives considered**: `Forbid` is useful for audit, but can reveal the presence of a record by direct URL.

## Schema workflow

**Decision**: add SQL objects to the `Database` project and EF Core models in Portal; do not use EF migrations.

**Rationale**: This is a constitutional rule of the project and complies with the FB-004 workflow.

**Alternatives considered**: Code First migrations are prohibited; ad-hoc SQL on the server is prohibited.

## Regex validation

**Decision**: custom regex is checked by the server-side before saving; raw regex is not logged.

**Rationale**: an incorrect pattern should block saving, but prompt/regex content may contain sensitive business information.

**Alternatives considered**: runtime-only validation would delay the error to the ChatWebApp/AI flow and worsen UX.
