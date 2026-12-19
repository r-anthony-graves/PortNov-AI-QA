# ChatBy.Link MVP: Test Plan (10 Test Cases)

**Sources**: `docs/ChatBy.Link-BRD.md` (v1.2), `docs/Feature-Backlog.md`, and the specs in `specs/FB-003`, `FB-004`, `FB-006`, `FB-007`, `FB-008`, `FB-009`, `FB-011`.
**Baseline**: the MVP prompt flow after FB-028 (`Dialog instructions` + `Extraction rules`). Strict required-field validation, criticality levels, and conditional branching are out of MVP scope.

## 1. Scope and approach

- **In scope**: authentication, public link resolution, password gate, chat transcript, AI streaming and interrupted-stream handling, plan quotas, attachments, and operator pause/resume.
- **Out of scope**: campaigns, calendars, billing and Stripe, ELK metrics, and email/SMS event notifications (FB-012/013 beyond the cases listed).
- **Environments**: local development (`Portal` + `ChatWebApp` + shared MS SQL). AI tests use the LiteLLM test target `litellm.corp.ltaresearch.com` with model `llama3`, as stated in FB-008. The API key must come from a local secret, never from tracked files.
- **Viewports**: iOS Safari, Android Chrome, and desktop Chrome/Firefox/Edge (FB-007 FR-019).
- **Priority**: P1 = security, data integrity, or core flow. P2 = important behavior. P3 = edge case.

## 2. Test cases

### TC-01: Unconfirmed email account cannot sign in (P1)
- **Feature**: FB-003 Authentication. **Trace**: FR-002, SC-001.
- **Preconditions**: a new account is registered with email and password, and the confirmation email has not been clicked.
- **Steps**:
  1. Register with a new email and password.
  2. Attempt to sign in with the correct credentials before confirming.
  3. Click the confirmation link, then sign in again.
- **Expected**: step 2 is refused with a clear message. Step 3 succeeds, and a `UserProfile` exists with the `user` role.
- **Negative check**: if the confirmation email fails to send, the Identity user is deleted and a registration error is shown (FR-007).

### TC-02: Google-only account gets a "use Google sign-in" prompt on password login (P2)
- **Feature**: FB-003. **Trace**: BRD 5.1, FR-009, FR-010.
- **Preconditions**: an account was created through Google OAuth. It has no password.
- **Steps**:
  1. Attempt email/password sign-in with that email.
  2. Sign in with Google using the same verified email.
- **Expected**: step 1 returns an authentication error that advises Google sign-in. Step 2 signs in to the same account (no duplicate user created).

### TC-03: Public link resolver returns the correct status for each state (P1)
- **Feature**: FB-006 Chat links. **Trace**: FR-016, FR-017, SC-005.
- **Preconditions**: links exist for each state: active, inactive, open limit reached, password required, and a non-existent identifier.
- **Steps**: open `{serverBaseUrl}/{identifier}` in `ChatWebApp` for each link. Also call the Portal link-resolution API directly.
- **Expected**: each link returns ready, inactive, limitReached, passwordRequired, or notFound respectively. The API and the UI agree. The response does not reveal the owner, the template, or the password.

### TC-04: Users cannot manage links on another user's template (P1)
- **Feature**: FB-006 and FB-005. **Trace**: FR-013, BRD 5.2, SC-003 (FB-006), SC-003 (FB-005).
- **Preconditions**: User A owns template T and a link L. User B is signed in.
- **Steps**:
  1. As User B, open the link settings for T directly by URL, and try to edit, deactivate, and delete L.
  2. As User B, try to open T's edit page.
- **Expected**: every action is blocked with no content leaked. Ideally the response is 403/404 with no template details. User A's link and template are unchanged.

### TC-05: Wrong password keeps the client on the gate and does not count as an open (P1)
- **Feature**: FB-007 Password gate. **Trace**: FR-003, FR-015, SC-002, SC-003.
- **Preconditions**: a password-protected link with an open limit of 3. Current open count is 0.
- **Steps**:
  1. Enter an incorrect password 5 times.
  2. Enter the correct password.
  3. Refresh the page.
- **Expected**: after the wrong attempts, the gate stays and no chat session is created. The open count stays at 0. After the correct password, the chat UI opens and the open count increases by 1. Refreshing within the same browser session does not increase it again (FR-016, SC-007). The password is not shown in responses or logs.

### TC-06: Five consecutive messages keep their order after refresh (P2)
- **Feature**: FB-007 transcript. **Trace**: FR-008, FR-010, FR-011, SC-004, SC-005.
- **Preconditions**: an active unprotected link. Test on a 375×812 mobile viewport.
- **Steps**:
  1. Send 5 text messages in quick succession, including one with leading or trailing spaces.
  2. Refresh the page.
  3. Double-tap the send button on one message.
- **Expected**: all 5 messages appear in order after the refresh, each with a sender role and timestamp. The double-tap creates only one stored message (FR-013). The composer and the last message stay visible with no overlap. Empty messages are rejected.

### TC-07: AI reply streams and an interrupted stream is not saved as a completed reply (P1)
- **Feature**: FB-008 AI dialog. **Trace**: FR-002c, FR-004a, FR-015, SC-001, SC-010, SC-011.
- **Preconditions**: the LiteLLM test target and `llama3` are reachable. The API key comes from a local secret.
- **Steps**:
  1. Send a message. Record the time to the first token.
  2. Let a reply finish, then check the transcript.
  3. Send another message and cut the network mid-stream.
  4. Refresh and check the transcript.
