# Contract: Quick Setup UI and controller

## Routes

All routes require authenticated Portal user context.

| Method | Route | Purpose | Response |
|--------|-------|---------|----------|
| `GET` | `/QuickSetup` | Start a fresh visible Quick Setup dialog. Abandons previous non-terminal owner conversations and creates a new conversation with initial assistant message and active System Template list. | Razor view `Views/QuickSetup/Index.cshtml`. |
| `POST` | `/QuickSetup/Message` | Accept user free-text message for custom-description flow. | JSON `QuickSetupTurnResponse`. |
| `POST` | `/QuickSetup/Template` | Select an active System Template. | JSON `QuickSetupTurnResponse` with selected-template draft/summary or calendar-name request. |
| `POST` | `/QuickSetup/CalendarName` | Submit calendar name when calendar intent is active. | JSON `QuickSetupTurnResponse` with validation result or setup summary. |
| `POST` | `/QuickSetup/Confirm` | Confirm setup summary and create artifacts. | JSON `QuickSetupTurnResponse` with final public URL or safe error. |
| `POST` | `/QuickSetup/Abandon` | Best-effort explicit abandon from page lifecycle. | `204 NoContent` or safe JSON status. |

All POST routes require antiforgery validation. JSON requests include `conversationId` and are owner-scoped server-side.

## View model

`QuickSetupPageViewModel`

| Field | Type | Notes |
|-------|------|-------|
| `ConversationId` | `Guid` | New visible conversation id created on GET. |
| `InitialMessage` | `string` | Required English assistant message. |
| `TemplateOptions` | `IReadOnlyList<QuickSetupTemplateOptionViewModel>` | Active System Templates only. |
| `TemplateCatalogAvailable` | `bool` | False when catalog lookup failed. |
| `TemplateCatalogFailureMessage` | `string?` | Safe user copy for unavailable state. |

`QuickSetupTemplateOptionViewModel`

| Field | Type | Notes |
|-------|------|-------|
| `Id` | `Guid` | `SystemPromptTemplates.Id`. |
| `Label` | `string` | `Domain - Description`. |
| `Domain` | `string` | Display only. |
| `Description` | `string` | Display only. |

The System Template body may be present server-side for prompt/finalization but should not be rendered as a hidden raw prompt body unless needed; if rendered, it is public to authenticated owner only and must not include user templates.

## Request DTOs

`QuickSetupMessageRequest`

```json
{
  "conversationId": "guid",
  "message": "text"
}
```

`QuickSetupTemplateSelectionRequest`

```json
{
  "conversationId": "guid",
  "systemPromptTemplateId": "guid"
}
```

`QuickSetupCalendarNameRequest`

```json
{
  "conversationId": "guid",
  "calendarName": "text"
}
```

`QuickSetupConfirmRequest`

```json
{
  "conversationId": "guid",
  "confirmationToken": "server-issued-token"
}
```

## Response DTO

`QuickSetupTurnResponse`

```json
{
  "conversationId": "guid",
  "status": "AwaitingUserInput | AwaitingCalendarName | AwaitingConfirmation | Completed | Failed | Blocked | Abandoned",
  "messages": [
    {
      "role": "assistant | user | system",
      "kind": "Initial | UserText | AgentReply | CalendarName | SetupSummary | FinalLink | Error | Status",
      "body": "raw visible text",
      "createdUtc": "2026-08-13T00:00:00Z"
    }
  ],
  "templateOptions": [],
  "calendarNameRequired": false,
  "canConfirm": false,
  "confirmationToken": null,
  "setupSummary": null,
  "publicUrl": null,
  "errorCode": null,
  "errorMessage": null
}
```

Rules:

- `messages.body` returned to UI is visible text and is also persisted raw.
- Empty user message returns validation response and does not call inference.
- `canConfirm=true` only after a setup summary exists.
- `publicUrl` appears only when completed and a valid active link exists.
- Duplicate POSTs for the same conversation phase must be idempotent or return a safe already-processed status.

## UI state rules

- Fresh page load always starts a new visible dialog.
- Transcript scroll is internal to the fixed-height panel.
- Composer remains visible at the bottom.
- Attachment controls are absent from DOM.
- Confirmation is an assistant message/card with a button in the transcript, not `window.confirm`.
- On success/failure requiring page-level feedback, use `window.Portal.notify`.
