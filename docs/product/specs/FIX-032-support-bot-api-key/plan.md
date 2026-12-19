# FIX-032 Support bot API key override

** Branch**: `FIX-032-support-bot-api-key` | **Date**: 2026-06-14 | ** Specification**: `specs/FIX-032-support-bot-api-key/spec.md`
**Input data**: owner request to implement separate `Bot__ApiKey` after LiteLLM/RAG diagnostics.

## Summary

Add a support-bot-specific API key override so `BotOptionsResolver` prefers `Bot__ApiKey`/`Bot:ApiKey` for support chat while preserving fallback to `LiteLlm__ApiKey`. Document the new secret placeholder in Portal and compose env examples and keep real values only in ignored runtime env files.

## Technical context

**Language/version**: C# / .NET 8
**Basic dependencies**: ASP.NET Core MVC, IConfiguration, DotNetEnv, xUnit/FluentAssertions, Playwright UI smoke
**Warehouse**: runtime environment variables only; no DB persistence
**Testing**: `Portal.Tests` config resolver tests plus nearest `Portal.UiTests` `/Chats` smoke
**Target platform**: ASP.NET Core MVC
**Type of project**: modular monolith
**Productivity objectives**: no runtime overhead beyond configuration lookup
**Limitations**: no hardcoded secrets, no change to general LiteLLM AI key/model/base URL behavior, no DB/schema change
**Scale/volume**: `BotOptionsResolver`, secret constants, env examples, resolver tests, nearest UI diagnostic

## Constitutional review

- **Architecture of MVC/Razor**: PASS, scoped backend configuration resolver change.
- **BRD Product.Name counted**: PASS, supports LiteLLM-backed support bot.
- **Feature Backlog item selected**: NOT APPLICABLE, bugfix linked to `FB-046`.
- **Feature Backlog Closeout Planned**: NOT APPLICABLE.
- **Bug Backlog item selected for bugfix**: PASS, `FIX-032`.
- **Spec/branch naming complies with FB/FIX rule n**: PASS, `FIX-032-support-bot-api-key`.
- **Dedicated git branch created for bugfix**: PASS, current branch is `FIX-032-support-bot-api-key`.
- **Final commit for bugfix scheduled**: PASS, `fix(FIX-032): support-bot-api-key`.
- **MVP/US market/out-of-scope checked**: PASS.
- **UI/navigation agreed to plan**: PASS, no UI change.
- **Visual style of INSPINIA/Bootstrap/Font Awesome saved**: NOT APPLICABLE.
- **Portal UI Conventions Complied with**: NOT APPLICABLE.
- **UILib examples reviewed for UI/navigation**: NOT APPLICABLE, no UI design change.
- **UI tests for UI changes scheduled**: PASS, nearest UI smoke trace only.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS, backend fail plus nearest UI diagnostic.
- **Post-fix UI regression scheduled for bugfix**: PASS.
- **Playwright browser-launch contract saved**: PASS, UI diagnostic uses `UiBrowserLauncher`.
- **No accidental complication/distributed components**: PASS.
- **Security/config/data Rules Complied with**: PASS, tracked files only placeholders.
- **`.env.example` Updated for New Connections/Integrations**: PASS, planned for `Bot__ApiKey`.
- **Database Project: Source of Truth for Schema**: NOT APPLICABLE.
- **Business settings/tariffs are stored in the database**: NOT APPLICABLE, bootstrap secret exception.
- **Schema sync with remote target database planned**: NOT APPLICABLE.
- **EF Core Models and Database Project aligned**: NOT APPLICABLE.
- **Logging and error handling planned**: PASS, no secret logging.
- **Runtime service debug panel applied correctly**: NOT APPLICABLE.
- **Tests/tests added or scheduled**: PASS.
- **Documentation and specifications in Russian**: PASS.

## Structure of the project

### Documentation of this feature

```text
specs/FIX-032-support-bot-api-key/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md
```

### Source code

```text
Portal/Configuration/SecretConfiguration.cs
Portal/Services/SupportChat/BotOptionsResolver.cs
Portal.Tests/Configuration/LiteLlmConfigurationTests.cs
Portal.Tests/Configuration/EnvConfigurationTests.cs
Portal.UiTests/FIX-032-support-bot-api-key.cs
Portal/.env.example
Util/.env.portal.example
docs/Bug-Backlog.md
```

**Decision on structure**: keep general LiteLLM resolver untouched; support bot receives its own optional secret override in the existing support chat options resolver.

## Phase 0: Research

- Direct LiteLLM diagnostics showed minimal and Portal-like request shapes return the RAG secret phrase with master key.
- Current `BotOptionsResolver` reads `Bot__BaseUrl`/`Bot__Model`, but API key only from `LiteLlm__ApiKey`.
- Decision: add `Bot__ApiKey` as a support-bot-specific secret override, preserving fallback to `LiteLlm__ApiKey`.

## Phase 1: Design

**Data model**: no EF/Database model changes.

**Contracts**:
- `Bot__ApiKey` / `Bot:ApiKey` wins for `BotOptions.ApiKey`.
- Blank/missing `Bot__ApiKey` falls back to `LiteLlm__ApiKey`.
- General LiteLLM AI flows keep using `LiteLlm__ApiKey`.
- Tracked env examples include only placeholders.

**Quick start/checkout**: see `quickstart.md`.

**Backlog closeout**: Bug Backlog `FIX-032` closes only after pre/post backend evidence, UI smoke, build, env no-secret check and commit.

**Agent context**: update `AGENTS.md` to reference this plan while active.
