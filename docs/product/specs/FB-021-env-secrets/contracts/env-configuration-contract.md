# Contract: Environment Configuration and `.env.example`

## Purpose

This contract defines the runtime configuration keys and sample-file obligations
for Portal secrets and integrations. It is consumed by developers, CI/review,
and implementation tasks for FB-021 and future integration features.

## Required sample file

`.env.example` MUST exist at repository root.

`.env.example` MUST:

- list every variable required for local development bootstrap;
- include optional integration variables that are supported by the current code;
- use safe placeholders only;
- include a short comment for each group or variable;
- never include real passwords, API keys, bearer tokens, connection strings with
  live credentials, or credential-bearing service URIs.

`.env` MUST remain ignored by git.

## Variables

| Variable | Required | Secret | Purpose | Placeholder |
|----------|----------|--------|---------|-------------|
| `ConnectionStrings__DefaultConnection` | Yes for data-backed Portal startup | Yes | MS SQL connection string for `ApplicationDbContext` | `Server=localhost;Database=portal;User Id=<db-user>;Password=<db-password>;Encrypt=False` |
| `LiteLlm__ApiKey` | Yes for AI/LiteLLM flows | Yes | Bearer token for LiteLLM requests | `<litellm-api-key>` |
| `LiteLlm__BaseUrl` | No | No | LiteLLM endpoint override for local/compose runs | `https://litellm.corp.ltaresearch.com` |
| `LiteLlm__Model` | No | No | LiteLLM model override for local/compose runs | `llama3` |
| `Serilog__Elasticsearch__Uri` | No | Yes if credentials are embedded | Optional Elasticsearch sink URI | `https://<user>:<password>@<host>:443` |
| `Authentication__Google__ClientId` | No | No | Enables Google OAuth when paired with secret | `<google-client-id>` |
| `Authentication__Google__ClientSecret` | No | Yes | Google OAuth client secret | `<google-client-secret>` |

## Configuration precedence

1. Real process environment variables and production secret mechanisms win.
2. User secrets may be used for local development and must not be overwritten by
   `.env`.
3. `.env` supplies missing local development values only.
4. Tracked `appsettings*.json` may contain non-secret defaults and placeholders,
   but not real secret-bearing values.

## Error behavior

- Missing `ConnectionStrings__DefaultConnection` for a DB-backed flow MUST
  produce a clear configuration error.
- Missing `LiteLlm__ApiKey` for LiteLLM flow MUST mark provider configuration as
  unusable or fail that flow with a clear configuration error.
- Optional integrations such as Elasticsearch sink and Google OAuth MAY be
  skipped when their configuration is absent.
- Errors and logs MUST mention the configuration key/section and affected
  service, but MUST NOT include the secret value or full credential-bearing URI.

## Review checks

- Search tracked files for real secret patterns before completion.
- Confirm `.env.example` includes variables added by the feature.
- Confirm `.gitignore` excludes `.env` and `.env.*` while allowing
  `.env.example`.
- Confirm `Util/docker-compose.yml` uses canonical keys from this contract and
  does not contain password-bearing fallback defaults.
- Confirm backend tests cover required secret missing behavior and safe
  diagnostics.
