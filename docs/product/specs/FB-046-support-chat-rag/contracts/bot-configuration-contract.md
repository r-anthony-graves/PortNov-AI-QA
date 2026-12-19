# Contract: Bot Configuration

## Variables

| Variable | Required | Secret | Default/Fallback | Notes |
|----------|----------|--------|------------------|-------|
| `Bot__BaseUrl` | No | No | Falls back to `LiteLlm__BaseUrl`; documented value `http://192.168.0.234:4000`. | Base URL only; implementation appends `/v1/chat/completions` when needed. |
| `Bot__Model` | No | No | `support` | Used for support bot request `model`; do not use `LiteLlm__Model` for support bot. |
| `LiteLlm__ApiKey` | Yes for real provider calls | Yes | None | Existing server-side LiteLLM secret. |
| `LiteLlm__BaseUrl` | Existing optional fallback | No | Existing project default/fallback | Used only if `Bot__BaseUrl` is absent/empty. |

## Required Documentation Updates

Update:

- `Portal/.env.example`
- `Util/.env.portal.example`

Expected safe entries:

```env
# Optional support bot overrides. Non-secret.
Bot__BaseUrl=http://192.168.0.234:4000
Bot__Model=support
```

Do not add real API keys or secrets.

## Validation

- `Bot__BaseUrl`, after fallback, must be an absolute HTTP/HTTPS URI.
- Normalize trailing slash before appending `/v1/chat/completions`.
- `Bot__Model` must be non-empty; safe default is `support`.
- Missing `LiteLlm__ApiKey` makes real provider calls unusable and must produce a safe diagnostic/error path.

## Logging

Allowed:

- presence/missing status of non-secret config;
- normalized host name or category if needed for diagnostics;
- model name `support`;
- endpoint path category.

Forbidden:

- `LiteLlm__ApiKey` value;
- authorization header;
- full raw request/response payloads;
- full `current_page`.
