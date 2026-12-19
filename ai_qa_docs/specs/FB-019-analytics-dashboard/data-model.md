# Data Model: Analytical Dashboard

## Existing Source Entities

### ChatSession

Source: `Portal.Models.ChatSessions.ChatSession`, table `dbo.ChatSessions`.

Fields used:

- `Id`: stable session identifier; displayed only as anonymous short label.
- `OwnerUserId`: mandatory owner isolation filter.
- `ChatTemplateId`: grouping key for top active chat templates.
- `Status`: active/completed/blocked/abandoned state.
- `AiState`: additional completion/blocking state when needed.
- `StartedUtc`: cohort boundary for completion rate and completion duration.
- `LastActivityUtc`: activity-period boundary for active chats/top lists/drop-off.
- `CompletedUtc`: duration and completion numerator.

Validation/business rules:

- Queries must filter by `OwnerUserId`.
- Duration records with `CompletedUtc < StartedUtc` are excluded and logged as data quality issues.
- `StartedUtc` period uses inclusive start and exclusive end.

### ChatMessage

Source: `Portal.Models.ChatSessions.ChatMessage`, table `dbo.ChatMessages`.

Fields used:

- `ChatSessionId`: join to owned sessions.
- `SenderRole`: identify assistant messages for drop-off question order.
- `SequenceNumber`: transcript order and drop-off ordinal.
- `CreatedUtc`: tie-breaker when needed.

Validation/business rules:

- Dashboard analytics must not expose `Body` or raw `MetadataJson`.
- Drop-off can show `Question {ordinal}` and aggregate counts only.

### ChatTemplate

Source: `Portal.Models.Chats.ChatTemplate`, table `dbo.ChatTemplates`.

Fields used:

- `Id`: join key from sessions.
- `OwnerUserId`: secondary safety check for template ownership.
- `Title`: display label for top active template list.
- `IsArchived`/delete-related fields where available: fallback label for historical sessions.

Validation/business rules:

- Archived/deleted/missing templates must not break historical aggregates.
- Display fallback: `Archived or deleted template`.

## New Read-Only Models

### DashboardAnalyticsFilterViewModel

Purpose: model-bind GET filters on `Home/Main`.

Fields:

- `Period`: string enum values `last7`, `last30`, `last90`, `custom`; default `last30`.
- `DateFrom`: nullable date for custom range.
- `DateTo`: nullable date for custom range.
- `ResolvedFromUtc`: computed UTC inclusive lower bound.
- `ResolvedToExclusiveUtc`: computed UTC exclusive upper bound.
- `ValidationMessage`: safe user-facing message for invalid custom range.
- `IsCustom`: computed boolean for rendering custom date fields.

Rules:

- Unknown period normalizes to `last30`.
- `custom` requires both dates and `DateFrom <= DateTo`; invalid range returns safe empty model with validation message.
- Quick filters write query string so refresh/back navigation preserves state.

### DashboardAnalyticsViewModel

Purpose: page model for `Portal/Views/Home/Main.cshtml`.

Fields:

- `Filter`: normalized `DashboardAnalyticsFilterViewModel`.
- `CompletionRate`: `DashboardMetricCardViewModel`.
- `ActiveChats`: `DashboardMetricCardViewModel`.
- `AverageCompletionTime`: `DashboardMetricCardViewModel`.
- `MedianCompletionTime`: `DashboardMetricCardViewModel`.
- `DropOffPoints`: list of `DashboardDropOffPointViewModel`.
- `TopTemplates`: list of `DashboardTopTemplateViewModel`.
- `TopClientSessions`: list of `DashboardTopClientSessionViewModel`.
- `HasAnySessionData`: boolean for empty-state rendering.
- `LoadErrorMessage`: safe optional message if analytics cannot load.

Rules:

- Empty/unknown states are per-widget, not page-breaking.
- No transcript body, raw collected JSON, attachment content or PII.

### DashboardMetricCardViewModel

Fields:

- `Key`: stable UI/test id, for example `completion-rate`.
- `Title`: display title.
- `Value`: formatted value, for example `72%`, `14`, `3m 20s`, `--`.
- `Subtitle`: short explanation or denominator, for example `18 of 25 sessions`.
- `IconCssClass`: Font Awesome class.
- `ToneCssClass`: existing INSPINIA/Bootstrap text tone.
- `IsUnknown`: true when metric cannot be computed.

Rules:

- Values must fit in KPI cards on mobile and desktop.
- Unknown is not represented as a misleading zero.

### DashboardDropOffPointViewModel

Fields:

- `QuestionOrdinal`: nullable int.
- `Label`: `Question {n}` or `Unknown step`.
- `AbandonedSessionCount`: count.
- `SharePercent`: percentage among drop-off cohort.

Rules:

- No assistant question text is displayed.
- Unknown step row is allowed when no assistant message exists.

### DashboardTopTemplateViewModel

Fields:

- `ChatTemplateId`: nullable Guid.
- `TemplateTitle`: safe label.
- `SessionCount`: active/activity count for the period.
- `MessageCount`: optional activity signal.
- `LastActivityUtc`: latest activity for ordering/display.

Rules:

- Missing template uses safe fallback label.
- Limit rows to 5-10.

### DashboardTopClientSessionViewModel

Fields:

- `SessionId`: Guid used only for optional links/data attributes.
- `SessionLabel`: anonymous label, for example `Session #6A31E83A`.
- `TemplateTitle`: safe template context.
- `MessageCount`: activity signal.
- `LastActivityUtc`: latest activity.

Rules:

- Do not display Portal account, email, user agent hash, IP, collected field values or transcript content.
- Optional link may point to existing session details only if owner isolation already protects the target.

## Service Contract

### IDashboardAnalyticsQueryService

Method:

```csharp
Task<DashboardAnalyticsViewModel> GetAsync(
    string ownerUserId,
    DashboardAnalyticsFilterViewModel filter,
    CancellationToken cancellationToken = default);
```

Responsibilities:

- Normalize period filters.
- Resolve abandoned/stale cutoff from existing `ChatEvents/AbandonedTimeoutHours`.
- Execute owner-scoped aggregate queries.
- Exclude/log invalid durations.
- Return safe empty/unknown widgets when data is absent.

## State Transitions

FB-019 is read-only and does not introduce new state transitions. It interprets existing session states:

- `Active` + not stale -> active chat.
- `Active` + stale by abandoned timeout -> drop-off candidate.
- `CompletedPlaceholder`/completed AI state with valid `CompletedUtc` -> completed session.
- `AbandonedPlaceholder` -> drop-off candidate.
- `Blocked` -> excluded from completion duration and active count unless separately shown in future analytics.
