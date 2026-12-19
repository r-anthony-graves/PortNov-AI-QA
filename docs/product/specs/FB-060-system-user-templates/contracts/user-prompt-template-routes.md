# Contract: User Prompt Template Routes

All routes are under existing authenticated `ChatsController` route prefix. Exact action names may vary, but behavior and payloads must match this contract.

## Authorization

- All routes require authenticated Portal user.
- All data access is owner-scoped by current ASP.NET Core Identity user id.
- State-changing routes require antiforgery validation.
- No route accepts `OwnerUserId` from client input.

## GET /Chats/UserTemplates

Returns current user's active non-deleted user prompt templates for list refresh.

### Response 200

```json
{
  "success": true,
  "templates": [
    {
      "id": "00000000-0000-0000-0000-000000000000",
      "name": "Leasing follow-up",
      "updatedUtc": "2026-06-29T12:00:00Z"
    }
  ]
}
```

## GET /Chats/UserTemplates/{templateId:guid}

Returns selected template detail/body only if owned by current user and active non-deleted.

### Response 200

```json
{
  "success": true,
  "template": {
    "id": "00000000-0000-0000-0000-000000000000",
    "name": "Leasing follow-up",
    "body": "### Dialog instructions ###\n..."
  }
}
```

### Response 404

```json
{
  "success": false,
  "message": "User template was not found.",
  "failureReason": "TemplateMissing"
}
```

## POST /Chats/UserTemplates

Creates a user prompt template from current editor content.

### Request

```json
{
  "name": "Leasing follow-up",
  "body": "### Dialog instructions ###\n..."
}
```

### Validation

- `name`: required after trim, max 160, unique for current owner among active non-deleted rows.
- `body`: required after trim.

### Response 200

```json
{
  "success": true,
  "message": "User template saved.",
  "templateId": "00000000-0000-0000-0000-000000000000",
  "templates": [
    {
      "id": "00000000-0000-0000-0000-000000000000",
      "name": "Leasing follow-up",
      "updatedUtc": "2026-06-29T12:00:00Z"
    }
  ]
}
```

### Response 400

```json
{
  "success": false,
  "message": "Template name is required.",
  "failureReason": "NameRequired"
}
```

Common failure reasons:
- `NameRequired`
- `NameTooLong`
- `BodyRequired`
- `DuplicateName`
- `ValidationFailed`

## POST /Chats/UserTemplates/{templateId:guid}

Updates the selected current-owner active non-deleted user prompt template body from current editor content. Used when `Save` is clicked after a user template has been loaded into `System Prompt`.

### Request

```json
{
  "body": "### Dialog instructions ###\n..."
}
```

### Validation

- `body`: required after trim.
- `templateId`: must resolve to current owner's active non-deleted user template.

### Response 200

```json
{
  "success": true,
  "message": "User template updated.",
  "templateId": "00000000-0000-0000-0000-000000000000",
  "templates": [
    {
      "id": "00000000-0000-0000-0000-000000000000",
      "name": "Leasing follow-up",
      "updatedUtc": "2026-06-29T12:00:00Z"
    }
  ]
}
```

### Response 400

```json
{
  "success": false,
  "message": "System Prompt is required before saving a user template.",
  "failureReason": "BodyRequired"
}
```

### Response 404

```json
{
  "success": false,
  "message": "User template was not found.",
  "failureReason": "TemplateMissing"
}
```

## POST /Chats/UserTemplates/{templateId:guid}/Delete

Soft-deletes selected current-owner user template.

### Response 200

```json
{
  "success": true,
  "message": "User template deleted.",
  "templateId": "00000000-0000-0000-0000-000000000000",
  "templates": []
}
```

### Response 404

```json
{
  "success": false,
  "message": "User template was not found.",
  "failureReason": "TemplateMissing"
}
```

## Logging Contract

Log safe metadata only:
- event name;
- current user id;
- template id;
- template name;
- failure reason;
- list counts.

Do not log:
- full `body`;
- full `SystemPrompt`;
- system template body;
- secrets or unrelated PII.
