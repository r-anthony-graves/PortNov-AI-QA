# Contract: Billing/Plans UI

## Page

Route: `GET /Billing/Plans`

Navigation:
- add a left sidebar item for billing plan selection
- label: `Billing` or `Plans`, chosen to fit the existing navigation rhythm
- icon: Font Awesome billing/payment related icon, for example `fa-credit-card`
- active state follows existing `_Navigation.cshtml` conventions

Breadcrumb:
- `Home`
- `Billing`
- `Plans`

## Layout

Use existing Portal layout and INSPINIA conventions:
- `wrapper wrapper-content`
- `ibox`
- Bootstrap grid
- Font Awesome icons
- shared notification stack

Do not introduce a new frontend framework or new frontend pipeline.

## Current status block

Content:
- current plan name
- billing status
- current period end when known
- pending checkout/change message when an intent is waiting for confirmation

Reference:
- `UILib/widgets.html`

## Plan cards

Cards:
- Free
- Basic
- Gold

Each card shows:
- plan name
- price display from DB-backed billing price data where available
- main limits/capabilities from `Plans`/related tables
- current/pending badge
- one primary action

Action states:
- current plan: disabled/current marker
- available paid target: POST form button
- unavailable paid target: disabled with safe reason
- downgrade: requires shared confirmation dialog and explains period-end timing

References:
- `UILib/ecommerce_products_grid.html`
- `UILib/ecommerce_product_list.html`
- `UILib/buttons.html`
- `UILib/sweetalert.html` for UX reference only; implementation uses Portal shared confirmation helper

## Notifications

Use existing Portal conventions:
- TempData-backed success/error/warning notifications
- no raw provider messages
- no stack traces

References:
- `UILib/notifications.html`
- `docs/Portal-UI-Conventions.md`

## Forbidden UI

Do not add:
- credit-card number fields
- Payment Element
- billing address form
- invoice/tax form
- customer portal management page
- public pricing page
- custom modal payment form

`UILib/ecommerce_payments.html` is explicitly an anti-reference for FB-030.

## Accessibility and responsive behavior

- plan cards must stack cleanly on mobile
- button text must fit without overlap
- disabled/unavailable actions must have visible text reason, not color alone
- confirmation dialog copy must include the effective timing for downgrade
- non-payment downgrade state must render as a friendly notification/current-status message without exposing provider internals
- page must remain usable with existing Bootstrap responsive behavior

## UI test contract

- feature-specific Playwright class and test method names must contain `FB030`
- tests must launch through `Portal.UiTests/UiBrowserLauncher.cs`
- coverage must include current/disabled states, checkout action, pending/cancelled/failed/non-payment messages, downgrade confirmation, and desktop/mobile no-overlap checks
