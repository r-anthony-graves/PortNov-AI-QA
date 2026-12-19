# bugfix specification: FIX-032 Support bot API key override

**Feature Branch**: `FIX-032-support-bot-api-key`
**Created.**: 2026-06-14
**Status**: Complete
**Input description**: Implement the first RAG diagnosis option: Do not change the current LiteLlm  ApiKey, instead declare a separate Bot  ApiKey key for support bot.

## Purpose and boundaries

- **Purpose of the user script**: support chat must access LiteLLM/RAG with a separate support-bot API key when the common `LiteLlm__ApiKey` does not have the necessary tool/vector-store permissions.
- **Outside the region**: Do not change the current `LiteLlm__ApiKey`, do not hardcode real keys in tracked files, do not change LiteLLM route, pgvector contents, frontend UI or RAG payload shape.
- **User roles affected**: Authorized Portal user using support chat.
- **BRD compliance**: `docs/Product.Name-BRD.md`, support bot via LiteLLM/RAG for MVP assistance.
- **backlog correspondence**: associated with 'ZFB-046: RAG support bot'; a separate bugfix `FIX-032`.
- **Backlog closeout**: Not applicable.
- **Bug Backlog Compliance**: `docs/Bug-Backlog.md` item `FIX-032`, status open, report source - diagnostics after minimal direct LiteLLM curl succeeds with master key while Portal support chat does not retrieve RAG answer.
- **Git workflow**: Dedicated branch `FIX-032-support-bot-api-key` is created prior to changing Bug Backlog/spec/tests/production- code; final commit is mandatory.
- **MVP/US market/out-of-scope check**: bootstrap runtime secret separation is permitted for LiteLLM/support bot configuration; no business settings move to files.

## Current defect

- **Observable behavior**: A direct request to `model=support` with `file_search` and master key returns the RAG secret phrase, but Portal support chat with the current runtime key responds that it does not have access to tools.
- **Expected behaviour**: Portal support bot can use `Bot__ApiKey` when present, while other LiteLLM-backed flows continue using `LiteLlm__ApiKey`.
- **Reproducibility**: LiteLLM virtual key permissions; diagnostic comparison showed request shape works with master key.
- **Influence on the user/business**: support chat may not receive RAG context despite correct endpoint/model/tools, so support answers are incomplete.
- **Probable area of failure**: `Portal/Services/SupportChat/BotOptionsResolver.cs` currently resolves API key only from `LiteLlm__ApiKey`.
- **Pre-fix UI evidence**: backend unit test `SupportBotResolver_PrefersBotApiKeyOverLiteLlmApiKey` should fail before resolver change; nearest UI diagnostic smoke trace in `Portal.UiTests/FIX-032-support-bot-api-key.cs` verifies support chat widget route/render still works because the defect is backend runtime configuration rather than a deterministic browser UI assertion.

## UI, navigation and coordination

- **Pages affected**: `/Chats` only for nearest UI smoke; no UI behavior/markup change.
- **Shapes affected**: existing support chat form unchanged.
- **Affected tables/lists**: Nope.
- **Changes to sidebar/topbar/breadcrumbs/profile/search**: Nope.
- **UI alternatives that require harmonization**: Nope.
- **Selected and agreed decision**: no UI change; backend config split only.
- **UILib reference examples**: not applicable; existing `UILib/chat_view.html` support chat reference remains unchanged.
- **Component style**: existing INSPINIA/Bootstrap/Font Awesome support chat widget unchanged.
- **Portal UI Conventions**: notifications/tabs/confirmation dialog not applicable.

## User scenarios and verification

### User Story 1 - Separate support bot key (Priority: P1)

The runtime configuration administrator specifies `Bot__ApiKey` for support bot without changing the overall `LiteLlm__ApiKey`. Support chat uses this key for LiteLLM request.

**Why is this a priority?**: This allows you to give support bot access to ZZXPH0ZZ/ZZXPH1ZZ permissions without the risk of breaking other LiteLLM flows.

**Independent verification**: unit test resolves configuration with both keys and asserts `Bot__ApiKey` wins for `BotOptions.ApiKey`.

**Acceptance scenarios**:

1. **Dano.** given by `Bot__ApiKey` and `LiteLlm__ApiKey`, ** when** support bot options resolve, **then** `ApiKey` is taken from `Bot__ApiKey`.
2. **Dano.** `Bot__ApiKey` is not specified, ** when** support bot options resolve, **then** existing fallback to `LiteLlm__ApiKey` remains.
3. **Dano.** documentation/env examples are read by operator, ** when** configuring support bot, **then ** `Bot__ApiKey` is documented as optional secret override without real secret values in tracked files.

