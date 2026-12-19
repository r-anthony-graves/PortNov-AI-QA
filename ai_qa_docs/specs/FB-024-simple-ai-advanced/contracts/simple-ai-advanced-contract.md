# Contract: Simple AI Prompt Sections and Advanced Mode

> **SUPERSEDED BY FB-028 (2026-05-13)**: advanced required fields, strict collection state, `ChatSessionFieldValues`, validation/retry loops and conditional branching were removed from MVP. Treat advanced-related content in this historical artifact as obsolete; new feature work must use simple prompt flow (`Dialog instructions` + `Extraction rules`) and `ChatSessionStructuredDataState` only.
## Scope

Defines externally visible Portal UI behavior and runtime business contract for FB-024. This is not a public API contract for third parties.

## Portal Template Editor

### Tabs

| Previous | New | Behavior |
|---|---|---|
| `Template` | `Template` | Main settings and single system prompt textarea |
| `Links` | `Links` | Unchanged |
| `Branches` | `Advanced` | Required fields, branch rules, and `Enable advanced features` toggle |

### Template tab

- Shows English `System prompt` textarea.
- New templates receive a default prompt containing:

```text
### Dialog instructions ###
You are a helpful intake assistant for a US-based business.
Ask one concise question at a time.
Collect the client's name, contact information, requested service, budget in USD, timeline, and important details.
Use US-friendly examples for phone numbers and dates.
When enough information is collected, summarize the request and close the conversation.

### Extraction rules ###
Create a business-facing summary from the transcript.
Extract customer name, contact information, requested service, budget, timeline, important details, missing information, and recommended next step.
Do not invent facts that are not present in the transcript.
```

### Advanced tab

- Contains `Enable advanced features`.
- Contains required fields controls.
- Contains conditional branch rules controls.
- When toggle is off:
  - existing fields/rules are visible;
  - add/edit/delete/activate/disable controls are disabled or blocked server-side;
  - explanatory English helper text is shown.
- When toggle is on:
  - required fields and branch rules are editable;
  - existing validation and confirmation dialog behavior applies.

## Prompt Section Parsing

### Markers

- `### Dialog instructions ###`
- `### Extraction rules ###`

### Rules

- Runtime must tolerate missing/malformed markers.
- Missing dialog section -> use whole prompt as dialog instructions.
- Missing extraction section -> use whole prompt as extraction guidance.
- Parser must log fallback occurrence without raw prompt body.

## Runtime Contract

### Simple mode (`AdvancedFeaturesEnabled = false`)

- Chat prompt uses guardrails + dialog instructions + transcript.
- Required field state service is not invoked.
- Branch rules are not evaluated.
- `ChatSessionFieldValues` are not created for that session.
- Completion may be based on existing simple completion behavior from AI/orchestration, but not on strict required field completion.
- After completion, summary extraction is requested.
- Summary extraction stores `ChatSessionSummary` as `Completed` or `Failed`.

### Advanced mode (`AdvancedFeaturesEnabled = true`)

- Chat prompt uses guardrails + dialog instructions + strict field state prompt.
- Required fields, validation, retry/criticality and branch rules are active.
- Strict collection takes priority over conflicting prompt collection instructions.
- Prompt tone/business context still applies when not conflicting.
- Summary extraction may be added later but does not replace strict field state for FB-024.

## Summary Extraction Output

Minimum expected business-facing structure:

```json
{
  "customer": "",
  "contact": "",
  "request": "",
  "budget": "",
  "timeline": "",
  "importantDetails": [],
  "missingInformation": [],
  "nextStep": ""
}
```

Rules:

- Do not invent missing values.
- Missing values must appear in `missingInformation`.
- Raw transcript and full summary text must not be written to structured logs.
- Failed extraction must not remove transcript or block completed chat state.

## Cleanup/Missing Data

- Old runtime chat/intake data may be cleaned as a controlled implementation step.
- Portal and ChatWebApp must not crash when old sessions/messages/field values/summaries are absent.
- Template and link management remain usable after cleanup.
