# Contract: Structured Data Collection Runtime

> **SUPERSEDED BY FB-028 (2026-05-13)**: advanced required fields, strict collection state, `ChatSessionFieldValues`, validation/retry loops and conditional branching were removed from MVP. Treat advanced-related content in this historical artifact as obsolete; new feature work must use simple prompt flow (`Dialog instructions` + `Extraction rules`) and `ChatSessionStructuredDataState` only.
## Purpose

Define the runtime contract for FB-027 incremental structured data collection. This is an internal application contract, not a public external API.

## Orchestration Order

For every accepted client message:

1. Validate session/token/password gate.
2. Save `ChatMessage` for the client message.
3. Run structured data collection for that message.
4. Build the assistant prompt with current structured state.
5. Stream assistant reply.
6. Save assistant message and AI run state.
7. Run existing completion/final-summary behavior where applicable.

Collection must happen before assistant prompt construction.

## Service Entry Point

Suggested shape:

```csharp
public interface IStructuredDataCollectionService
{
    Task<StructuredDataCollectionResult> UpdateAsync(
        Guid sessionId,
        Guid clientMessageId,
        CancellationToken cancellationToken);
}
```

Selection rules:

- If `ChatTemplate.AdvancedFeaturesEnabled == true`, use advanced field collection.
- Otherwise use simple prompt structured data collection.

## Simple Mode Input

Inputs:

- Session id.
- Client message id.
- Transcript ordered by sequence.
- `Extraction rules` parsed from `ChatTemplate.SystemPrompt`.
- Previous successful `BusinessDataJson`, if any.

The transcript remains source of truth. Previous business JSON is merge context, not a replacement for transcript evidence.

## Simple Mode LLM Envelope

Expected provider output:

```json
{
  "businessData": {},
  "missingFields": [],
  "nextQuestion": null,
  "isComplete": false
}
```

Rules:

- `businessData` contains only user-requested business data.
- `missingFields` and `isComplete` are persisted as minimal metadata.
- `nextQuestion` is transient and must not be persisted.
- Provider output must be valid JSON and have a recognizable top-level envelope.
- Invalid JSON/envelope/provider failure preserves previous successful state.
- Dedicated strip/reject remediation for service fields nested inside `businessData` is deferred outside FB-027.

## Advanced Mode

Advanced mode uses existing backend-owned strict field state:

- Target structure: `ChatTemplateRequiredFields`.
- Storage: `ChatSessionFieldValues`.
- Validation: existing backend validation is source of truth.
- Prompt instructions must not override strict required fields.

LLM-assisted candidates for advanced mode are optional future enhancement, not required for FB-027.

## Result Contract

The collection result should expose:

- `Mode`
- `Succeeded`
- `UpdatedFieldsCount`
- `MissingFields`
- `IsComplete`
- `NextQuestion` as transient in-memory value only
- safe error category/message when failed

Logs may include counts, IDs and categories. Logs must not include raw transcript, full business JSON, contact details, secrets or provider keys.

## Failure Contract

Failure scenarios:

- Provider unavailable.
- Provider timeout.
- Malformed JSON.
- Missing top-level `businessData`.
- Database save/concurrency failure.

Expected behavior:

- Saved client message remains.
- Previous successful current state remains.
- Dialog continues when possible.
- Serilog records safe failure category and correlation/session ids.
- User-facing response stays generic and does not expose provider details.
