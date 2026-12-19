# Data Model: FIX-003 structured extraction JSON failures

## Review

FIX-003 does not add new entities, tables, EF Core models or view models. Runtime contracts around existing `ChatSessionStructuredDataState`, internal extraction envelope and diagnostic logging.

## Existing Entity: ChatSessionStructuredDataState

**Appointment**: Stores the current simple-mode structured state for a single chat session.

**Used fields**:

- `ChatSessionId`: Communication with `ChatSession`.
- `Status`: `Pending`, `Completed`, `Failed` according to the current model.
- `BusinessDataJson`: Clean Persistent Business JSON by `Collected fields`.
- `MissingFieldsJson`: Persistent runtime metadata for missing fields if extraction was able to return the envelope correctly.
- `IsComplete`: Runtime readiness signal is not a reason to automatically end a session.
- `LastClientMessageId`: client message followed by the last extraction attempt.
- `GeneratedUtc`: timestamp of successful generation.
- `FailedUtc`: timestamp failed extraction.
- `ErrorCode`: safe technical error code, e.g. `JsonException`, `InvalidOperationException`.
- `ErrorMessageSafe`: user/developer-safe message without raw LLM response.
- `UpdatedUtc`: timestamp of the last state change.

## State Transitions

### Successful extraction

1. Load previous `BusinessDataJson`; fallback only if missing/invalid state.
2. Cleanup provider response syntactically.
3. Validate top-level envelope and `businessData` object.
4. Merge non-null returned business fields into previous business object.
5. Set `Status = Completed`.
6. Update `BusinessDataJson`, `MissingFieldsJson`, `IsComplete`, `LastClientMessageId`, `GeneratedUtc`, `UpdatedUtc`.
7. Clear `FailedUtc`, `ErrorCode`, `ErrorMessageSafe`.

### Failed extraction

1. Do not mutate previous `BusinessDataJson`.
2. Set `Status = Failed`.
3. Update `LastClientMessageId`, `FailedUtc`, `ErrorCode`, `ErrorMessageSafe`, `UpdatedUtc`.
4. Log failure with bounded redacted response-shape preview and technical identifiers.
5. Return failed `StructuredDataCollectionResult` with preserved `BusinessDataJson`.

## Internal Contract: ExtractionEnvelope

**Required top-level shape**:

```json
{
  "businessData": {},
  "missingFields": [],
  "nextQuestion": null,
  "isComplete": false
}
```

**Validation rules**:

- Top-level value must be a JSON object.
- `businessData` is required and must be a JSON object.
- `missingFields` is optional array of strings; non-string/blank items are ignored.
- `nextQuestion` is optional string/null and remains transient.
- `isComplete` is boolean; absent/non-true is treated as false.
- `businessData` must contain only user-requested business fields from `Extraction rules`; runtime metadata must not be persisted inside it.

## Parser Cleanup Output

**Input**: raw provider text from `ILiteLlmStreamingClient`.

**Output**: candidate JSON object string for `ParseEnvelope`.

**Allowed transforms**:

- trim leading/trailing whitespace;
- remove a surrounding markdown code fence if the enclosed content is a JSON object or contains one;
- extract the first balanced top-level JSON object from text with prefix/suffix prose.

**Forbidden transforms**:

- inventing or normalizing business values;
- adding missing `businessData`;
- converting arrays/scalars into objects;
- repairing semantic JSON issues by guessing intended values;
- persisting raw response or diagnostic preview.

## Diagnostic Preview Contract

Diagnostic preview is log-only and not persisted.

**Rules**:

- Always bounded by length.
- Always redacted for email/phone-like tokens.
- Must not include full raw LLM response.
- Must not include provider API keys, full prompts, secrets or full transcript.
- Logged with `ErrorCode`, `SessionId`, `ClientMessageId` and technical context.

## Database Project Impact

- **Database objects**: none.
- **Schema diff**: none.
- **Data transfer/backfill**: none.
- **Data-loss risk**: fix explicitly preserves existing successful `BusinessDataJson` on failure.
- **Remote target database sync**: not applicable.
