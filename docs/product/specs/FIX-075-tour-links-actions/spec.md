# FIX-075 Tour tip action row and compact links URL actions

**Feature Branch**: `FIX-075-tour-links-actions`  
**Date.**: 2026-07-23  
**Related backlog items**: `FB-006`, `FB-067`, `FIX-074` follow-up  
**Source**: owner follow-up request

## Current defect

After `FIX-074` tour tip multi-step layout still renders ZZXPH1ZZ/ZZXPH2ZZ on one row and `OK` on a second row. Ownerclarified the desired layout: `Prev`, `OK`, `Next` in one line; for a single-step tip only centered `OK`Should be visible.

On Chat Template -> Edit -> Links the public URL is shown twice: as a standalone clickable text link and as the existing readonly text field. Owner requested a compact single representation: keep the text field and copy button, and add an icon-only open action in the same visual style as copy.

## Expected Behavior

- Multi-step tour tips render action buttons in one row ordered `Prev`, `OK`, `Next`.
- Single-step tour tips render only centered `OK`; `Prev` and `Next` are absent.
- Links list rows keep one readonly URL input and one copy button.
- Links list rows provide an icon-only open action next to copy, opening the public chat URL in a new tab/window with `noopener noreferrer`.
- No standalone duplicate URL text link remains in the Links row.

## Scope

In scope: onboarding tour popover template/CSS, Chat Template Links row markup, focused Playwright UI diagnostics, adjacent onboarding/link test expectations.

Out of scope: DB schema, link generation routes, authorization rules, copy behavior, tour enrollment/persistence, broader visual redesign.

## Acceptance Criteria

1. `Portal.UiTests/FIX-075-tour-links-actions.cs` fails before production changes with diagnostics for old action order/rows and duplicate Links URL.
2. The same test passes after the fix.
3. Adjacent `FB-067`, `FIX-073`, `FIX-074`, and chat link UI contracts are updated where their expectations mention the affected layout/markup.
4. Portal build passes.
5. No Database project or environment template changes are introduced.

