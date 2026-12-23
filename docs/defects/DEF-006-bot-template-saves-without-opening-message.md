# DEF-006: A chat template that starts with the bot saves without an opening message

| Field | Value |
|---|---|
| Status | New |
| Severity (proposed) | 3, Medium: a required field is not enforced; the user can fill it in (test plan section 8.4) |
| Priority (proposed) | 2, Should Fix. Final priority is set at bug triage |
| Component | Portal, chat template editor |
| Environment | `https://platform-test.chatby.link` (test), Free plan |
| Found | December 22, 2026 |
| Reproduced | Again on December 22, 2026, at about 17:45 PST |
| Tools | Playwright 1.56.0, Chromium 141, 1920x1080 |
| Test case | TC-09 (AIQO26-794) |
| Reporter | Ray Graves |

## Summary

When **Bot** is the dialog initiator, the opening message is required. The editor saves the template with an empty opening message and shows no error.

## Steps to reproduce

Precondition: signed in to the Portal, with an existing chat template.

1. Open **Chat Templates** and edit the template.
2. Set the dialog initiator to **Bot**.
3. Clear **Opening message**.
4. Save the template, then open it again.

## Expected result

An error on **Opening message**. The template is not saved, and the other entered values are kept.

Source: `FB-005-chat-template-settings/spec.md`, FR-002 and User Story 1, scenario 2.

## Actual result

The template is saved with no error. After reopening, the initiator is **Bot** and the opening message is empty.

## Evidence

Found by an automated check that is no longer in the project. It is kept in Git history: commit `2cdf63d`, `tests/ui/bdd/features/chatby_templates.feature`, scenario **TC-09 Require an opening message when the bot starts, not \<case>**.

```text
The saved initiator should still be the old value, Client:
AssertionError: assert 'Bot' == 'Client'
```

## Impact

- A template can be saved in a state the requirements forbid: the bot should speak first but has nothing to say.

## Suggested fix

Validate on the server that the opening message is not empty when the initiator is Bot, and show the error next to the field.

## Notes and limits

- Checked by editing an existing template. Creating a new one was not checked, because the account is at its limit of 3 templates.
- What a client sees when opening such a chat was not checked.
- The test restores the template afterwards.
