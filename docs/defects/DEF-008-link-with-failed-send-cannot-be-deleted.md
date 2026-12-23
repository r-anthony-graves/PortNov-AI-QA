# DEF-008: A chat link cannot be deleted after a failed send

| Field | Value |
|---|---|
| Status | New |
| Severity (proposed) | 3, Medium: one action fails for links in this state (test plan section 8.4) |
| Priority (proposed) | 3, Fix When Have Time. Final priority is set at bug triage |
| Component | Portal, chat links |
| Environment | `https://platform-test.chatby.link` (test), Free plan |
| Found | December 22, 2026 |
| Reproduced | Again on December 22, 2026, at about 17:45 PST |
| Tools | Playwright 1.56.0, Chromium 141, 1920x1080 |
| Test case | TC-25 (AIQO26-704) |
| Reporter | Ray Graves |

## Summary

After an attempt to send a chat link to an invalid address, the link can no longer be deleted. The Portal shows "Chat link could not be deleted. Please try again.", and trying again gives the same result.

## Steps to reproduce

Precondition: signed in to the Portal, with a chat link that can be thrown away. **The link stays in the account afterwards.**

1. Edit a chat template and open the **Links** tab.
2. Choose **Send Link** for the link.
3. Enter the recipient `qa.client@`, tick the permission box and send. The send is refused.
4. Open the **Links** tab again.
5. Choose **Delete Link** for the same link and confirm.

## Expected result

The link is deleted and leaves the list.

Source: `FB-006-chat-links/spec.md`, FR-011: the owner can "activate, deactivate and delete the link".

## Actual result

The link stays in the list with the send status `ValidationFailed`. The message is "Chat link could not be deleted. Please try again."

## Evidence

Found by an automated check that is no longer in the project. It is kept in Git history: commit `2cdf63d`, `tests/ui/bdd/features/chatby_send_link.feature`, scenario **TC-25 Delete a link after a failed send**.

```text
AssertionError: assert 'QA BDD send' not in ['QA BDD live chat', 'QA BDD window', 'QA BDD send']
```

## Impact

- One typing mistake in a recipient leaves a link that the owner cannot remove.
- The message suggests trying again, which does not help.

## Suggested fix

Find out why the delete is refused. A likely cause is the stored send record that still refers to the link. Hide the link (soft delete) or handle its send records first.

## Notes and limits

- The cause above is a guess. The server log was not available.
- Links that were never sent can be deleted, so the failed send makes the difference.
- Not checked: a link with a successful send, because no real message was sent.
