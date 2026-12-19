# SQL Templates: tariffs and quotas

> These templates are designed for controlled database workflow on a test or matched production-like base. They do not replace the `Database` project, the schema compare/sync and the future admin UI. Before running in a production-like environment, use backup/snapshot or a confirmed rollback plan.

## General rules

- Replace placeholders like `<PlanCode>` and `<UserId>` before execution.
- Do not store real user ids, email, secrets, tokens, or environment-specific values in this document.
- Before `COMMIT` check the SELECT blocks of the result.
- If the result does not match the expectation, perform `ROLLBACK`.
- Schema changes are not executed by these templates; they only go through the `Database` project.

## 1. Viewing tariffs

```sql
SELECT p.Id, p.Code, p.Name, p.IsActive, p.SortOrder, p.UpdatedAtUtc
FROM dbo.Plans AS p
ORDER BY p.SortOrder, p.Code;

SELECT p.Code, l.LimitKey, l.NumericValue, l.Unit, l.IsActive
FROM dbo.PlanLimits AS l
JOIN dbo.Plans AS p ON p.Id = l.PlanId
ORDER BY p.SortOrder, l.LimitKey;

SELECT p.Code, c.CapabilityKey, c.IsEnabled, c.IsActive
FROM dbo.PlanCapabilities AS c
JOIN dbo.Plans AS p ON p.Id = c.PlanId
ORDER BY p.SortOrder, c.CapabilityKey;
```

Expected result: active/deactivated plans, limits and capabilities are visible.

## 2. Tariff creation

```sql
BEGIN TRANSACTION;

DECLARE @PlanCode NVARCHAR(50) = '<PlanCode>';
DECLARE @PlanName NVARCHAR(100) = '<PlanName>';
DECLARE @SortOrder INT = <SortOrder>;

SELECT * FROM dbo.Plans WHERE Code = @PlanCode;

INSERT INTO dbo.Plans (Code, Name, IsActive, SortOrder)
VALUES (@PlanCode, @PlanName, 1, @SortOrder);

DECLARE @PlanId INT = SCOPE_IDENTITY();

INSERT INTO dbo.PlanLimits (PlanId, LimitKey, NumericValue, Unit)
VALUES
    (@PlanId, 'MonthlyMessages', <MonthlyMessages>, 'messages'),
    (@PlanId, 'ActiveChats', <ActiveChats>, 'count'),
    (@PlanId, 'CampaignContacts', <CampaignContacts>, 'count'),
    (@PlanId, 'CampaignParallelThreads', <CampaignParallelThreads>, 'threads');

INSERT INTO dbo.PlanCapabilities (PlanId, CapabilityKey, IsEnabled)
VALUES
    (@PlanId, 'SmsSending', <0_or_1>),
    (@PlanId, 'WebhookExport', <0_or_1>),
    (@PlanId, 'ChatHistory', 1),
    (@PlanId, 'Attachments', <0_or_1>),
    (@PlanId, 'CustomLink', <0_or_1>);

SELECT p.*, l.LimitKey, l.NumericValue, c.CapabilityKey, c.IsEnabled
FROM dbo.Plans AS p
LEFT JOIN dbo.PlanLimits AS l ON l.PlanId = p.Id AND l.IsActive = 1
LEFT JOIN dbo.PlanCapabilities AS c ON c.PlanId = p.Id AND c.IsActive = 1
WHERE p.Id = @PlanId;

-- COMMIT TRANSACTION;
-- ROLLBACK TRANSACTION;
```

Expected result: new active plan with full set of required limits/capabilities.

## 3. Limit change or capacity change

```sql
BEGIN TRANSACTION;

DECLARE @PlanCode NVARCHAR(50) = '<PlanCode>';
DECLARE @LimitKey NVARCHAR(100) = '<LimitKey>';
DECLARE @NewNumericValue INT = <NewNumericValue>;

SELECT p.Code, l.*
FROM dbo.PlanLimits AS l
JOIN dbo.Plans AS p ON p.Id = l.PlanId
WHERE p.Code = @PlanCode AND l.LimitKey = @LimitKey AND l.IsActive = 1;

UPDATE l
SET NumericValue = @NewNumericValue,
    UpdatedAtUtc = SYSUTCDATETIME()
FROM dbo.PlanLimits AS l
JOIN dbo.Plans AS p ON p.Id = l.PlanId
WHERE p.Code = @PlanCode AND l.LimitKey = @LimitKey AND l.IsActive = 1;

SELECT p.Code, l.*
FROM dbo.PlanLimits AS l
JOIN dbo.Plans AS p ON p.Id = l.PlanId
WHERE p.Code = @PlanCode AND l.LimitKey = @LimitKey AND l.IsActive = 1;

-- COMMIT TRANSACTION;
-- ROLLBACK TRANSACTION;
```

