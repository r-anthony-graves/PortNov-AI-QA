# Research: FIX-003 structured extraction JSON failures

## Decision: Syntactic cleanup before parsing envelope

**Selected**: Before `ParseEnvelope`, perform a local cleanup provider response: trim, removal markdown code fences, thenRemove the first balanced top-level JSON object. If the net response is already a JSON object, it goes directly to the JSON object.envelope validation.

**Rationale: The defect is caused by the LLM being able to return a valid envelope with formatted noise around the object.Syntactic cleanup eliminates this class of errors without changing business sense and without UI workaround.

**Alternatives considered**:

- Strictly prompt-only: not enough, because the provider can break the format even with strict instructions.
- Parsing assistant transcript in UI: Rejected spec as workaround, violates separation persisted state vs transcript.
- Use permissive JSON repair, which corrects values: rejected because it can invent or change business values.

## Decision: Cleanup doesn't change business sense

**Selected**: cleanup should not fix JSON tokens, add fields, change null/string values, guess missingfields or restore malformed JSON. whitespace/fence stripping and balanced object extraction.

**Rationale**: provider output is untrusted; system must not invent client-provided facts. Business correctness is more important than aggressive recovery.

**Alternatives considered**:

- Automatically repair trailing commas/single quotes: risk of hidden semantic changes and unstable edge cases.
- Re-inquire LLM in case of parse failure: a separate latency/retry policy is not agreed and goes beyond the scope of FIX-003.

## Decision: Previous successful state is saved when failing

**Selected**: parse/envelope/provider failures mark `ChatSessionStructuredDataState.Status = Failed`, update `LastClientMessageId`, `FailedUtc`, `ErrorCode`, `ErrorMessageSafe`, but preserve previous `BusinessDataJson`.

**Rationale**: User damage to the current bug is due to the loss/stop of current collected fields. Safe failure must be monotonic with respect to persistent business data.

**Alternatives considered**:

- Clean the state with failed extraction: rejected, exacerbates the defect.
- Leave `Status = Completed` in case of failure: reduces observability and hides the operational issue.

## Decision: Prompt hardening without anchor values

*Selected**: `StructuredDataCollectionPromptBuilder` must require one JSON object without markdown/prose/comments and use full transcript plus immediatelypreceding assistant question for short answers. Format examples should be schema-agnostic placeholders.not names/phones/emails.Z

*Rationale: Specific examples such as name, phone or email can become anchor values and contaminate extraction. Real schema should only come from user `Extraction rules`.

**Alternatives considered**:

- Add a realistic example with personal data: Increases anchoring risk.
- Hardcode firstName/lastName/email as universal schema: violates simple-mode generic extraction rules.

## Decision: Bounded redacted response-shape preview

**Selected**: For parse failure log error code, session id, client message id, technical context and boundedRedacted response-shape preview in all environments. Full raw LLM response is not logged; email/phone-like tokens are masked.

**Rationale: Production diagnosis should be possible without access to full raw response and without excessive PII. The option is fixed by clarification 2026-05-11.

**Alternatives considered**:

- Preview only in Development: safer, but production incidents remain almost undiagnosed.
- Full raw response in secure logs: Violates PII-minimization and spec constraints.
- Environment flag for preview: An extra configuration for a narrow bugfix, `.env.example` would have to be expanded without need.

## Decision: UI trace via separate FIX003 Playwright file

**Selected**: add `Portal.UiTests/FIX-003-structured-extraction-json-failures.cs`, which uses `UiBrowserLauncher`, passes public ChatWebApp simple link with short answersand check Portal Sessions ZZXPH2ZZ/diagnostic state. The first launch before production code changes should fix the expectedfail/diagnostic result, the second after fix must pass.

**Rationale**: constitution requires pre/post UI trace for `FIX-XXX`; existing `FB-027` UI tests cover happy path but not specific JSON wrapping failure.

**Alternatives considered**:

- Backend tests only: not enough for `/speckit.fix`.
- Reuse `FB-027` test class: mixes feature-specific trace and complicates filtering `FullyQualifiedName~FIX003`.

## Decision: Database/schema no changes

**Selected**: use existing `ChatSessionStructuredDataStates` fields; no Database project changes, no EF model changes, no schema compare/sync.

**Rationale**: bug is runtime parsing/prompt/diagnostics, not persistence schema.

**Alternatives considered**:

- Add column for raw response/preview: rejected due to PII/security risk and unnecessary scheme.
- Persist diagnostic preview: Not required for user outcome and increases retention risk.
