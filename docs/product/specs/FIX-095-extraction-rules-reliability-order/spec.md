# FIX-095 Extraction rules reliability order

**Feature Branch**: `FIX-095-extraction-rules-reliability-order`  
**Created.**: 2026-08-14  
**Status**: Draft  
**Input description**: "In `Extraction rules` raise the `Reliability rules` higher so that all LLM-facing instructions go before the machine-readable/structured JSON blocks."

## Purpose and boundaries

- **Purpose of the user script**: Make System Prompt templates clearer and more stable: first human/LLM instructions, then machine-readable declarations and structured data JSON.
- **Outside the region**: changing parser semantics, adding new structured fields, schema migrations, changing `Dialog Settings` marker.
- **User roles affected**: Portal owner indirectly through Chat Templates/System Templates and Quick Setup-created prompts.
- **BRD compliance**: `docs/Product.Name-BRD.md`, MVP chat configuration and reliable AI intake behavior.
- **backlog correspondence**: associated with `FB-053: Single prompt orchestration` and `FB-059: System Prompt templates`; bugfix tracked as `FIX-095`.
- **Backlog closeout**: Not applicable.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md` item `FIX-095`, open until pre/post trace, source/data cleanup, tests/builds and commit.
- **Git workflow**: dedicated branch `FIX-095-extraction-rules-reliability-order` created before Bug Backlog/spec/tests/production changes; final commit required.
- **MVP/US market/out-of-scope check**: prompt cleanup reduces ambiguity without changing product scope.

## Current defect

- **Observable behavior**: `Reliability rules` appears after `Machine-readable server declarations` and `Maintain structured business data` blocks in existing DB templates/snapshots, and sample prompt prose also appears after structured JSON.
- **Expected behaviour**: LLM-facing reliability/instruction prose is directly under `### Extraction rules ###`; machine-readable and structured data JSON follows it.
- **Reproducibility**: always for affected saved templates.
- **Influence on the user/business**: prompts are harder to audit and can encourage future templates to put human instructions after structured data.
- **Probable area of failure**: prompt body content in `docs/sample_prompt.txt`, `dbo.SystemPromptTemplates`, `dbo.ChatTemplates`, and Quick Setup snapshots.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-095-extraction-rules-reliability-order.cs`, filter `FullyQualifiedName~FIX_095_extraction_rules_reliability_order`; expected fail/diagnostic if local UI DB contains templates where reliability rules follow structured blocks.

## UI, navigation and coordination

- **Pages affected**: `Chat Templates -> Create` diagnostic only; no production UI layout change.
- **Shapes affected**: System Prompt template selector diagnostic only.
- **Affected tables/lists**: no production UI list change.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: Nope.
- **Selected and agreed decision**: nearest UI diagnostic verifies selected System Template prompt text ordering.
- **UILib reference examples**: Not applicable; UI is unchanged.
- **Component style**: existing Razor/Bootstrap UI remains unchanged.
- **Portal UI Conventions**: Not applicable.

## User scenarios and verification

### User history 1 - Ordered extraction rules (Priority: P1)

Maintainers and Portal owners should see prompts where extraction reliability instructions are before structured JSON declarations.

**Why is this a priority?**: this directly addresses the owner request and keeps prompt authoring conventions consistent.

**Independent verification**: ordering tests and UI diagnostic confirm `Reliability rules` precedes machine-readable and structured data blocks.

**Acceptance scenarios**:

1. **Dano.** a prompt with `Reliability rules`, `Machine-readable server declarations`, and structured business data JSON, ** when** the prompt is saved or displayed after cleanup, **then** reliability rules appear before the machine-readable JSON.
2. **Dano.** existing affected templates in `test` DB, ** when** cleanup runs, **then** `Reliability rules` precedes `Machine-readable server declarations` and `Maintain structured business data` in all affected rows.

### Border cases

- Prompts without `Reliability rules` remain unchanged.
- Prompts with `Dialog Settings` keep that section at the end.
- Unknown user-authored prompt text is not rewritten unless all expected markers are present.

## Requirements

### Functional requirements

- **FR-001**: Source sample prompt MUST place extraction reliability prose before machine-readable JSON blocks.
- **FR-002**: Existing `test` DB template bodies with recognized markers MUST be reordered without changing field names or JSON contents.
- **FR-003**: `Dialog Settings` MUST remain after extraction rules.
- **FR-004**: Parser/runtime behavior MUST remain unchanged.

### Authorization and security

- **AUTH-001**: No authorization changes.
- **AUTH-002**: No POST/state-changing UI changes.
- **AUTH-003**: Identity APIs unchanged.

### Data and models

- **Substances**: existing prompt body text only.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: MS SQL prompt/template rows.
- **Business settings/tariffs/limits**: Nope.
- **File configuration**: Nope.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **SQL security bindings**: Not applicable.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: one-off text cleanup for `test` DB template bodies and Quick Setup snapshots.
- **Risks of deleting/changing existing data**: low; update only recognized marker blocks and preserves JSON contents.
- **Remote target database for sync**: `test` DB on `gw-dc.digiorum.com`.
- **Checking plan after schema sync**: no schema sync; read-only counts verify no affected ordering remains.

## Observations and errors

- **Logated events**: no new app logs.
- **Runtime service debug panel**: Not used.
- **User errors**: no user-facing error changes.
- **Developer/operational errors**: quickstart records SQL affected counts and verification queries.

## Criteria for success

### Measurable results

- **SC-001**: affected source sample has `Reliability rules` before machine-readable/structured JSON.
- **SC-002**: `test` DB has zero rows where `Reliability rules` appears after `Machine-readable server declarations` or `Maintain structured business data`.
- **SC-003**: focused tests/builds and post-fix UI diagnostic pass.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore` and `dotnet build Portal.UiTests/Portal.UiTests.csproj --no-restore`.
- **Backend checks**: focused `Portal.Tests` ordering test for sample prompt.
- **UI checks**: `Portal.UiTests/FIX-095-extraction-rules-reliability-order.cs` through shared `UiBrowserLauncher`.
- **Pre-fix UI Verification for Bugfix**: run `FullyQualifiedName~FIX_095_extraction_rules_reliability_order` before cleanup/source fix.
- **Post-fix UI Verification for Bugfix**: rerun same filter after local/test DB cleanup.
- **Git branch/commit for bugfix**: branch `FIX-095-extraction-rules-reliability-order`; final commit `fix(FIX-095): order extraction reliability rules`.
- **Launching UI tests**: standard `/Chats` readiness, compose through `Util/docker-compose.yml` when needed.
- **Testing `.env.example`**: Not applicable.
- **Database checks**: no schema changes; SQL text cleanup counts recorded for `test` DB.
- **Feature Backlog Closeout**: Not applicable.

## Assumptions

- The canonical ordering is: `### Extraction rules ###`, LLM-facing reliability/instruction prose, machine-readable declarations, structured data JSON, `### Dialog Settings ###`.
- Existing prompts without all markers are left untouched.
