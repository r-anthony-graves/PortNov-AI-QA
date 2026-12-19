# FIX-088 Pro Custom Link Entitlement

** Branch**: `FIX-088-pro-custom-link-entitlement` | **Date**: 2026-07-26 | ** Specification**: `specs/FIX-088-pro-custom-link-entitlement/spec.md`
**Input data**: owner confirmed Pro can create custom links because legacy DB capability grants access.

## Summary

Add a focused Links-tab UI diagnostic for Pro custom-link entitlement, remove legacy plural capability aliases from `ChatLinkService`, update backend tests so plural keys no longer grant access, and clean local DB legacy plural rows.

## Technical context

**Language/version**: C# / .NET 8
**Basic dependencies**: ASP.NET Core MVC/Razor, EF Core, Identity, xUnit, Playwright
**Warehouse**: existing MS SQL tariff/capability tables; no schema change
**Testing**: focused `Portal.UiTests/FIX-088-pro-custom-link-entitlement.cs`, focused `Portal.Tests.ChatLinks.ChatLinkValidationTests`
**Target platform**: ASP.NET Core MVC Portal
**Limitations**: no UI framework/pipeline, no schema/env change, Business remains only allowed custom-link plan

## Constitutional review

- **Architecture of MVC/Razor**: PASS, existing Links tab rendering remains unchanged except entitlement result.
- **BRD Product.Name counted**: PASS, custom links are Business-only.
- **Bug Backlog item selected for bugfix**: PASS, `docs/Bug-Backlog.md` item `FIX-088`.
- **Dedicated git branch created for bugfix**: PASS, current branch is `FIX-088-pro-custom-link-entitlement`.
- **Final commit for bugfix scheduled**: PASS, `fix(FIX-088): restrict custom links to business`.
- **UI tests for UI changes scheduled**: PASS, focused Links tab diagnostic.
- **Pre-fix UI reproduction for bugfix executed/planned**: PASS, expected fail while Pro legacy plural row unlocks Custom.
- **Post-fix UI regression scheduled for bugfix**: PASS.
- **Playwright browser-launch contract saved**: PASS, new test uses `UiBrowserLauncher`.
- **Database Project: Source of Truth for Schema**: PASS, no schema change.
- **Business settings/tariffs are stored in the database**: PASS.

## Structure of the project

```text
specs/FIX-088-pro-custom-link-entitlement/
├── spec.md
├── plan.md
├── quickstart.md
└── tasks.md
```

```text
Portal/Services/ChatLinks/ChatLinkService.cs
Portal.Tests/ChatLinks/ChatLinkValidationTests.cs
Portal.Tests/ChatLinks/ChatLinkTestData.cs
Portal.UiTests/FIX-088-pro-custom-link-entitlement.cs
docs/Bug-Backlog.md
```

## Implementation Notes

- Replace plural capability alias check with exact canonical `CustomLink`.
- Keep Business canonical custom-link test green.
- Add Pro + plural legacy capability regression test.
- Delete/deactivate local DB plural custom-link capability rows after pre-fix evidence.
