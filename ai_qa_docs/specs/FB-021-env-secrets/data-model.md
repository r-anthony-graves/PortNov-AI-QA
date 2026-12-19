# Data Model: Standard Secret Management through.env

## Overview

FB-021 does not add business entities, spreadsheets, EF Core models or Database project.
objects. The feature model consists of configuration keys, validation rules and
runtime-secret classification.

## Configuration Keys

### PortalDatabaseConnection

- **Key**: `ConnectionStrings__DefaultConnection`
- **Maps to**: `ConnectionStrings:DefaultConnection`
- **Required**: Yes for Portal flows that use `ApplicationDbContext`
- **Secret**: Yes, if the connection string contains password, token or managed
  identity credential
- **Allowed in tracked files**: No real value; only placeholder in
  `.env.example`
- **Validation**:
  - meaning is not empty;
  - The missing value results in a clear configuration error.
  - error/log output does not contain a full connection string or password.

### LiteLlmApiKey

- **Key**: `LiteLlm__ApiKey`
- **Maps to**: `LiteLlm:ApiKey`
- **Required**: Yes, LiteLLM streaming/orchestration flow
- *Secret**: Yes
- **Allowed in tracked files**: No, only placeholder in `.env.example`
- **Validation**:
  - meaning is not empty;
  - The missing key makes LiteLLM provider unusable with safe diagnostic.
  - authorization header and key value are never logged.

### LiteLlmBaseUrl

- **Key**: `LiteLlm__BaseUrl`
- **Maps to**: `LiteLlm:BaseUrl`
- **Required: Not if the secure non-secret default is set in code/database
- **Secret**: No
- **Allowed in tracked files**: Yes, if the value does not contain credentials
- **Validation**: if supplied, must be a valid URI.

### LiteLlmModel

- **Key**: `LiteLlm__Model`
- **Maps to**: `LiteLlm:Model`
- **Required: Not if the secure non-secret default is set in code/database
- **Secret**: No
- **Allowed in tracked files**: Yes
- **Validation**: if supplied, must be non-empty.

### ElasticsearchSinkUri

- **Key**: `Serilog__Elasticsearch__Uri`
- **Maps to**: `Serilog:Elasticsearch:Uri`
- **Required**: No for Local Development Startup
- **Secret**: Yes, if the URI contains credentials
- **Allowed in tracked files**: No real credential-bearing URI; placeholder
  only
- **Validation**:
  - If not, the console logging remains enabled.
  - URI must parse successfully before enabling sink
  - startup/log messages do not echo credential-bearing URI.

### GoogleOAuthClientId

- **Key**: `Authentication__Google__ClientId`
- **Maps to**: `Authentication:Google:ClientId`
- **Required**: No; Google auth is only enabled if id and secret are specified
- **Secret**: Not usually, but should not contain private credential
- **Allowed in tracked files**: Placeholder only unless owner explicitly marks a
  public non-secret value as safe
- **Validation**: Google auth registration is skipped unless id and secret are
  both non-empty.

### GoogleOAuthClientSecret

- **Key**: `Authentication__Google__ClientSecret`
- **Maps to**: `Authentication:Google:ClientSecret`
- **Required**: No, required only when Google auth is enabled
- *Secret**: Yes
- **Allowed in tracked files**: No; placeholder only
- **Validation**: not logged; Google auth skipped when missing.

## State Transitions

### Startup configuration

1. Process environment and user secrets are available.
2. In local/development startup, `.env` is loaded with no-clobber semantics.
3. ASP.NET Core configuration is read.
4. Required configuration for registered flows is validated.
5. Services are registered only with safe values or disabled/skipped when
   optional configuration is absent.

### Runtime missing secret

1. Dependent flow requests configuration.
2. Required key is absent or whitespace.
3. Flow fails with safe configuration error.
4. Serilog records variable/section name and affected service, not secret value.

## Relationships

- `Portal` owns DB connection and LiteLLM secret consumption.
- `ChatWebApp` does not call LiteLLM directly and must not require
  `LiteLlm__ApiKey`.
- `Util/docker-compose.yml` passes `ConnectionStrings__DefaultConnection` to
  both `portal` and `chatwebapp`; it passes `LiteLlm__ApiKey`,
  `LiteLlm__BaseUrl`, and `LiteLlm__Model` only to `portal`.
- MS SQL remains the source for business/provider settings; `.env` is only for
  bootstrap credentials and environment-specific secrets.

## Database Impact

- **Database project objects**: None.
- **Schema diff**: None.
- **Backfill/data migration**: None.
- **Remote schema sync**: Not applicable.