Expected result: one active limit updated; no duplicate active limit.

## 4. Tariff deactivation

```sql
BEGIN TRANSACTION;

DECLARE @PlanCode NVARCHAR(50) = '<PlanCode>';

SELECT p.*, COUNT(a.Id) AS ActiveAssignments
FROM dbo.Plans AS p
LEFT JOIN dbo.UserPlanAssignments AS a ON a.PlanId = p.Id AND a.IsActive = 1
WHERE p.Code = @PlanCode
GROUP BY p.Id, p.Code, p.Name, p.IsActive, p.SortOrder, p.CreatedAtUtc, p.UpdatedAtUtc;

UPDATE dbo.Plans
SET IsActive = 0,
    UpdatedAtUtc = SYSUTCDATETIME()
WHERE Code = @PlanCode;

SELECT * FROM dbo.Plans WHERE Code = @PlanCode;

-- COMMIT TRANSACTION;
-- ROLLBACK TRANSACTION;
```

Expected result: plan deactivated; existing assignments remain unchanged.

## 5. Assigning a tariff to the user

```sql
BEGIN TRANSACTION;

DECLARE @UserId NVARCHAR(450) = '<UserId>';
DECLARE @PlanCode NVARCHAR(50) = '<PlanCode>';
DECLARE @OperatorUserId NVARCHAR(450) = '<OperatorUserId_or_NULL>';
DECLARE @Reason NVARCHAR(256) = '<Reason>';
DECLARE @NowUtc DATETIME2(7) = SYSUTCDATETIME();

SELECT Id, Email FROM dbo.AspNetUsers WHERE Id = @UserId;
SELECT Id, Code, IsActive FROM dbo.Plans WHERE Code = @PlanCode;
SELECT * FROM dbo.UserPlanAssignments WHERE UserId = @UserId AND IsActive = 1;

DECLARE @PlanId INT = (SELECT Id FROM dbo.Plans WHERE Code = @PlanCode AND IsActive = 1);

UPDATE dbo.UserPlanAssignments
SET IsActive = 0,
    EffectiveToUtc = @NowUtc,
    UpdatedAtUtc = @NowUtc
WHERE UserId = @UserId AND IsActive = 1;

INSERT INTO dbo.UserPlanAssignments
    (UserId, PlanId, AssignedAtUtc, EffectiveFromUtc, IsActive, AssignedByUserId, AssignmentReason)
VALUES
    (@UserId, @PlanId, @NowUtc, @NowUtc, 1, NULLIF(@OperatorUserId, 'NULL'), @Reason);

SELECT a.*, p.Code
FROM dbo.UserPlanAssignments AS a
JOIN dbo.Plans AS p ON p.Id = a.PlanId
WHERE a.UserId = @UserId
ORDER BY a.EffectiveFromUtc DESC;

-- COMMIT TRANSACTION;
-- ROLLBACK TRANSACTION;
```

Expected result: exactly one active assignment for user.

## 6. Viewing usage

```sql
DECLARE @UserId NVARCHAR(450) = '<UserId>';
DECLARE @QuotaKey NVARCHAR(100) = '<QuotaKey>';
DECLARE @PeriodStartUtc DATETIME2(7) = '<YYYY-MM-01T00:00:00>';
DECLARE @PeriodEndUtc DATETIME2(7) = '<YYYY-MM-01T00:00:00_next_month>';

SELECT *
FROM dbo.QuotaUsageCounters
WHERE UserId = @UserId
  AND QuotaKey = @QuotaKey
  AND PeriodStartUtc = @PeriodStartUtc
  AND PeriodEndUtc = @PeriodEndUtc;

SELECT TOP (100) *
FROM dbo.QuotaUsageEvents
WHERE UserId = @UserId
  AND QuotaKey = @QuotaKey
  AND PeriodStartUtc = @PeriodStartUtc
  AND PeriodEndUtc = @PeriodEndUtc
ORDER BY OccurredAtUtc DESC;
```

Expected result: counter and append-only events for selected period.

## 7. Reset usage

