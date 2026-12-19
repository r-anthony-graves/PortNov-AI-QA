# Contract: FIX-003 UI Trace

## Test File

```text
Portal.UiTests/FIX-003-structured-extraction-json-failures.cs
```

The test class and method names must include `FIX003` so this filter selects the trace:

```powershell
dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX003
```

## Browser Launch

The test must use:

```csharp
await using var browser = await UiBrowserLauncher.LaunchAsync(playwright);
```

Direct `playwright.Chromium.LaunchAsync(...)` calls are forbidden in the feature-specific file.

## Pre-Fix Scenario

1. Seed or create a simple-mode chat template with generic extraction rules and no real personal example values.
2. Open the public ChatWebApp link.
3. Submit multiple short client replies that require interpretation from the immediately preceding assistant question.
4. Exercise a provider response shape that produces markdown/prose-wrapped JSON envelope or captures the closest available live diagnostic trace.
5. Open Portal Sessions detail as owner.
6. Assert the pre-fix failure/diagnostic condition and record the result in `quickstart.md`.

## Post-Fix Scenario

1. Run the same trace after production fix.
2. Assert all provided non-null business fields appear in Portal Sessions `Collected fields`.
3. Assert runtime metadata such as `missingFields`, `nextQuestion`, `isComplete`, diagnostics and raw response text are not visible as collected fields.
4. Assert no browser-launch contract violation.
5. Record pass result in `quickstart.md`.

## Required Artifacts

- Test command.
- Date/time of pre-fix and post-fix runs.
- Pass/fail/diagnostic result.
- Path to any diagnostic artifact, if produced.
- Note if Portal/ChatWebApp could not be started locally.
