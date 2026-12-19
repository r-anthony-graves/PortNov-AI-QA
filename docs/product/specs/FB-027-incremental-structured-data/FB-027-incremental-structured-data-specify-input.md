# Introductory description for `/speckit.specify`: FB-027 Incremental Structured Data Collection

> **SUPERSEDED BY FB-028 (2026-05-13)**: advanced required fields, strict collection state, `ChatSessionFieldValues`, validation/retry loops and conditional branching were removed from MVP. Treat advanced-related content in this historical artifact as obsolete; new feature work must use simple prompt flow (`Dialog instructions` + `Extraction rules`) and `ChatSessionStructuredDataState` only.
## Brief description

Implement a new mechanism for incremental collection of structured data in AI chat. Now simple mode is generatingSummary JSON only after completion through `GenerateSummaryAsync`, and advanced mode updates `ChatSessionFieldValues` through strict required fields.You need to separate the final summary from the current state of the collected structured data and update this state afterevery customer message.

## Problem.

For a “get JSON” scenario with the client’s name collected in a dialogue, the current implementation is unreliable:

- Simple mode is tied to completion, and completion does not occur for disabled advanced mode.
- `GenerateSummaryAsync` is semantically a post-completion summary, not a current collection state.
- Simple JSON can be unstable if the user does not specify an explicit JSON contract in `Extraction rules`.
- Advanced mode uses heuristic/regex extraction and can incorrectly separate first name and last name.
- Service fields such as missing state, next question, and completion state should not be included in a custom JSON business.

## Purpose

After each client message, the system must determine whether new required information has emerged, update the current structured data state, and use that state in the next AI response.

## Basic requirements

1. Add a separate structured data collection mechanism without extending `GenerateSummaryAsync` as the primary runtime mechanism.
2. A collection call should occur at each client step of the dialogue after saving the client message and before building the next assistant prompt.
3. Simple mode should use LLM-assisted extraction:
   - login: transcript, `Extraction rules`, previous business JSON
   - Exit: Updated business JSON and internal metadata collection
   - Business JSON must comply with user extraction rules as much as possible.
   - If the user has not specified an explicit JSON schema, the instability of the result is considered a known risk, but the default prompt should show the recommended format.
4. Advanced mode must update structured fields through required fields.
   - Source of target structure: `ChatTemplateRequiredFields`;
   - storage: `ChatSessionFieldValues`;
   - LLM-assisted extraction is a candidate generation, but backend validation remains the source of truth.
   - The strict fields required take precedence over prompt data collection instructions.
5. A custom JSON business must not contain runtime service fields:
   - Do not add `missingFields` to it;
   - Do not add `nextQuestion`;
   - Do not add `isComplete`;
   - These values must be the internal metadata/state of the collection mechanism.
6. The current structured state should be included in the next prompt assistant response so that the model knows what data has already been collected and what more needs to be clarified.
7. `GenerateSummaryAsync` may remain the final business summary mechanism, but should not be the only way to get structured data from the dialog.
8. For simple mode, update the default prompt system so that `Extraction rules` shows an example of pure business JSON without internal runtime fields.
9. The new mechanism should have a single orchestration entrypoint for both modes and choose the strategy inside:
   - Simple strategy for prompt-based/summary-mode extraction
   - Advanced strategy for strict required fields
   - The overall result should describe updated business data, missing state, next suggested question and completion readiness as internal runtime state.
10. LLM-assisted extraction should not be directly trusted as persisted truth:
   - The model response must be validated as JSON.
   - Business JSON must not contain internal metadata.
   - Advanced candidates must pass existing backend validation.
   - In case of a parsing/provider error, the current transcript and previously collected data should not be deleted.

## Example of default prompt for simple mode