```sql
BEGIN TRANSACTION;

DECLARE @UserId NVARCHAR(450) = '<UserId>';
DECLARE @QuotaKey NVARCHAR(100) = '<QuotaKey>';
DECLARE @PeriodStartUtc DATETIME2(7) = '<YYYY-MM-01T00:00:00>';
DECLARE @PeriodEndUtc DATETIME2(7) = '<YYYY-MM-01T00:00:00_next_month>';
DECLARE @OperatorUserId NVARCHAR(450) = '<OperatorUserId>';
DECLARE @Reason NVARCHAR(256) = '<Reason>';

SELECT * FROM dbo.QuotaUsageCounters
WHERE UserId = @UserId AND QuotaKey = @QuotaKey
  AND PeriodStartUtc = @PeriodStartUtc AND PeriodEndUtc = @PeriodEndUtc;

UPDATE dbo.QuotaUsageCounters
SET UsedQuantity = 0,
    UpdatedAtUtc = SYSUTCDATETIME()
WHERE UserId = @UserId AND QuotaKey = @QuotaKey
  AND PeriodStartUtc = @PeriodStartUtc AND PeriodEndUtc = @PeriodEndUtc;

INSERT INTO dbo.QuotaAdjustments
    (UserId, QuotaKey, AdjustmentType, PeriodStartUtc, PeriodEndUtc, Reason, CreatedByUserId, IsActive)
VALUES
    (@UserId, @QuotaKey, 'ResetUsage', @PeriodStartUtc, @PeriodEndUtc, @Reason, @OperatorUserId, 1);

SELECT * FROM dbo.QuotaUsageCounters
WHERE UserId = @UserId AND QuotaKey = @QuotaKey
  AND PeriodStartUtc = @PeriodStartUtc AND PeriodEndUtc = @PeriodEndUtc;

SELECT TOP (20) * FROM dbo.QuotaAdjustments
WHERE UserId = @UserId AND QuotaKey = @QuotaKey
ORDER BY CreatedAtUtc DESC;

-- COMMIT TRANSACTION;
-- ROLLBACK TRANSACTION;
```

Expected result: counter is zero; usage events remain; adjustment row exists.

## 8. Temporary override

```sql
BEGIN TRANSACTION;

DECLARE @UserId NVARCHAR(450) = '<UserId>';
DECLARE @QuotaKey NVARCHAR(100) = '<QuotaKey>';
DECLARE @PeriodStartUtc DATETIME2(7) = '<YYYY-MM-01T00:00:00>';
DECLARE @PeriodEndUtc DATETIME2(7) = '<YYYY-MM-01T00:00:00_next_month>';
DECLARE @OverrideLimit INT = <OverrideLimit>;
DECLARE @ExpiresAtUtc DATETIME2(7) = '<YYYY-MM-DDTHH:MM:SS>';
DECLARE @OperatorUserId NVARCHAR(450) = '<OperatorUserId>';
DECLARE @Reason NVARCHAR(256) = '<Reason>';

SELECT * FROM dbo.QuotaAdjustments
WHERE UserId = @UserId AND QuotaKey = @QuotaKey
  AND AdjustmentType = 'TemporaryOverride'
  AND IsActive = 1;

INSERT INTO dbo.QuotaAdjustments
    (UserId, QuotaKey, AdjustmentType, PeriodStartUtc, PeriodEndUtc, OverrideLimit, ExpiresAtUtc, Reason, CreatedByUserId, IsActive)
VALUES
    (@UserId, @QuotaKey, 'TemporaryOverride', @PeriodStartUtc, @PeriodEndUtc, @OverrideLimit, @ExpiresAtUtc, @Reason, @OperatorUserId, 1);

SELECT TOP (20) * FROM dbo.QuotaAdjustments
WHERE UserId = @UserId AND QuotaKey = @QuotaKey
ORDER BY CreatedAtUtc DESC;

-- COMMIT TRANSACTION;
-- ROLLBACK TRANSACTION;
```

Expected result: active temporary override exists and can be used by quota service until expiration.

## 9. Audit trail

```sql
DECLARE @UserId NVARCHAR(450) = '<UserId>';

SELECT TOP (100)
    a.Id, a.UserId, a.QuotaKey, a.AdjustmentType, a.OverrideLimit,
    a.PeriodStartUtc, a.PeriodEndUtc, a.Reason, a.CreatedByUserId,
    a.IsActive, a.ExpiresAtUtc, a.CreatedAtUtc, a.DeactivatedAtUtc
FROM dbo.QuotaAdjustments AS a
WHERE a.UserId = @UserId
ORDER BY a.CreatedAtUtc DESC;
```

Expected result: reset/override operations are visible without exposing secrets or unnecessary PII.