### Border cases

- Blank `Bot__ApiKey` should not disable existing fallback to `LiteLlm__ApiKey`.
- Missing both keys should keep the existing safe "provider configuration missing" path.
- Real key values must stay only in ignored/runtime env files.

## Requirements

### Functional requirements

- **FR-001**: Support bot resolver MUST read optional secret `Bot__ApiKey` / `Bot:ApiKey`.
- **FR-002**: `Bot__ApiKey` MUST take precedence over `LiteLlm__ApiKey` only for support bot options.
- If `Bot__ApiKey` is absent or blank, support bot MUST fall back to existing `LiteLlm__ApiKey`.
- **FR-004**: Existing `Bot__BaseUrl`, `Bot__Model`, `LiteLlm__BaseUrl` fallback and default `support` model behavior MUST remain unchanged.
- **FR-005**: `.env.example` and `Util/.env.portal.example` MUST document `Bot__ApiKey` as a secret placeholder without real keys.

### Authorization and security

- **AUTH-001**: The widget remains available only to authenticated users through `_SupportChatWidget`.
- **AUTH-002**: Existing support chat POST/anti-forgery behavior unchanged.
- **AUTH-003**: No key value may be logged or committed in tracked files; logging remains boolean `HasApiKey` only.

### Data and models

- **Substances**: no persisted business entities.
- **Changes to ApplicationDbContext/EF Core models**: Nope.
- **Source of business data**: not applicable.
- **Business settings/tariffs/limits**: Nope.
- **File configuration**: add optional secret bootstrap variable `Bot__ApiKey=<support-bot-api-key>` to examples; real value may be set in ignored local/runtime env files.

### Database and Database Project

- **Affected Database Project Objects**: Nope.
- **Expected schema diff**: Nope.
- **Transfer/backfill/cleanup of data**: Nope.
- **Risks of deleting/changing existing data**: Nope.
- **Remote target database for sync**: Not applicable.
- **Checking plan after schema sync**: Not applicable.

## Observations and errors

- **Logated events**: no new secret-bearing logs; existing configuration missing/provider failure logs remain sanitized.
- **Runtime service debug panel**: Not used.
- **User errors**: existing support chat unavailable message unchanged if config is still missing/invalid.
- **Developer/operational errors**: unit tests cover resolver precedence; env examples document the new override.

## Criteria for success

- **SC-001**: Pre-fix backend test fails because resolver ignores `Bot__ApiKey`.
- **SC-002**: Post-fix backend tests pass for `Bot__ApiKey` precedence and `LiteLlm__ApiKey` fallback.
- **SC-003**: Nearest UI diagnostic trace for `/Chats` support widget passes before/after because UI surface is unchanged.
- **SC-004**: Tracked files contain only placeholders for `Bot__ApiKey`, no real `sk-` values.

## Verification plan

- **Minimum local inspection**: `dotnet build Portal/Portal.csproj --no-restore`.
- **Backend checks**: `dotnet test Portal.Tests/Portal.Tests.csproj --filter FullyQualifiedName~LiteLlmConfigurationTests`.
- **UI checks**: `Portal.UiTests/FIX-032-support-bot-api-key.cs`, filter `FullyQualifiedName~FIX_032_support_bot_api_key`, nearest `/Chats` support chat smoke trace.
- **Pre-fix UI Verification for Bugfix**: run nearest UI diagnostic trace; backend fail carries deterministic defect reproduction.
- **Post-fix UI Verification for Bugfix**: rerun same UI smoke after fix.
- **Git branch/commit for bugfix**: final commit on `FIX-032-support-bot-api-key`, message `fix(FIX-032): support-bot-api-key`.
- **Launching UI tests**: standard `/Chats` readiness and compose/local fallback flow.
- **Testing `.env.example`**: verify `Portal/.env.example` and `Util/.env.portal.example` contain `Bot__ApiKey=<support-bot-api-key>` and no real secrets.
- **Database checks**: schema/data changes not applicable.
- **Feature Backlog Closeout**: Not applicable.

## Assumptions

- `Bot__ApiKey` is a support-bot-specific LiteLLM virtual/master key and may differ from the general AI `LiteLlm__ApiKey`.
- `LiteLlm__ApiKey` remains the default fallback for backwards compatibility.
- Real local env values are ignored by git and must not be staged.
