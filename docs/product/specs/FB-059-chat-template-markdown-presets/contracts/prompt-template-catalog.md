# Contract: Prompt Template Catalog

## Scope

Read-only global prompt template catalog used by `Chat Templates -> Template -> Template settings`.

## Access

- Caller: authenticated Portal user viewing `/Chats/Create` or `/Chats/Edit/{id}`.
- Authorization: existing authenticated Portal access is sufficient for reading active global presets.
- No owner/user filtering in FB-059.
- No public/anonymous access.

## Query Contract

Input:
- `CancellationToken`

Output:

```text
PromptTemplateCatalogResult
├── IsAvailable: bool
├── FailureReason: string?          # safe reason code only
└── Options: IReadOnlyList<SystemPromptTemplateOptionViewModel>
```

Option fields:

```text
SystemPromptTemplateOptionViewModel
├── Id: Guid
├── Domain: string
├── Description: string
├── Label: string                   # "{Domain} - {Description}"
└── Body: string                    # Markdown prompt body
```

Ordering:
1. `DisplayOrder ASC`
2. `Domain ASC`
3. `Description ASC`

Filtering:
- Include rows where `IsActive = 1`.
- Exclude inactive rows.

## Empty State

When no active rows exist:
- `IsAvailable = true`.
- `Options` is empty.
- UI renders a disabled/empty selector.
- Manual `System Prompt` editing and save remain available.

## Failure State

When DB lookup fails:
- UI does not block template editing.
- User sees recoverable warning through Portal notification stack or local non-blocking warning.
- Server logs a safe event with reason code and exception metadata.
- Logs must not include prompt template body.

## Security and Privacy

- Prompt template bodies are business catalog text, not secrets.
- Still, full bodies must not be written to structured logs or TempData messages.
- Catalog data must be rendered into the page through safe JSON/HTML encoding.

## Database Contract

Expected SQL object:
- `dbo.SystemPromptTemplates`

Required active lookup support:
- index covering active ordered lookup, e.g. `(IsActive, DisplayOrder, Domain, Description)`.

Post-deploy seed:
- `Database/Scripts/SeedSystemPromptTemplates.sql` is invoked from `Database/dbo/PostDeployment/SeedSettings.sql`.
- Seed should be idempotent and not duplicate active labels.
