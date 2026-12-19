# Contract: Inline Help Catalog Integration

> **DEPRECATED / superseded**: internal catalog service contract deleted in `FB-063`.
> The new implementation does not have inline help catalog service/API and resolves text from `.resx` resources.
> Use `specs/inline-help.md` and `specs/FB-063-inline-help-resources/contracts/inline-help-resource-ui.md`.

FB-061 does not introduce a public API route. Inline help is hydrated server-side through the existing MVC page flow.

## Internal Service Contract

### Interface

```csharp
public interface IInlineHelpCatalogService
{
    Task<InlineHelpCatalogResult> GetActiveItemsAsync(
        string pageKey,
        CancellationToken cancellationToken = default);
}
```

### Input

- `pageKey`: required logical page/context key, for example `Chats.Template`.
- `cancellationToken`: caller-provided cancellation token.

### Output

`InlineHelpCatalogResult`:

- `bool IsAvailable`
- `string? FailureReason`
- `IReadOnlyList<InlineHelpItemViewModel> Items`

`InlineHelpItemViewModel`:

- `HelpKey`
- `PageKey`
- `SectionKey`
- `ElementKey`
- `ElementLabel`
- `HelpText`
- `Placement`

## Behavior

- Return only rows where `IsActive = 1` and `DeletedUtc IS NULL`.
- Ignore or reject rows with blank required keys or blank `HelpText`.
- Order items by `DisplayOrder`, then `ElementLabel`/`HelpKey`.
- Do not return full arbitrary help text in logs.
- On database/load failure, log a safe warning with `pageKey` and return `IsAvailable = false` with an empty item list.
- UI callers must treat unavailable catalog as non-blocking and hide help buttons.

## MVC Integration

`ChatsController` hydrates `ChatTemplateEditorViewModel` for create/edit Chat Template screens:

- Page key: `Chats.Template`
- First lookup key: `ChatTemplate.Title`
- Target view: `Portal/Views/Chats/_Editor.cshtml`

No POST action is added by FB-061. Existing create/edit/save behavior and antiforgery flow remain unchanged.

## Security and Authorization

- The service is called only after the existing MVC action authorization grants access to the page.
- The service must not expose help metadata for pages the user cannot access through existing controllers.
- No secrets, credentials, user identifiers or unnecessary personal data are stored in inline help items.
