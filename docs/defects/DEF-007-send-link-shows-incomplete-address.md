# DEF-007: The Send Link window and email preview do not show the full link address

| Field | Value |
|---|---|
| Status | New |
| Severity (proposed) | 2, High: if the sent message has the same text, the client cannot open the chat (test plan section 8.4) |
| Priority (proposed) | 2, Should Fix. Final priority is set at bug triage |
| Component | Portal, Send Link window |
| Environment | `https://platform-test.chatby.link` (test), Free plan |
| Found | December 22, 2026 |
| Reproduced | Again on December 22, 2026, at about 17:45 PST |
| Tools | Playwright 1.56.0, Chromium 141, 1920x1080 |
| Test case | TC-25 (AIQO26-704) |
| Reporter | Ray Graves |

## Summary

The Send Link window shows only the last part of the chat link, such as `/9DcOiLw31x`, without the server address. The email preview does not contain the full address either.

## Steps to reproduce

Precondition: signed in to the Portal, with an active chat link.

1. Edit a chat template and open the **Links** tab.
2. Note the full address of the link in the list.
3. Open the row's actions menu and choose **Send Link**.
4. Compare the address in the window and in the email preview with the list.

## Expected result

Both places show the full public address, for example `https://chat-test.chatby.link/9DcOiLw31x`.

Source: `FB-014-send-link-templates/contracts/send-link-modal-contract.md`: the link context shows the "full public URL", and `{{link_url}}` is the "full public URL of selected chat link". TC-25, step 8.

## Actual result

The window shows `/9DcOiLw31x`. The full address is missing from the email preview.

## Evidence

Found by an automated check that is no longer in the project. It is kept in Git history: commit `2cdf63d`, `tests/ui/bdd/features/chatby_send_link.feature`, scenario **TC-25 Show the full link address in the Send Link window** and **TC-25 Show the full link address in the email preview**.

```text
Window:
AssertionError: assert '/9DcOiLw31x' == 'https://chat-test.chatby.link/9DcOiLw31x'

Email preview:
AssertionError: assert 'https://chat-test.chatby.link/I6eHByq5Pv' in 'Your ChatBy.Link chat link Your chat link is ready ...'
```

## Impact

- The user cannot check which address will be sent.
- If the real message matches the preview, the client receives a link that does not open.

## Suggested fix

Build the address for the window and for `{{link_url}}` from the link's server address plus its identifier, as the Links list already does.

## Notes and limits

- No real email or SMS was sent, so the delivered message was not checked. If it holds the full address, lower the severity to 3, Medium.
- The SMS preview was not checked.
