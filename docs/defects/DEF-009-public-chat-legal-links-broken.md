# DEF-009: Terms of service and Privacy Policy links do not work on the public chat page

| Field | Value |
|---|---|
| Status | New |
| Severity (proposed) | 3, Medium: incorrect links; the pages exist at another address (test plan section 8.4) |
| Priority (proposed) | 2, Should Fix. Final priority is set at bug triage |
| Component | Public chat (ChatWebApp), pre-chat notice |
| Environment | `https://platform-test.chatby.link` (test), Free plan |
| Found | December 22, 2026 |
| Reproduced | Again on December 22, 2026, at about 17:45 PST |
| Tools | Playwright 1.56.0, Chromium 141, 1920x1080 |
| Test case | TC-28 (AIQO26-707) |
| Reporter | Ray Graves |

## Summary

The notice before a chat says that entering means agreeing to the Terms of service and Privacy Policy. Both links open a page that says "This chat link does not exist or is not available."

## Steps to reproduce

Precondition: an active public chat link.

1. Open the public chat link in a private window, signed out.
2. On the notice, click **Terms of service**.
3. Go back and click **Privacy Policy**.

## Expected result

Each link opens the public legal page on the Portal, without signing in.

Source: `FB-068-pre-chat-notice/contracts/pre-chat-notice-contract.md`: the links go to the "public Terms page" and "public Privacy page", built from `Server__BaseUrl`.

## Actual result

The links are `/Terms` and `/Privacy`, so they stay on the chat site. The chat site treats them as chat link names.

| Link | Address opened | Status | Page text |
|---|---|---|---|
| Terms of service | `https://chat-test.chatby.link/Terms` | 200 | This chat link does not exist or is not available. |
| Privacy Policy | `https://chat-test.chatby.link/Privacy` | 200 | This chat link does not exist or is not available. |

The real pages work: `https://platform-test.chatby.link/Terms` and `https://platform-test.chatby.link/Privacy` both open signed out.

## Evidence

Found by an automated check that is no longer in the project. It is kept in Git history: commit `2cdf63d`, `tests/ui/bdd/features/chatby_public_chat.feature`, scenario **TC-28 Read the \<link> without signing in**.

```text
The page has no heading with the expected title:
AssertionError: assert 'Terms' in ''
AssertionError: assert 'Privacy' in ''
```

## Impact

- A client is asked to agree to documents that they cannot read from the page.
- This may be a legal or compliance concern. The product owner should judge that.

## Suggested fix

Set `Server__BaseUrl` for the chat site. The contract allows relative links only when both sites share one host, which is not the case here.

## Notes and limits

- That the setting is missing is a guess from the relative links. The configuration was not visible.
- Only the test site was checked.
