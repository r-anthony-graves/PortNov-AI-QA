# Research: Deletion of advanced scripts

## Decision: Advanced tab removed completely

**Rationale**: Owner has selected the complete removal of Advanced tab. This eliminates the user path strictly required by fields/conditional.FB-028: Simple prompt flow becomes a single MVP path.

**Alternatives considered**:

- Transitional read-only tab: rejected owner decision.
- Diagnostics-only advanced area: rejected; complicates MVP UX and requires additional auth/visibility rules.

## Decision: Branch routes/actions/services deleted, old tab references fallback to Template

**Rationale**: `ChatsController` now contains `Branches/*` POST actions and injects `IConditionalBranchRuleService`. After removing the schema objects, theseActions should not remain reachable. Existing query/hash references such as `?tab=advanced` or old `branches` must not render ablank pane; script editor should normalize unknown/removed tab to `#template-tab`.

**Alternatives considered**:

- Return 410 for branch actions: acceptable only if stale POSTs remain during refactor, but preferred final state is route removal.
- Keep service as no-op: rejected because it preserves unsupported behavior and references deleted schema.

## Decision: StructuredDataCollectionService becomes simple-only

**Rationale**: `SimplePromptStructuredDataCollector` and `ChatSessionStructuredDataStates` remain the supported structured data mechanism. `ChatSessionFieldStateService`, `FieldExtractionService`, `FieldValidationService`, `CriticalityRetryService` and branch applicability are advanced strict collection support and should be removed unless another retained simple component still needs them.

**Alternatives considered**:

- Leave advanced branch guarded by always-false flag: rejected because owner chose EF/Database removal and tests should not depend on deleted types.
- Reuse strict validation for simple JSON: rejected; simple mode is LLM prompt-based and must not recreate advanced under another name.

## Decision: Completion readiness uses simple structured state only

**Rationale**: Existing `CompletionDetectionService.CanComplete` already uses `ChatSessionStructuredDataState` for simple mode. After FB-028, advanced field completion is removed and completion detection should either be simplified into simple-only service logic or keep only simple-state checks.

**Alternatives considered**:

- Keep advanced completion path for legacy sessions: rejected because destructive schema/data removal is approved.
- Complete sessions without structured state: rejected; would change simple flow completion semantics beyond FB-028.

## Decision: Database project removes advanced objects destructively

**Rationale**: owner explicitly approved immediate removal of advanced EF/Database model/schema objects and legacy advanced data. Database project must remove table files and sqlproj includes for `ChatTemplateRequiredFields`, `ChatTemplateConditionalBranchRules`, `ChatTemplateConditionalBranchRuleFields`, `ChatSessionFieldValues`, and remove `ChatTemplates.AdvancedFeaturesEnabled`. Schema compare must be reviewed before sync.

**Alternatives considered**:

- Leave dormant schema: rejected owner decision.
- Archive legacy advanced rows before removal: rejected by spec; no archive/backfill required.

## Decision: Portal Sessions shows `Unknown` when simple business JSON unavailable

**Rationale**: clarified owner decision. If `ChatSessionStructuredDataState` is missing, pending, failed, unparseable, or has no visible business fields, Portal Sessions list/detail must display `Unknown` rather than hiding the block or falling back to transcript.

**Alternatives considered**:

- Hide collected fields panel: rejected; less explicit and harder to test.
- Transcript-only fallback in collected fields: rejected; mixes source transcript with derived structured output.

## Decision: Tests are reclassified into simple-retained vs advanced-removed

**Rationale**: many existing tests intentionally exercise advanced required fields and branch rules. They must be removed or rewritten, not left failing. FB-028 UI baseline remains the guard for simple chat; backend tests should focus on simple-only collection, dashboard `Unknown`, schema removal, no EF migrations and no lingering advanced references.

**Alternatives considered**:

- Keep old FB-024/FB-027 advanced tests skipped: rejected unless a short-lived transition is needed; skipped tests can hide unsupported behavior.
- Rename advanced tests to legacy: rejected because schema/data removal invalidates their fixtures.