```text
### Dialog instructions ###
You are a helpful intake assistant for a US-based business.
Ask one concise question at a time.
Collect the client's first name, last name, contact information, requested service, budget in USD, timeline, and important details.
If the client gives a full name, split it into firstName and lastName when possible.
If any required information is missing, ask a focused follow-up question for one missing item.
Use US-friendly examples for phone numbers and dates.

### Extraction rules ###
Extract structured business data from the transcript.

Return only valid JSON using this shape:

{
  "firstName": null,
  "lastName": null,
  "contact": null,
  "requestedService": null,
  "budgetUsd": null,
  "timeline": null,
  "importantDetails": []
}

Rules:
- Use null for unknown scalar values.
- Do not invent facts that are not present in the transcript.
- If the client provides a full name, split it into firstName and lastName when the split is clear.
- If only one name part is known, fill only that field.
- Keep importantDetails as short strings.
```

## Example of target user result

For the minimum name and surname scenario, a custom business JSON should look like this:

```json
{
  "firstName": "John",
  "lastName": "Smith"
}
```

If the name is not yet known:

```json
{
  "firstName": "John",
  "lastName": null
}
```

Service status is stored separately, for example as an internal runtime result:

```json
{
  "businessData": {
    "firstName": "John",
    "lastName": null
  },
  "missingFields": ["lastName"],
  "nextQuestion": "What is your last name?",
  "isComplete": false
}
```

`businessData` may be stored as a custom JSON, and `missingFields`, `nextQuestion`, and `isComplete` must not be stored in a custom JSON.

## Proposed internal mechanism

Enter a separate collection layer that is called from orchestration after saving the client message. Names may be specified in plan/implement, but the expected form of the mechanism is:

```csharp
public interface IStructuredDataCollectionService
{
    Task<StructuredDataCollectionResult> UpdateAsync(
        Guid sessionId,
        Guid clientMessageId,
        CancellationToken cancellationToken);
}
```

This service should not be `GenerateSummaryAsync`. It is responsible for the current state of data collection, not the final summary. Inside, it selects the `ChatTemplate.AdvancedFeaturesEnabled` mode:

- `SimplePromptStructuredDataCollector` uses `Extraction rules`, transcript and previous business JSON
- `AdvancedFieldStructuredDataCollector`: uses `ChatTemplateRequiredFields`, transcript/current message and `ChatSessionFieldValues`.
- General result returns business data or field states, missing metadata, suggested next question, and indication of readiness only as internal state.

Expected order in `ChatOrchestrationService`:

```text
validate session
save client message
run structured data collection
build assistant prompt with current structured state
stream assistant reply
save assistant message
optionally update prompted/missing attempts
return stream events
```

Important: The collection must be done before the next assistant prompt is built, so that AI sees the data already collected and does not ask for it again.

## Internal LLM extraction contract for simple mode

The user prompt only specifies business extraction rules. Runtime should wrap them in internal system instructions, such as:

```text
You update structured data for an intake chat.

Use the user's extraction rules as the business data contract.
Use the transcript as the only source of facts.
Use the previous business JSON as the current state.
Return only valid JSON with this internal envelope.
Do not include markdown.
Do not invent missing values.

Internal envelope:
{
  "businessData": <business JSON that follows the user's extraction rules>,
  "missingFields": [],
  "nextQuestion": null,
  "isComplete": false
}

Rules:
- Put only user-requested extracted data inside businessData.
- Do not add missingFields, nextQuestion, isComplete, diagnostics, or confidence scores inside businessData.
- If a value was previously known and the transcript does not contradict it, preserve it.
- If new evidence corrects a previous value, update it.
- Use null for unknown scalar values when the user's JSON shape uses null.
- missingFields, nextQuestion, and isComplete are internal orchestration metadata.
```

In storage, the user should only receive `businessData`. An internal envelope is required for runtime decision-making and does not have to become a custom JSON.

## Merge and failure rules

- A new extraction state should merge with a previous JSON business, not necessarily overwrite it with an empty object.
- Values previously found are retained unless the new transcript provides an explicit fix.
- If the model returns an invalid JSON, the system must retain the previous successful structured state, mark safe failure, and continue the dialogue without losing transcript.
- If the model adds service fields to the `businessData`, the system must either delete them before saving or reject the result as invalid depending on the strict policy chosen.
- If the user does not specify JSON shape in `Extraction rules`, the system may still try to extract business JSON, but the result is considered best-effort and less stable.
- Internal `isComplete` does not automatically mean `ChatSessionStatus.CompletedPlaceholder`; it is only a readiness signal for dialog/orchestration..

