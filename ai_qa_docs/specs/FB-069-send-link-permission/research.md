# Research: Permission checkbox for Send Link

## Decision: Check acknowledgement before provider/quota and before saving recipient PII

**Rationale**: The basic legal-risk control must work independently of the disabled button in the browser. If POST comeswithout `ContactPermissionAcknowledged = true`, `LinkMessageDeliveryService.SendAsync` returns validation failure without provider call, quota check/consume and without `LinkSendAttempt` with raw recipient.Ownership/link lookup may be performed to maintain the current protected behavior, but the recipient's personal data is notThey are normalized and not retained until acknowledgement.

**Alternatives considered**:
- Client-side disabled `Send` only: Rejected because devtools/script can send POST directly.
- Create failed `LinkSendAttempt` with recipient for missing permission: Rejected because it saves PII without confirmation.
- Check acknowledgement after quota/provider validation: Rejected because it complicates the provable control boundary.

## Decision: Audit text/version stamped by the server, request transmits only boolean

**Rationale**: The client should not be able to change the text or version of the confirmation. `SendLinkRequestViewModel` accepts onlycheckbox value and backend records canonical values, such as text `I have permission to contact this recipient` and version `send-link-permission-v1`, from server-sideThe constant/resource. Email of the Portal user, IP and User-Agent are taken from authenticated user/HttpContext in the controller/service boundary, and not from the controller/service boundary.posted form fields.

**Alternatives considered**:
- Hidden inputs with text/version in form: rejected due to tampering risk.
- Store only timestamp: Rejected by the owner because legal evidence requires text/version, IP, User-Agent and email Portal user.
- Store acknowledgement as a separate table: Rejected as an unnecessary complication for one-attempt audit.

## Decision: Additive nullable columns in `dbo.LinkSendAttempts`

**Rationale**: Permission acknowledgement is an attribute of a specific sending attempt and must live close to an existing one.send attempt status/provider/quota metadata. Nullable columns are compatible with older rows and do not require backfill.Planned columns: `ContactPermissionConfirmedUtc`, `ContactPermissionText`, `ContactPermissionVersion`, `ContactPermissionUserEmail`, `ContactPermissionIpAddress`, `ContactPermissionUserAgent`.

**Alternatives considered**:
- Backfill Old Attempts: Rejected because historical acknowledgement did not exist and should not be invented.
- JSON audit column: Rejected because explicit columns are easier to validate in Database project/schema tests.
- Indexes on audit fields: not required for the current UI/history flow; you can add later when reporting requirement.

## Decision: No field-dependent checkbox state tracking

**Rationale**: The owner specified that no reset/save logic is needed when changing recipient/transport/template. Modal renderalways unchecked; after a failed submit that keeps the modal open, checkbox returns unchecked so a retry is a newacknowledgement. This is a simple submit lifecycle rule, not field-dependent state tracking.

**Alternatives considered**:
- Reset on recipient/transport/template change: Rejected by the owner as unnecessary logic.
- Persist checked state during modal lifetime: Rejected because the user must confirm permission at the time of each submission.
- Server-side stateful consent cache: out of scope and contrary to simple modal control.

## Decision: Preview scroll implement local CSS on existing preview block

**Rationale**: Existing `_SendLinkModal.cshtml` already renders `.send-link-preview` and `.send-link-preview-body`; local CSS in `Portal/wwwroot/css/style.css` can set max-height/overflowwithout new dependencies. The modal remains Bootstrap-based from `UILib/modal_window.html`, checkbox uses form patterns from `UILib/form_basic.html`.validation/disabled behavior follows `UILib/validation.html`, and buttons follow `UILib/buttons.html`.

**Alternatives considered**:
- slimScroll/iCheck dependencies from UILib demos: rejected, because Portal should not add demo dependencies for this narrow UI behavior.
- Separate preview modal/drawer: rejected because owner specified current Send Link modal.
- Inline style only in Razor: acceptable for tiny exception, but shared CSS is cleaner and testable.
