# Quickstart: Safari link highlight in sidebar profile header

## Pre-fix UI evidence

- **Date.**: 2026-05-25
- **Readiness check**: `GET http://localhost:64921/Chats` returned `HTTP 200` after starting compose stack.
- **Command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_024_safari_link_highlight`
- **Result**: expected fail 1/1 before CSS fix. Diagnostic showed `profile-toggle|tap=rgba(0, 0, 0, 0)|user=auto|webkitUser=auto` and the same `user=auto` state for brand image/title, username and settings label.
- **Artifact**: `Portal.UiTests/TestResults/FIX-024-safari-link-highlight/20260525-205854-Sidebar_profile_header_disables_safari_tap_and_text_highlight/highlight-diagnostics.txt`

## Post-fix verification

- **Date.**: 2026-05-25
- **Build**: `dotnet build Portal/Portal.csproj --no-restore -v minimal` passed, 0 warnings/errors.
- **UI command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_024_safari_link_highlight`
- **Result**: passed 1/1. Diagnostics show `tap=rgba(0, 0, 0, 0)|user=none|webkitUser=none` for profile toggle, brand image/title, username and settings label.
- **Artifact**: `Portal.UiTests/TestResults/FIX-024-safari-link-highlight/20260525-210105-Sidebar_profile_header_disables_safari_tap_and_text_highlight/highlight-diagnostics.txt`

## Continuation after owner Safari verification

- **Date.**: 2026-05-25
- **Owner feedback**: Safari still showed blue rectangles around logo/brand and `User settings` after cache reset. The first fix covered tap/text selection, but not the browser focus outline on the inline dropdown anchor.
- **Continuation pre-fix command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_024_safari_link_highlight`
- **Continuation pre-fix result**: expected fail 1/1 after extending the test. Diagnostic showed `profile-toggle|...|outline=auto 1px rgb(16, 16, 16)|shadow=none`.
- **Continuation pre-fix artifact**: `Portal.UiTests/TestResults/FIX-024-safari-link-highlight/20260525-211532-Sidebar_profile_header_disables_safari_tap_and_text_highlight/highlight-diagnostics.txt`
- **Continuation build**: `dotnet build Portal/Portal.csproj --no-restore -v minimal` passed, 0 warnings/errors.
- **Continuation post-fix command**: `dotnet test Portal.UiTests/Portal.UiTests.csproj --settings Portal.UiTests/portal-ui.local.runsettings --filter FullyQualifiedName~FIX_024_safari_link_highlight`
- **Continuation post-fix result**: passed 1/1. Diagnostics show `profile-toggle|...|outline=none 0px rgb(237, 246, 255)|shadow=none`, and open state shows `outline=none 0px`.
- **Continuation post-fix artifacts**: `Portal.UiTests/TestResults/FIX-024-safari-link-highlight/20260525-211719-Sidebar_profile_header_disables_safari_tap_and_text_highlight/highlight-diagnostics.txt`, `Portal.UiTests/TestResults/FIX-024-safari-link-highlight/20260525-211719-Sidebar_profile_header_disables_safari_tap_and_text_highlight/open-state-diagnostics.txt`

## Checks

- **Backend tests**: Not applicable; CSS-only visual fix.
- **Database/schema**: Not applicable; no schema/model changes.
- **Observability/security**: No new logs, secrets, PII, config or runtime debug messages.
- **Branch/commit**: final commit `fix(FIX-024): safari-link-highlight` is created during closeout. Exact final hash is reported in the final response because adding this closeout line before the commit means the hash is not known yet.
