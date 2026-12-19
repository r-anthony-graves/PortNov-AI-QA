# Internal Contract: Link Delivery Providers

## Service Shape

`ILinkMessageDeliveryService` coordinates transport rules, provider selection, send attempt persistence and quota integration.

Suggested provider interface:

```csharp
public interface ILinkDeliveryProvider
{
    LinkMessageTransport Transport { get; }

    Task<LinkDeliveryResult> SendAsync(
        LinkDeliveryRequest request,
        CancellationToken cancellationToken = default);
}
```

`LinkDeliveryRequest`:

- `OwnerUserId`
- `ChatTemplateId`
- `ChatLinkId`
- `TemplateId`
- `Transport`
- `RecipientNormalized`
- `Subject`
- `Body`
- `PublicUrl`
- `CorrelationId`

`LinkDeliveryResult`:

- `Accepted`
- `ProviderKey`
- `ProviderMessageId`
- `FailureReasonCategory`
- `SafeUserMessage`

## Providers

### SMTP Email

- Provider key: `SmtpEmail`.
- Uses production-capable SMTP-backed implementation for MVP.
- Reads managed settings from `ProviderSettings`.
- Reads actual secrets via secret references/environment/bootstrap configuration.
- In `External` mode, sends HTML email with sanitized body through SMTP and maps SMTP accepted/failure outcomes to `LinkDeliveryResult`.
- Does not log recipient raw value or message body.

### Twilio SMS

- Provider key: `TwilioSms`.
- Uses production-capable Twilio-backed implementation.
- Requires SMS plan capability and active provider settings.
- In `External` mode, sends plain text SMS body through Twilio and maps accepted/failure outcomes to `LinkDeliveryResult`.
- Does not log phone raw value or message body.

### Local/Test

- Provider key: `LocalTest`.
- Does not send external messages.
- Returns accepted result for deterministic local/UI tests unless explicitly configured to simulate failure.
- Logs only that local/test adapter was used.
- This is the only provider/mode allowed to skip external delivery.

## Provider Settings

Managed DB-backed settings:

- enabled flags for each transport/provider.
- SMTP host, port, SSL flag, from address and secret reference setting names.
- Twilio from number and secret reference setting names.
- optional transport limits such as max SMS rendered length.

Bootstrap/environment placeholders:

- SMTP username/password secret values or secret reference targets.
- Twilio Account SID/Auth Token secret values or secret reference targets.
- local/test delivery mode selection if not DB-backed.

## Quota Contract

- Before provider call: `IQuotaService.CheckAsync(ownerUserId, QuotaKeys.MonthlyMessages, 1)`.
- After provider accepted: `IQuotaService.ConsumeAsync(ownerUserId, QuotaKeys.MonthlyMessages, 1, "LinkSend", attemptId)`.
- Provider failure before acceptance does not consume successful-send quota.

## Failure Categories

Use stable categories for logs/tests/UI mapping:

- `InvalidRecipient`
- `TemplateRenderFailed`
- `TransportDisabled`
- `QuotaBlocked`
- `ProviderConfigurationMissing`
- `ProviderRejected`
- `ProviderUnavailable`
- `DuplicateSubmit`
- `Unknown`

## Observability

Log events:

- send requested.
- transport disabled.
- quota blocked.
- provider accepted.
- provider failed.
- local/test adapter used.
- duplicate submit prevented.

Log fields:

- user id, chat template id, chat link id, template id, transport, provider key, status, failure category, attempt id.

Never log:

- raw recipient.
- full rendered subject/body.
- SMTP/Twilio credentials.
- link password or antiforgery token.
