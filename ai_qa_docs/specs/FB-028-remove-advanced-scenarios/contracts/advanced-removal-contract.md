# Contract: Advanced Scenario Removal

## Portal Chat Template Editor

### Required behavior

- Create/Edit chat template pages expose only supported surfaces:
  - Template tab
  - Links tab
- Advanced tab is not rendered.
- Required fields controls are not rendered.
- Conditional branch rule controls are not rendered.
- There is no visible `Enable advanced features` toggle.
- Saving a template posts only simple template fields and link settings.

### Removed behavior

- No POST routes for:
  - `/Chats/{id}/Branches/Create`
  - `/Chats/{id}/Branches/{ruleId}/Update`
  - `/Chats/{id}/Branches/{ruleId}/Activate`
  - `/Chats/{id}/Branches/{ruleId}/Disable`
  - `/Chats/{id}/Branches/{ruleId}/Delete`
- No `RequiredFields[...]` binder contract is supported.
- No `AdvancedFeaturesEnabled` binder contract is supported.

### Stale navigation behavior

- Requests such as `/Chats/Edit/{id}?tab=advanced`, `/Chats/Edit/{id}?tab=branches`, or hash links to removed panes must not leave a blank/broken editor.
- The editor should activate the Template tab or another supported default tab.

## Runtime

### Required behavior

- `StructuredDataCollectionService` always uses simple prompt collection.
- No `ChatSessionFieldValues` are created.
- Conditional branches are not evaluated.
- Prompt construction uses:
  - guardrails
  - `Dialog instructions`
  - current simple structured state when available

### Removed behavior

- No strict required field state.
- No validation/retry/criticality loop.
- No branch-dependent field applicability.
- No advanced completion path.

## Database

### Required schema state after FB-028

- Advanced tables and column are absent from `Database` project and target schema:
  - `dbo.ChatTemplateRequiredFields`
  - `dbo.ChatTemplateConditionalBranchRules`
  - `dbo.ChatTemplateConditionalBranchRuleFields`
  - `dbo.ChatSessionFieldValues`
  - `dbo.ChatTemplates.AdvancedFeaturesEnabled`

### Retained schema

- `dbo.ChatSessionStructuredDataStates`
- `dbo.ChatSessionSummaries`
- `dbo.ChatTemplates` core prompt fields
- chat links, sessions, messages, attachments, AI runs

## Verification

- Backend tests assert no EF model/DbSet/schema references for removed advanced objects.
- UI tests assert Advanced tab and controls are absent after implementation.
- Database schema tests assert removed SQL files/project includes are gone.
