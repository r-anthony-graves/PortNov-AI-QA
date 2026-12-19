# Research: Standard Secret Management through.env

## Decision: `.env` package

**Decision**: Use NuGet package `DotNetEnv` version of `3.1.1`.

**Rationale**: `DotNetEnv` is designed to boot `.env` to.NET, supports
file search via `TraversePath`, `NoClobber` mode to maintain priority
Existing environment variables and integration path for.NET configuration
including mapping `__` in `:`.

**Alternatives considered**:

- `.env` manual parsing – rejected because the user explicitly requested the package
  and manual parser increases the risk of quoting/comment handling errors.
- `Microsoft.Extensions.Configuration` without `.env` package - rejected because
  does not solve the local `.env` file workflow requirement.
- External secret store - outside scope FB-021; can be a separate production
  Hardening solution later.

## Decision: Configuration precedence

**Decision**: Real environment variables and user secrets take precedence over
local `.env`; `.env` downloads early to startup without overwriting existing ones
values.

**Rationale**: This maintains the standard production/staging behavior where
secrets are transmitted by the environment or secret store, and makes `.env` development-only
bootstrap mechanism.

**Alternatives considered**:

- `.env` always clobbers environment variables - rejected as a risk to CI
  containers and production.
- Download `.env` only manually to shell - rejected because the standard must
  Work the same for Visual Studio, CLI, and local startup.

## Decision: Canonical variable names

**Decision**: Use double highlight names for nested.NET keys:
`ConnectionStrings__DefaultConnection`, `LiteLlm__ApiKey`,
`Serilog__Elasticsearch__Uri`, `Authentication__Google__ClientId`,
`Authentication__Google__ClientSecret`.

**Rationale**: It is standard compatible with ASP.NET Core configuration binding and
Cross-platform works for environment variables.

**Alternatives considered**:

- Colon-separated keys in `.env`, such as `ConnectionStrings:DefaultConnection`
  Rejected due to poor portability for environment variables.
- Custom flat names like `PORTAL_DB_CONNECTION_STRING` - rejected because
  It will require an additional mapping layer and increase the difference between the ASP.NET Core.
  conventions.

## Decision: Database connection behavior

**Decision: Remove hardcoded fallback connection string from `ApplicationDbContext`
The absence of `ConnectionStrings:DefaultConnection` should give a clear
Configuration error without password/secret values.

**Rationale**: The current fallback contains real credentials and allows
The application silently starts with an unsafe default. It's in direct conflict with
FB-021 and the Constitution.

**Alternatives considered**:

- Leave local fallback without password - rejected because fallback hides
  Lack of mandatory configuration.
- Store local dev connection string in `appsettings.Development.json` -
  Rejected for secret-bearing values; only non-secret placeholders are allowed.

## Decision: LiteLLM secret boundary

**Decision: `LiteLlm__ApiKey` is a secret and is only taken from runtime
configuration. LiteLLM provider URL/model remains a non-secret runtime/business
settings and must not be converted to `.env` business configuration.

**Rationale**: FB-008 already shares provider settings and API key boundary:
The key should not be included in tracked files, DB seed, UI or logs; URL/model may
defaults or database-managed settings depending on implementation.

**Alternatives considered**:

- Store LiteLLM key in `ProviderSettings` - rejected for MVP secret policy,
  DB settings are business-managed and the key requires a secret.
  handling.
- Hardcode development defaults with key are prohibited.

## Decision: Serilog Elasticsearch credentials

**Decision**: Remove embedded credentials from `Portal/Program.cs`; Elasticsearch
The sink is enabled only with the safe runtime configuration and the missing sink.
Configuration should not break the local startup.

**Rationale**: Logging destination credentials are external service secret.
Local development can log into console without Elasticsearch. If it's URI
It must come via runtime configuration and `.env.example`.
placeholder.

**Alternatives considered**:

- The current hardcoded URI is prohibited.
- Making Elasticsearch mandatory for any launch is rejected because
  Local development should not depend on external logging service.

## Decision: `.env.example` governance

**Decision**: `.env.example` should be updated in the same feature that adds
new connection or integration and contain variable names, placeholders,
required/optional status and short comment without real secrets.

**Rationale**: This makes `.env.example` a live registry bootstrap.
Configuration reduces the risk that new integrations will be undocumented.

**Alternatives considered**:

- Store a list of variables only in README - rejected because sample file
  Onboarding and copy-to-local workflow.
- Document only in feature specs - rejected because runtime setup
  It requires a single entry point.

## Decision: Docker compose secret flow

**Decision**: `Util/docker-compose.yml` is included in the scope of FB-021 and must use
Canonical variables `ConnectionStrings__DefaultConnection`,
`LiteLlm__ApiKey`, `LiteLlm__BaseUrl` and `LiteLlm__Model` from runtime
environment/ZZXPH0ZZ, no secret-bearing fallback defaults.

**Rationale**: Compose is the standard way to run Portal locally.
ChatWebApp for UI tests. If the compose continues to contain DB password fallback
or alias variables such as ZZXPH0ZZ/ZZXPH1ZZ, project
It will keep the second insecure configuration path next to the new `.env` standard.

**Alternatives considered**:

- `PORTAL_DB_CONNECTION` and `LITELLM_API_KEY` only for compose
  rejected because it differs from the canonical.NET configuration keys and
  doubles onboarding surface.
- Leave current fallback connection string for convenience
  Tracked compose file would still contain real credentials.
