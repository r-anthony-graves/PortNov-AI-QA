# Contract: Onboarding tour state API

All endpoints are available only to authenticated Portal users. State changes are owner-scoped to the current Identity user and must validate known tour/page/step keys.

## GET current page tour

```http
GET /OnboardingTour/Page?pageKey={pageKey}
Accept: application/json
```

Returns the next eligible tour steps for the current user and page context.

Example response:

```json
{
  "tourKey": "new-user-chat-template",
  "pageKey": "chat-template-create",
  "enabled": true,
  "steps": [
    {
      "stepKey": "title",
      "anchor": "[data-onboarding-tour-anchor='chat-template-title']",
      "title": "Title",
      "content": "Give this template a clear internal name so you can find it later.",
      "placement": "right",
      "order": 1
    }
  ],
  "controls": {
    "prev": "Prev",
    "next": "Next",
    "ok": "OK",
    "endTour": "End Tour"
  }
}
```

Rules:

- If the user is not enrolled, disabled or completed, return `enabled: false` and an empty `steps` array.
- If earlier page groups are pending, the service may return that earlier page group when its anchor exists in the current layout, especially `portal-shell`.
- Omit steps with missing/empty resources.
- Do not include user ids, emails or mutable server internals in the response.

## POST mark step shown

```http
POST /OnboardingTour/Steps/Shown
Content-Type: application/json
RequestVerificationToken: {antiforgery-token}
```

Request:

```json
{
  "tourKey": "new-user-chat-template",
  "pageKey": "chat-template-create",
  "stepKey": "title"
}
```

Response:

```json
{
  "saved": true,
  "tourCompleted": false
}
```

Rules:

- Called only after the client confirms the popover successfully rendered.
- Operation is idempotent for duplicate requests.
- Unknown keys return a validation error and must not create rows.
- If the tour was ended in another tab/session, return success-compatible disabled state so the client can stop.

## POST end tour

```http
POST /OnboardingTour/End
Content-Type: application/json
RequestVerificationToken: {antiforgery-token}
```

Request:

```json
{
  "tourKey": "new-user-chat-template"
}
```

Response:

```json
{
  "disabled": true
}
```

Rules:

- Sets `DisabledUtc` for the current user's tour.
- Operation is idempotent.
- Client removes the active popover/backdrop immediately after a successful response.

## Security and antiforgery

- Controller/actions use `[Authorize]`.
- POST actions use antiforgery validation compatible with AJAX. The shared partial should expose the request token as a `data-*` value or meta tag.
- The service resolves tour state by `User.FindFirstValue(ClaimTypes.NameIdentifier)` and never accepts user id from the client.
- Resource text is plain text; no HTML rendering from resource values.

## Error behavior

- GET failures should log and return disabled/empty data when safe, so the page remains usable.
- POST persistence failures should log a safe structured event. The client hides the active popover for the current view or stops the tour without blocking page interaction.
- Missing anchors are handled client-side by deferring the step; the client must not call `Shown` for an anchor that was not rendered.
