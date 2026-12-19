# Data Model: Setting up a chat template

> **PARTIALLY SUPERSEDED BY FB-028 (2026-05-13)**: historical required-field builder, field validation/criticality/retry controls and `ChatTemplateRequiredFields` were removed from MVP. Retain only the simple template concepts: title, system prompt, dialog initiator, opening message, completion message and links. New feature work must use simple prompt flow (`Dialog instructions` + `Extraction rules`) and `ChatSessionStructuredDataState`.
## ChatTemplate

Represents a user-owned chat template draft/configuration.

| Field | Type | Rules |
|-------|------|-------|
| Id | uniqueidentifier | Primary key |
| OwnerUserId | nvarchar(450) | Required, FK to `AspNetUsers.Id` |
| Title | nvarchar(160) | Required, trimmed, non-empty |
| SystemPrompt | nvarchar(max) | Required, trimmed, non-empty |
| DialogInitiator | tinyint | Required: 1=Bot, 2=Client |
| OpeningMessage | nvarchar(max), null | Required when `DialogInitiator=Bot` |
| CompletionMessage | nvarchar(max), null | Plain template text; substitution outside FB-005 |
| IsArchived | bit | Default 0; used for owner-confirmed soft delete/archive behavior |
| CreatedUtc | datetime2 | Required |
| UpdatedUtc | datetime2 | Required |

Relationships:

- `ChatTemplate` has many `ChatTemplateRequiredField`.
- `ChatTemplate.OwnerUserId` references `AspNetUsers.Id`.

Indexes and constraints:

- Index on `(OwnerUserId, UpdatedUtc DESC)`.
- Check constraint for `DialogInitiator IN (1,2)`.

## ChatTemplateRequiredField

Represents one required data point the AI must collect later.

| Field | Type | Rules |
|-------|------|-------|
| Id | uniqueidentifier | Primary key |
| ChatTemplateId | uniqueidentifier | Required, FK to `ChatTemplates.Id` |
| SortOrder | int | Required, zero or positive |
| FieldKey | nvarchar(80) | Required, stable key, unique per template |
| Label | nvarchar(160) | Required, user-facing label |
| AiInstruction | nvarchar(500), null | Optional question/instruction |
| ValidationType | tinyint | 0=None, 1=Email, 2=UsPhone, 3=Date, 4=Number, 5=Integer, 6=Boolean, 7=Regex |
| RegexPattern | nvarchar(500), null | Required only when `ValidationType=Regex` |
| FailureHint | nvarchar(300), null | Optional |
| Criticality | tinyint | 1=Mandatory, 2=High, 3=Medium, 4=Low |
| RetryOnInvalid | int | Required, 0..10 |
| CreatedUtc | datetime2 | Required |
| UpdatedUtc | datetime2 | Required |

Indexes and constraints:

- Unique `(ChatTemplateId, FieldKey)`.
- Unique `(ChatTemplateId, SortOrder)`.
- Check constraints for enum values and non-negative retry.

## Enums

- `DialogInitiator`: Bot=1, Client=2.
- `FieldValidationType`: None=0, Email=1, UsPhone=2, Date=3, Number=4, Integer=5, Boolean=6, Regex=7.
- `FieldCriticality`: Mandatory=1, High=2, Medium=3, Low=4.

## State and validation

- A template can be saved with zero required fields as draft, but user sees guidance to add fields.
- `OpeningMessage` is required only for Bot-initiated templates.
- `RegexPattern` is required and syntactically valid only for Regex validation type.
- Duplicate `FieldKey` values inside one template are invalid.
- Ownership is always enforced by `OwnerUserId`.
