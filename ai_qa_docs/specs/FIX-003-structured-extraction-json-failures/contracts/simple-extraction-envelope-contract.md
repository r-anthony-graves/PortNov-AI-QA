# Contract: Simple Extraction Envelope Parsing

## Scope

This contract applies to `Portal/Services/ChatAi/SimplePromptStructuredDataCollector.cs` and `StructuredDataCollectionPromptBuilder.cs` for simple-mode structured extraction.

## Provider Response Inputs

Accepted provider outputs:

```json
{"businessData":{},"missingFields":[],"nextQuestion":null,"isComplete":false}
```

````markdown
```json
{"businessData":{"fieldName":"fieldValue"},"missingFields":[],"nextQuestion":null,"isComplete":true}
```
````

```text
Here is the JSON:
{"businessData":{"fieldName":"fieldValue"},"missingFields":[],"nextQuestion":null,"isComplete":true}
```

Rejected provider outputs:

- JSON array as top-level value;
- object without `businessData`;
- `businessData` that is not an object;
- malformed JSON with no balanced object candidate;
- multiple objects where the first balanced object is not a valid envelope.

## Cleanup Rules

1. Trim whitespace.
2. Remove surrounding markdown code fences when present.
3. Extract the first balanced top-level JSON object from the remaining response.
4. Pass the candidate object to envelope validation.

Cleanup must not alter business values or invent missing fields.

## Merge Rules

- Non-null values from `businessData` update the previous business object.
- Null values do not erase an existing non-null value.
- Runtime fields such as `missingFields`, `nextQuestion`, `isComplete`, diagnostics or confidence values must not be persisted inside `BusinessDataJson`.

## Failure Rules

On parse/envelope failure:

- preserve previous `BusinessDataJson`;
- set failed status and safe error fields;
- log error code, session id, client message id and bounded redacted response-shape preview;
- never log full raw provider response.

## Prompt Rules

The internal prompt must require:

- one JSON object only;
- no markdown, code fences, comments, explanations, confirmations or prose;
- use of full transcript and immediately preceding assistant question for short client replies;
- schema-agnostic format guidance only, with real business field names coming from user `Extraction rules`.
