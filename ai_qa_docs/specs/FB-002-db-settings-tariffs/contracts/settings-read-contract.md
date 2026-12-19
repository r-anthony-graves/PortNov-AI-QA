# Contract: Runtime Settings Read

## Purpose

Internal contract for settings read layer: in FB-002 it is implemented in `Portal`, and for `ChatWebApp` it fixes compatible operations of future connection to database-backed tariffs, limits, capabilities, link rules and provider/runtime settings.

## Consumers

- `Portal`: future administrative and account scenarios, quota display/enforcement, provider diagnostics.
- `ChatWebApp`: future chat/session/link runtime scenarios; direct connection is delayed until the first chat runtime feature.
- Backend/domain services within the current Solution.

## Operations

### Get active plan

**Input**: `planCode`

**Output**:

- plan code/name/status
- active limits by key
- active capabilities by key

**Errors**:

- plan missing
- duplicate active plan code
- invalid or missing required baseline limit/capability

### Get plan limit

**Input**: `planCode`, `limitKey`

**Output**: numeric value and unit

**Errors**:

- plan missing
- limit missing
- duplicate active limit
- invalid numeric value

### Get plan capability

**Input**: `planCode`, `capabilityKey`

**Output**: boolean enabled/disabled

**Errors**:

- plan missing
- capability missing
- duplicate active capability

### Get link generation rule

**Input**: `ruleKey` or default active rule

**Output**:

- slug length
- allowed characters
- max uniqueness attempts

**Errors**:

- rule missing
- multiple active default rules
- empty allowed characters
- non-positive slug length or attempts

### Get provider setting

**Input**: `providerKey`, `settingKey`

**Output**:

- typed value for non-secret settings
- secret reference for secret-backed settings

**Errors**:

- setting missing
- duplicate active setting
- invalid value type
- attempt to expose secret as plaintext

**Optional behavior**:

- Missing or inactive optional provider settings are treated as disabled provider capabilities, not as hardcoded defaults.

### Get runtime setting

**Input**: `scopeKey`, `settingKey`

**Output**: typed value

**Errors**:

- setting missing
- duplicate active setting
- invalid value type

**Required baseline behavior**:

- Missing or inactive required baseline runtime settings return a configuration error.

## Logging Rules

- Log successful initial settings load at information/debug level without values that could expose secrets.
- Log missing/duplicate/invalid settings as configuration errors.
- Log provider secret references by key name only, never by resolved secret value.
- Do not log API keys, tokens, passwords, connection strings, client PII or full provider payloads.

## Non-Goals

- No UI contract for editing settings in FB-002.
- No billing/payment contract.
- No runtime quota enforcement contract beyond reading data required by future enforcement.
- No direct `ChatWebApp` DI/runtime integration in FB-002; this contract is kept compatible for future `ChatWebApp` adoption.
