# Data Model: Settings, tariffs and limits in the database

## Schema Placement

All FB-002 objects are located in the `dbo` scheme. The `chat` scheme is not used for tariffs, limits, provider/runtime settings and link generation rules because it is only for data directly related to chat messages/sessions.

## Plan

**Appointment**: Product.Name tariff plan.

**Field**:

- `Id`: surrogate key.
- `Code`: stable code, e.g. `Free`, `Basic`, `Gold`; unique.
- `Name`: The map name.
- `IsActive`: Is the plan used for runtime?
- `SortOrder`: Display/check order.
- `CreatedAtUtc`, `UpdatedAtUtc`: audit-friendly timestamps.

**Rules**:

- There can be no two active plans with the same `Code`.
- Prices of paid tariffs are not fixed in FB-002.

## PlanLimit

**Appointment**: numerical quotas and plan limits.

**Field**:

- `Id`
- `PlanId`
- `LimitKey`: e.g. `MonthlyMessages`, `ActiveChats`, `CampaignContacts`, `CampaignParallelThreads`.
- `NumericValue`
- `Unit`: e.g. `count`, `messages`, `threads`.
- `IsActive`
- `CreatedAtUtc`, `UpdatedAtUtc`

**Rules**:

- `(PlanId, LimitKey, IsActive)` must prevent double active values.
- Numeric limits should be non-negative; for active limits, the value is mandatory.

## PlanCapability

**Appointment**: availability of functions at the tariff.

**Field**:

- `Id`
- `PlanId`
- `CapabilityKey`: e.g. `SmsSending`, `WebhookExport`, `Attachments`, `CustomLink`, `ChatHistory`.
- `IsEnabled`
- `IsActive`
- `CreatedAtUtc`, `UpdatedAtUtc`

**Rules**:

- `CustomLink` is only enabled for Gold baseline data.
- `SmsSending`, `WebhookExport` disabled for Free and enabled for Basic/Gold; `Attachments` enabled for Free/Basic/Gold.

## LinkGenerationRule

**Appointment**: runtime rules for generating random/custom links.

**Field**:

- `Id`
- `RuleKey`
- `SlugLength`
- `AllowedCharacters`
- `MaxUniquenessAttempts`
- `IsActive`
- `CreatedAtUtc`, `UpdatedAtUtc`

**Rules**:

- There should be one active baseline rule for random link generation.
- `SlugLength` and `MaxUniquenessAttempts` should be positive.
- `AllowedCharacters` should not be empty.

## SystemLimit

**Appointment**: Systemic restrictions that do not belong to a single tariff.

**Field**:

- `Id`
- `LimitKey`: e.g. `MaxAttachmentSizeMb`, `MaxMessagesPerSession`, `MaxValidationRetryAttempts`.
- `NumericValue`
- `Unit`
- `IsActive`
- `CreatedAtUtc`, `UpdatedAtUtc`

**Rules**:

- No two active entries can have the same `LimitKey`.
- Numeric value must be validated by the type of restriction.

## ProviderSetting

**Appointment**: non-secret settings of SMS/email/AI/Logstash. providers

**Field**:

- `Id`
- `ProviderKey`: `Twilio`, `Email`, `AI`, `Logstash`.
- `SettingKey`
- `ValueType`: `String`, `Number`, `Boolean`, `Url`, `SecretReference`.
- `Value`
- `IsSecretReference`
- `IsActive`
- `CreatedAtUtc`, `UpdatedAtUtc`

**Rules**:

- Plaintext secrets are prohibited.
- If `IsSecretReference = true`, `Value` contains a secret source name/link, not the secret itself.
- `(ProviderKey, SettingKey)` must have no more than one active record.

## RuntimeSetting

**Appointment**: General runtime business settings that are not tied to a specific provider.

**Field**:

- `Id`
- `ScopeKey`: e.g. `Global`, `Chat`, `Campaign`, `Observability`.
- `SettingKey`
- `ValueType`
- `Value`
- `IsActive`
- `CreatedAtUtc`, `UpdatedAtUtc`

**Rules**:

- `(ScopeKey, SettingKey)` must have no more than one active record.
- The value must be validated by `ValueType` when reading.

## Relationships

- `Plan` 1:N `PlanLimit`
- `Plan` 1:N `PlanCapability`
- `ProviderSetting` and `RuntimeSetting` are independent of plans, but read the same runtime settings layer.
- `LinkGenerationRule` and `SystemLimit` are independent and have active baseline records.

## Baseline Reference Data

- `Free`: 10 monthly messages, 3 active chats, SMS disabled, webhook/export disabled, history enabled, attachments disabled, campaign contacts 5, parallel campaign threads 1.
- `Basic`: 50 monthly messages, 10 active chats, SMS enabled, webhook/export enabled, history enabled, attachments enabled, campaign contacts 30, parallel campaign threads 5.
- `Gold`: 100 monthly messages, 50 active chats, SMS enabled, webhook/export enabled, history enabled, attachments enabled, campaign contacts 150, parallel campaign threads 20, custom link enabled.
- `SystemLimit`: `MaxAttachmentSizeMb=10`, `MaxMessagesPerSession=100`, `MaxValidationRetryAttempts=3`.
- `LinkGenerationRule`: `SlugLength=10`, `AllowedCharacters=A-Z a-z 0-9`, `MaxUniquenessAttempts=5`.

## State Rules

- `IsActive = false` outputs the record from runtime use without physical deletion.
- FB-002 uses only `IsActive` and timestamps; future scheduling, ZZXPH1ZZ/ZZXPH2ZZ and individual history tables are not added.
- When multiple active values conflict for one key runtime layer, the diagnosable configuration error must return.
- In the absence of a mandatory baseline key runtime layer, the diagnosable configuration error must be returned.