## User-generated scripts

### Scenario 1: Simple mode collects first and last name

The chat template owner specifies in `Extraction rules` JSON shape `{ "firstName": null, "lastName": null }`. The client says, "My name is John Smith." The system then stores the structured data from `firstName = John` and `lastName = Smith` until the entire dialog is completed.

### Scenario 2: Simple mode stores partial data

The client says "I am John." The system stores `firstName = John`, leaves `lastName = null`, internally marks `lastName` as missing, and uses this state for the next question.

### Scenario 3: Advanced mode updates required fields

The owner includes advanced mode and sets the required fields `first_name` and `last_name`. The client says "John Smith." System systemoffers LLM-assisted candidates or heuristic candidates, validates them with backend logic and maintains validated candidatesvalues in `ChatSessionFieldValues`.

### Scenario 4: Business JSON is not contaminated by runtime metadata

In any mode, custom JSON contains only the requested business fields. Internal metadata is used for orchestration but is not added to business JSON.

### Scenario 5: Current State Influences the Next Question

The customer has already reported `firstName = John`, but the name is unknown. When the next answer is answered, the assistant receives the current structured state and the missing metadata, so asks the surname rather than repeating the name question.

### Scenario 6: Invalid JSON from the model does not break the dialogue

LLM extraction returned malformed JSON or JSON with the wrong envelope structure. The system does not delete previous business JSON, logs safe failure without PII and continues the dialogue with available transcript.

## Boundaries

As part of this feature:

- Do not add a new external integration/API export;
- Do not change sidebar/topbar/navigation;
- Do not add a separate visible extraction prompt textarea.
- Do not replace advanced required fields with prompt-only logic
- Do not store raw transcript or PII-heavy extracted data in structured logs.
- Do not use EF migrations, all schema changes go through the `Database` project.

## Data and storage

Describe storage for the current structured state:

- simple mode: keep business JSON separate from the final summary or explicitly rethink an existing `ChatSessionSummaries.SummaryJson`
- internal metadata: Keep it separate from business JSON if persistence is required.
- Advanced mode: Continue to use `ChatSessionFieldValues`
- Transcript remains the source of truth.

If a new table or new columns are required, schema diff must be additive and described through the `Database` project.

The preferred direction for planning is not to mix the final summary and the current structured state. If only temporarilyusing the existing `ChatSessionSummaries` table, spec/plan must explicitly fix the field semantics so that `SummaryJson` does not meanboth final summary and current business JSON without distinguishable status.

## Observability

Log safe lifecycle events:

- structured collection requested;
- structured collection completed;
- structured collection failed;
- invalid JSON from provider;
- internal metadata stripped or rejected;
- fields updated count;
- missing fields count.

Logs should not contain raw transcript, full contact details, full business JSON, secrets or provider keys.

## Checks

Need backend tests for:

- simple mode updates structured JSON after each client message;
- partial simple data keeps unknown fields null;
- simple business JSON does not contain internal metadata fields;
- invalid provider JSON is handled safely;
- previous business JSON is preserved when extraction fails;
- service strips or rejects internal metadata inside business JSON;
- advanced mode updates `ChatSessionFieldValues`;
- advanced LLM candidates are validated before persistence;
- current structured state is included in assistant prompt;
- current structured state affects the next assistant question;
- `GenerateSummaryAsync` is not required for per-step structured data collection.

If you change the UI or display the current structured state in Portal, add/update Playwright UI tests to `Portal.UiTests` through the general `UiBrowserLauncher`.

## Related material

- `docs/Feature-Backlog.md`: FB-027
- `docs/Product.Name-BRD.md`: AI dialogue engine, transcript, collected data, ZZXPH1Z groundwork
- `specs/FB-008-ai-dialog-engine`
- `specs/FB-024-simple-ai-advanced`