- **Expected**: the first tokens appear within 3 seconds in 95% of runs. The completed reply is stored once. The interrupted reply is either absent or stored as a partial/interrupted state, never as a completed reply. The client sees a recoverable error state. The transcript has no duplicates. Logs contain no API key and no full transcript body (SC-008).

### TC-08: Quota blocks at the limit, rejected actions are not charged, and parallel requests cannot exceed the limit (P1)
- **Feature**: FB-004 Plans and quotas. **Trace**: FR-005, FR-006, FR-015, SC-001.
- **Preconditions**: a test user on a plan with a monthly message limit of N, with usage at N−1.
- **Steps**:
  1. Send one message. Confirm usage is N.
  2. Send another message. Confirm it is blocked with a human-readable reason.
  3. Check the usage counter after the blocked attempt.
  4. Fire N parallel sends from two sessions at usage N−1.
  5. Override the usage for the next period and confirm it resets at 00:00 on the first day of the month.
- **Expected**: step 2 is blocked with no internal table names in the message. The blocked attempt is not counted. In step 4 only one parallel send succeeds, with no over-consumption. The usage history is kept after a reset (FR-009a).

### TC-09: Attachments are validated by type, size, plan, and ownership (P1)
- **Feature**: FB-009 Attachments. **Trace**: FR-001, FR-004, FR-005, FR-007, SC-002, SC-003.
- **Preconditions**: a session with the Attachments capability enabled. A second user owns another session.
- **Steps**:
  1. Upload a PDF within the size limit. Confirm it appears in the session list.
  2. Upload an `.exe` file, and a file just over the maximum size.
  3. Using the second user's account, request the first attachment's download URL.
  4. Upload from a Free plan account, where the feature may be off (see the conflict list below).
- **Expected**: step 1 succeeds. Step 2 is rejected before an attachment appears, with a friendly error that reveals no storage paths or stack traces. Step 3 is denied. Step 4 is rejected with a plan-limit message if the plan disallows attachments; the expected behavior depends on resolving conflict C3.

### TC-10: Operator messages require a paused bot, and pause/resume is audited (P1)
- **Feature**: FB-011 Hybrid operator mode. **Trace**: FR-004, FR-005, FR-008, FR-010, FR-010a, FR-012, FR-014, FR-015.
- **Preconditions**: an active session that the owner can see, with the bot running.
- **Steps**:
  1. Send an operator message from the UI without pausing. Then POST one directly to the endpoint.
  2. Press `Pause bot`. Send a client message. Confirm no AI reply starts.
  3. Send an operator message. Confirm it appears in both the client and owner transcripts without a refresh.
  4. Press `Resume bot`. Send a client message.
  5. Send an empty or whitespace-only operator message, and an over-length one. Press pause and resume twice quickly.
- **Expected**: steps 1 and 5 are rejected server-side with no transcript change. Step 2 gives no AI reply. Step 3 is shown in real time. Step 4 restarts the AI. Audit records hold the timestamp and user id for each pause, resume, and operator message. The final state is consistent with no duplicate corruption.

## 3. Documentation conflicts found (resolve before sign-off)

These gaps are in the docs themselves. The test cases above follow the most recent decision where possible.

| # | Conflict | Sources | Impact |
|---|---|---|---|
| C1 | Strict required fields, criticality levels, and conditional branches still appear as requirements, though FB-028 removed them from the MVP. | FB-005 FR-004–008; FB-008 FR-003, FR-005–012; BRD 5.3 and 5.4 | Testers may build tests for removed behavior. TC-07 follows the prompt flow. |
| C2 | Plan names differ: Free/Pro/Business in the BRD vs Free/Basic/Gold in FB-004. | BRD 5.8.1; FB-004 FR-002 | Limits and quota tests cannot be written unambiguously. |
| C3 | Attachments are allowed on Free in FB-009 FR-001, but disabled on Free in FB-040. | FB-009 FR-001; FB-040 | Drives TC-09 step 4. |
| C4 | Operator messages during an active bot: the BRD allows parallel sending, but FB-011 FR-010 forbids it in the first slice. | BRD 5.5; FB-011 FR-010 | TC-10 follows FB-011. |

## 4. Entry and exit criteria

- **Entry**: a local stack runs (`Portal`, `ChatWebApp`, MS SQL seeded). The LiteLLM test target responds. Test accounts exist for each plan.
- **Exit**: all P1 cases pass. No P1 defects are open. P2 failures are either fixed or accepted by the product owner. Conflicts C1–C5 are resolved or explicitly accepted.

## 5. Traceability

| TC | Feature | Requirements | Priority |
|---|---|---|---|
| TC-01 | FB-003 | FR-002, FR-007, SC-001 | P1 |
| TC-02 | FB-003 | FR-009, FR-010 | P2 |
| TC-03 | FB-006 | FR-016, FR-017, SC-005 | P1 |
| TC-04 | FB-006, FB-005 | FR-013, SC-003 | P1 |
| TC-05 | FB-007 | FR-003, FR-015, FR-016, SC-002, SC-003 | P1 |
| TC-06 | FB-007 | FR-008, FR-010–013, SC-004, SC-005 | P2 |
| TC-07 | FB-008 | FR-002c, FR-004a, FR-015, SC-001, SC-010, SC-011 | P1 |
| TC-08 | FB-004 | FR-005, FR-006, FR-015, SC-001 | P1 |
| TC-09 | FB-009 | FR-001, FR-004, FR-005, FR-007 | P1 |
| TC-10 | FB-011 | FR-004, FR-010a, FR-012, FR-014, FR-015 | P1 |
