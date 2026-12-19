# Bugfix specification: FIX-094 Remove prompt section version

**Feature Branch**: `FIX-094-remove-prompt-section-version`  
**Created.**: 2026-08-14  
**Status**: Draft  
**Input description**: Remove `prompt_section_version` and its value from prompt blocks and remove version marker support from parser; no versioning of these blocks is expected.

## Purpose and boundaries

- **Purpose of the user script**: Remove the unnecessary machine-readable version marker from the runtime prompt contract, so that the system prompts and parser reflect the current MVP contract without section versioning.
- **Outside the region**: `Extraction rules`, `Dialog Settings`, calendar intention marker, Quick Setup flows, schema/database migrations, cleanup owner-authored user templates in customer databases.
- **User roles affected**: Authorized Portal owner indirectly via Chat Templates/System Templates; ChatWebApp visitors indirectly through stable runtime prompts.
- **BRD compliance**: `docs/Product.Name-BRD.md`, MVP AI chat configuration and reliable runtime behavior.
- **backlog correspondence**: associated with `FB-053: Single prompt orchestration`; bugfix tracked as `FIX-094`.
- **Backlog closeout**: Not applicable.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md` item `FIX-094`, open until pre/post trace, backend tests, build/no-schema checks and commit.
- **Git workflow**: Dedicated branch `FIX-094-remove-prompt-section-version` is created prior to changing Bug Backlog/spec/tests/production- code; final commit is mandatory.
- **MVP/US market/out-of-scope check**: Cleanup simplifies the current MVP contract and avoids implying unsupported versioning.

## Current defect

- **Observable behavior**: `ChatRuntimePromptDeclarationParser` parses `prompt_section_version`, defaults to `legacy-fallback`, and `ChatRuntimePromptContractBuilder` emits it into `prompt_declarations`; docs/sample/tests still mention `fb053-runtime-v1`.
- **Expected behaviour**: runtime declarations contain only fields used for deterministic behavior: service whitelist, required fields, structured business fields and aliases. Unknown JSON properties such as legacy `prompt_section_version` are ignored.
- **Reproducibility**: Whenever parser processes prompts containing the marker or builds runtime state context.
- **Influence on the user/business**: docs and prompts imply an unsupported versioned contract; future templates may cargo-cult a meaningless field.
- **Probable area of failure**: `Portal/Services/ChatAi/ChatRuntimePromptDeclarationParser.cs`, `ChatRuntimePromptContractBuilder.cs`, FB-053/FIX tests and prompt docs.
- **Pre-fix UI evidence**: `Portal.UiTests/FIX-094-remove-prompt-section-version.cs`, filter `FullyQualifiedName~FIX_094_remove_prompt_section_version`; diagnostic smoke opens Chat Templates Create and confirms System Template selection still renders prompt content without the version marker. There is no direct UI failure because the defect is a runtime parser/docs contract.

## UI, navigation and coordination

- **Pages affected**: `Chat Templates -> Create` diagnostic only; no production UI change.
- **Shapes affected**: no production form change.
- **Affected tables/lists**: no production table/list change.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: Nope.
- **Selected and agreed decision**: nearest UI diagnostic smoke through existing Chat Templates Create flow.
- **UILib reference examples**: Not applicable; UI is not changed.
- **Component style**: existing Razor/Bootstrap UI remains unchanged.
- **Portal UI Conventions**: Not applicable.

## User scenarios and verification

### User history 1 - Runtime contract without version marker (Priority: P1)

Portal owner and maintainers should see prompts/docs/tests that do not require a meaningless `prompt_section_version`, while runtime parsing keeps existing deterministic fields.

**Why is this a priority?**: this is the requested defect and prevents misleading prompt authoring.

**Independent verification**: focused backend tests parse prompts with/without legacy marker and verify runtime context no longer contains version data.

**Acceptance scenarios**:

1. **Dano.** prompt JSON containing `allowed_services`, `required_booking_fields` and `business_data`, ** when** parser runs, **then** declarations containing those fields and no version property exists.
2. **Dano.** legacy prompt JSON containing `prompt_section_version`, ** when** parser runs, **then** legacy property is ignored and does not appear in runtime state context.

### Border cases

- Existing stored prompts that still include `prompt_section_version` must not fail parsing.
- Prompts with multiple JSON objects must still merge supported declarations.
- Empty prompts must still receive current fallback required booking fields.

## Requirements

### Functional requirements

- **FR-001**: Parser MUST remove `PromptSectionVersion` from `MachineReadablePromptDeclarations`.
- **FR-002**: Parser MUST ignore `prompt_section_version` when it appears in legacy prompt JSON.
- **FR-003**: Runtime state context MUST NOT emit `PromptSectionVersion`, `prompt_section_version`, `legacy-fallback` or `fb053-runtime-v1`.
- **FR-004**: Docs, sample prompts and regression tests MUST stop using `prompt_section_version`.
- **FR-005**: Supported declaration parsing for services, required fields, structured business fields and aliases MUST remain unchanged.

### Authorization and security

- **AUTH-001**: No authorization changes.
- **AUTH-002**: No POST/state-changing UI changes.
- **AUTH-003**: Identity APIs unchanged.

### Data and models

- **Substances**: runtime-only `MachineReadablePromptDeclarations`.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: existing MS SQL data unchanged.
- **Business settings/tariffs/limits**: Nope.
- **File configuration**: Nope.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **SQL security bindings: not applicable.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: separate DB cleanup script may remove legacy markers from stored templates if owner requests
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: Not applicable.
- **Checking plan after schema sync**: Not applicable.

## Observations and errors

- **Logated events**: no new logs.
- **Runtime service debug panel**: Not used.
- **User errors**: no user-facing error changes.
- **Developer/operational errors**: compile/backend tests verify contract.

## Criteria for success

### Measurable results

- **SC-001**: `rg "prompt_section_version|PromptSectionVersion|fb053-runtime-v1|legacy-fallback"` finds no runtime parser/docs/test references except historical FIX-094 evidence if any.
- **SC-002**: Focused backend parser/runtime tests pass.
- **SC-003**: Pre/post UI diagnostic trace recorded and post-fix trace passes.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore` and `dotnet build Portal.UiTests/Portal.UiTests.csproj --no-restore`.
- **Backend checks**: focused `Portal.Tests` filter covering `FIX046|FB053` parser/runtime contract tests.
- **UI checks**: diagnostic `Portal.UiTests/FIX-094-remove-prompt-section-version.cs` through shared `UiBrowserLauncher`.
- **Pre-fix UI Verification for Bugfix**: run filter `FullyQualifiedName~FIX_094_remove_prompt_section_version` before production code changes and record diagnostic result.
- **Post-fix UI Verification for Bugfix**: rerun same filter after production code/docs/tests changes.
- **Git branch/commit for bugfix**: branch `FIX-094-remove-prompt-section-version`; final commit `fix(FIX-094): remove prompt section version`.
- **Launching UI tests**: standard `/Chats` readiness check, compose through `Util/docker-compose.yml` if needed, then `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_094_remove_prompt_section_version`.
- **Testing `.env.example`**: Not applicable.
- **Database checks**: no schema changes; Database.sqlproj build not required.
- **Feature Backlog Closeout**: Not applicable.

## Assumptions

- Existing stored prompts may temporarily contain `prompt_section_version`; ignoring unknown JSON properties is sufficient for runtime compatibility.
- No versioned prompt-section migration is planned.
- Cleanup of remote/customer DB prompt text is a separate data operation, not required for this parser fix.
