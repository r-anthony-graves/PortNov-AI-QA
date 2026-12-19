# Contract: Quick Setup artifact finalization

## Preconditions

Finalization may run only when all conditions are true:

- current user owns `QuickSetupConversation`;
- conversation status is `AwaitingConfirmation`;
- `ConfirmedUtc` is null;
- request contains the current `ConfirmationToken`;
- `DraftTemplateJson` is valid and satisfies existing Chat Template validation;
- if `CalendarIntentDetected=true`, `CalendarName` is valid and present;
- no existing completed artifact ids are already present for this conversation.

If preconditions fail, return a safe `Blocked` or idempotent already-completed response.

## Default artifact payload

### Chat Template

Use existing quota-safe Chat Template creation mechanism with:

| Field | Source |
|-------|--------|
| `Title` | selected System Template metadata/defaults or generated custom draft |
| `SystemPrompt` | selected System Template body or generated simple prompt |
| `DialogInitiator` | draft/default, usually `Bot` |
| `OpeningMessage` | draft/default |
| `CompletionMessage` | draft/default |

Also ensure default link-message/client notification templates through the same path used by `ChatsController.Create`.

### Calendar

Only when calendar intent is true:

| Field | Source |
|-------|--------|
| `Name` | user-provided `CalendarName` |
| all other settings | `CalendarSettingsService.BuildCreateModel()` defaults |

### Calendar assignment

Only when calendar intent is true:

| Field | Source |
|-------|--------|
| `ChatTemplateId` | created Chat Template |
| `CalendarId` | created Calendar |
| `EventTitle` | derived from Chat Template title |

Use `ChatTemplateCalendarSettingsService.SaveAsync`.

### Chat Link

Use `ChatLinkService.CreateAsync` with:

```json
{
  "identifierType": "Random",
  "usageMode": "Reusable",
  "openLimit": null,
  "passwordProtected": false,
  "password": null,
  "isActive": true
}
```

Server selection follows existing default active Chat Link server rules.

## Transaction and idempotency

Recommended finalization sequence:

1. Lock/load conversation by owner and id.
2. Set `ConfirmedUtc` and `Status=Finalizing`.
3. Begin EF transaction.
4. Create Chat Template through shared quota/create workflow.
5. Ensure default link-message templates.
6. If calendar-backed, create Calendar with defaults.
7. If calendar-backed, save Chat Template calendar assignment.
8. Create default Chat Link.
9. Compute public URL snapshot from created link/server behavior.
10. Persist artifact ids, public URL, `CompletedUtc`, `Status=Completed`.
11. Commit transaction.
12. Return final assistant message containing clickable public URL.

Existing domain services that currently open their own transaction must be made transaction-aware when called under an existing transaction. They must still be the single source of validation and persistence rules.

Duplicate confirm behavior:

- If conversation is already `Completed`, return the stored `PublicUrlSnapshot` and no duplicate artifacts.
- If conversation is `Finalizing`, return safe "setup is still being finalized" status or retry after reloading state.
- If a duplicate request races before commit, use rowversion/status/transaction checks to allow only one create path.

## Failure behavior

| Failure | Result |
|---------|--------|
| Quota blocks template creation | No calendar/link created; status `Blocked`; safe quota message stored. |
| Invalid/archived selected System Template | No artifacts; status `Failed`; safe template unavailable message. |
| Calendar validation fails | No artifacts; status remains recoverable before confirmation or `Failed` during finalization. |
| Calendar creation fails during finalization | Roll back; no completed link shown; status `Failed`. |
| Calendar assignment fails | Roll back; no completed link shown; status `Failed`. |
| Link generation/server conflict fails | Roll back; no completed link shown; status `Failed`. |
| DB concurrency conflict | Return safe retry/blocked message; do not duplicate artifacts. |

Logs include safe ids/status/failure code only. Raw transcript bodies remain only in Quick Setup transcript tables.
