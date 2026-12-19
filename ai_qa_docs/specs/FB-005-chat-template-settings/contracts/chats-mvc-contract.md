# MVC/UI Contract: Chat Templates

> **PARTIALLY SUPERSEDED BY FB-028 (2026-05-13)**: historical required-field builder, field validation/criticality/retry controls and `ChatTemplateRequiredFields` were removed from MVP. Retain only the simple template concepts: title, system prompt, dialog initiator, opening message, completion message and links. New feature work must use simple prompt flow (`Dialog instructions` + `Extraction rules`) and `ChatSessionStructuredDataState`.
## Routes

| Method | Route | Purpose | Auth |
|--------|-------|---------|------|
| GET | `/Chats` | List current user's chat templates | Authenticated |
| GET | `/Chats/Create` | Show create form | Authenticated |
| POST | `/Chats/Create` | Create template and fields | Authenticated + antiforgery |
| GET | `/Chats/Edit/{id}` | Show edit form for owned template | Authenticated |
| POST | `/Chats/Edit/{id}` | Save template and fields | Authenticated + antiforgery |
| POST | `/Chats/Delete/{id}` | Soft-delete/archive owned template | Authenticated + antiforgery |

Unauthorized users are redirected by existing Identity flow. Authenticated users requesting another user's template receive `404 NotFound`.

## List UI

Columns:

- Title
- Required fields count
- Dialog initiator
- Last updated
- Actions: Edit

Empty state:

- Shows that no chat templates exist.
- Primary action: `New template`.

## Editor UI

Top-level fields:

- `Title`: text, required, max 160.
- `SystemPrompt`: textarea, required.
- `DialogInitiator`: select or radio, Bot/Client.
- `OpeningMessage`: textarea, required when Bot.
- `CompletionMessage`: textarea, optional.

Required fields inline editor:

- `FieldKey`: text, required, max 80, unique per template.
- `Label`: text, required, max 160.
- `AiInstruction`: textarea/text, optional, max 500.
- `ValidationType`: select.
- `RegexPattern`: text/textarea, required only for Regex.
- `FailureHint`: text, optional, max 300.
- `Criticality`: select.
- `RetryOnInvalid`: number, 0..10.
- `SortOrder`: hidden or controlled by order buttons.
- Remove action per row.

Actions:

- Primary: Save.
- Secondary: Cancel back to `/Chats`.
- Destructive: Delete on edit page, aligned with the action row and confirmed before POST.
- Inline: Add required field, remove required field, move field up/down if feasible.

## Validation behavior

- Server-side validation is authoritative.
- On validation failure, return the same view with inline field errors and preserve entered values.
- Regex syntax errors are shown on the field row.
- Do not log raw prompt, completion message, regex, opening message or field instructions.
