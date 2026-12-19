# Data Model: Onboarding tour

## Tour constants

- `TourKey`: `new-user-chat-template`
- Page groups:
  - `portal-shell`
  - `chat-templates-index`
  - `chat-template-create`
- Step keys:
  - `chat-templates-nav`
  - `new-template`
  - `title`
  - `bot-initiator`
  - `opening-message`

Known keys should live in code constants so controller/service validation does not accept arbitrary strings.

## Entity: OnboardingTourState

Represents enrollment and global status for one user and one tour.

| Field | Type | Required | Notes |
|-------|------|----------|-------|
| `Id` | `Guid` | Yes | Primary key. |
| `UserId` | `string` / `nvarchar(450)` | Yes | Current Identity user id; FK to `AspNetUsers`. |
| `TourKey` | `string` / `nvarchar(100)` | Yes | Example: `new-user-chat-template`. |
| `EnrolledUtc` | `DateTime` / `datetime2(7)` | Yes | Set when account is enrolled. |
| `DisabledUtc` | `DateTime?` / `datetime2(7)` | No | Set when user clicks `End Tour`. |
| `CompletedUtc` | `DateTime?` / `datetime2(7)` | No | Nullable until completion; set by the service when all configured steps are shown. |
| `CreatedUtc` | `DateTime` / `datetime2(7)` | Yes | Default `sysutcdatetime()`. |
| `UpdatedUtc` | `DateTime` / `datetime2(7)` | Yes | Updated by service on mutations. |
| `RowVersion` | `byte[]` / `rowversion` | Yes | Optimistic concurrency. |

Constraints and indexes:

- Primary key: `PK_OnboardingTourStates`.
- Unique constraint/index: one row per `(UserId, TourKey)`.
- FK: `UserId` references `[dbo].[AspNetUsers]([Id])` with non-destructive/no-action behavior unless an existing project convention requires otherwise.
- Lookup index for `(UserId, TourKey, DisabledUtc, CompletedUtc)`.

Lifecycle:

1. Created by onboarding enrollment service when a new account is successfully created.
2. `DisabledUtc` is set once by `End Tour`; the operation is idempotent.
3. `CompletedUtc` is set when no configured steps remain pending. A completed tour is not auto-shown.

## Entity: OnboardingTourStepState

Represents a successfully rendered step for an enrolled user's tour.

`OnboardingTourStepState` does not duplicate `UserId` or `TourKey`; those values are inherited through the required parent `OnboardingTourState`.

| Field | Type | Required | Notes |
|-------|------|----------|-------|
| `Id` | `Guid` | Yes | Primary key. |
| `OnboardingTourStateId` | `Guid` | Yes | FK to parent state. |
| `PageKey` | `string` / `nvarchar(100)` | Yes | Page group key. |
| `StepKey` | `string` / `nvarchar(100)` | Yes | Step key within the page group. |
| `ShownUtc` | `DateTime` / `datetime2(7)` | Yes | Set when Bootstrap Tour `onShown` confirms successful render. |
| `CreatedUtc` | `DateTime` / `datetime2(7)` | Yes | Default `sysutcdatetime()`. |
| `RowVersion` | `byte[]` / `rowversion` | Yes | Optimistic concurrency. |

Constraints and indexes:

- Primary key: `PK_OnboardingTourStepStates`.
- FK: `OnboardingTourStateId` references `[dbo].[OnboardingTourStates]([Id])`.
- Unique constraint/index: one row per `(OnboardingTourStateId, PageKey, StepKey)`.
- Lookup index for `(OnboardingTourStateId, PageKey)`.

Lifecycle:

1. A step row is created immediately after the popover is successfully rendered.
2. Duplicate `shown` calls are safe and return success without creating duplicate rows.
3. Missing/hidden/disabled anchors must not create rows.

## Resource model

Create marker class `Portal.OnboardingTourResources` and default resource file `Portal/Resources/OnboardingTourResources.resx`.

Initial resource keys:

| Key | Default value |
|-----|---------------|
| `OnboardingTour.Controls.Prev` | `Prev` |
| `OnboardingTour.Controls.Next` | `Next` |
| `OnboardingTour.Controls.Ok` | `OK` |
| `OnboardingTour.Controls.EndTour` | `End Tour` |
| `OnboardingTour.ChatTemplatesNav.Title` | `Chat Templates` |
| `OnboardingTour.ChatTemplatesNav.Content` | `Configure your first chat template` |
| `OnboardingTour.NewTemplate.Title` | `New template` |
| `OnboardingTour.NewTemplate.Content` | `Create new chat template` |
| `OnboardingTour.Create.Title.Title` | `Title` |
| `OnboardingTour.Create.Title.Content` | `Give this template a clear internal name so you can find it later.` |
| `OnboardingTour.Create.BotInitiator.Title` | `Bot initiator` |
| `OnboardingTour.Create.BotInitiator.Content` | `Choose Bot when this template should start the conversation automatically.` |
| `OnboardingTour.Create.OpeningMessage.Title` | `Opening message` |
| `OnboardingTour.Create.OpeningMessage.Content` | `Write the first message your bot sends, for example: Hi, thanks for reaching out. I will ask a few quick questions to help us get started.` |

Rules:

- Resource values are plain text and must be HTML-encoded by Razor/JSON serialization and rendered as text.
- If required title/content resource is missing, empty or resolves to its key, omit the step.
- Future localization adds culture-specific `.resx` files; no schema change is required.

## EF Core mapping

Add `DbSet<OnboardingTourState>` and `DbSet<OnboardingTourStepState>` to `ApplicationDbContext`.

Mapping requirements:

- Map to `[dbo].[OnboardingTourStates]` and `[dbo].[OnboardingTourStepStates]`.
- Configure max lengths for keys and `UserId`.
- Configure required timestamps, rowversion and indexes/unique constraints.
- Keep EF model and `Database` project SQL definitions aligned.
- Do not add EF migrations.

## Database project objects

Add:

- `Database/dbo/Tables/OnboardingTourStates.sql`
- `Database/dbo/Tables/OnboardingTourStepStates.sql`
- `<Build Include="dbo\Tables\OnboardingTourStates.sql" />`
- `<Build Include="dbo\Tables\OnboardingTourStepStates.sql" />`

Expected schema diff is additive only: two tables, constraints, FKs and indexes. No SQL users/logins/server principals/role memberships.
