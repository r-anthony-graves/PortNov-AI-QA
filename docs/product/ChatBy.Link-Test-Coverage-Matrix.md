# ChatBy.Link: Test Coverage Matrix (MVP)

**Sources**: [ChatBy.Link BRD v1.2](ChatBy.Link-BRD.md), [Feature Backlog](Feature-Backlog.md)
**Scope**: MVP functional areas. Post-MVP items (BRD §10) are listed separately.
**Test case IDs**: not yet assigned. The "Test cases" column is reserved for the IDs once the test case specification exists.

## Status legend

- **Done**: backlog item checked `[x]`
- **Open**: backlog item unchecked `[ ]`, not yet implemented
- **Clarify**: open item that needs a requirements decision before testing

## 1. Coverage matrix

| # | Functional area | Feature IDs | BRD ref | Status | Key test focus | Test cases | Open issues / notes |
|---|---|---|---|---|---|---|---|
| 1 | Foundation and configuration | FB-001, FB-002, FB-021 | §4.1, §5.0, §9 | Done | Business settings read from DB at runtime; no secrets in tracked config; plan and limit changes without redeploy | TBD | None |
| 2 | Authentication and account | FB-003, US-001, US-002 | §5.1 | Done | Email registration with confirmation; email/password sign-in; Google OAuth; account linking when same email is used; error when Gmail-created account signs in with password; SMS OTP only on Pro+ | TBD | None |
| 3 | Profile and settings | FB-035, FB-039 | §5.1 | Done | Profile fields saved and visible to owner only; billing address "same as mailing" toggle; email shown in nav header | TBD | None |
| 4 | Plans and quotas | FB-004, FB-022, FB-040, FB-042 | §8, §9 | Done | Free/Pro/Business limits (messages, active chats, attachments, campaign contacts, parallel threads, SMS); boundary values; quota blocks logged; plan rename does not change limits | TBD | Confirm SMS quota: Pro 50, Business 200 (FB-040) vs BRD §8 table, which lists only capability |
| 5 | Chat template configuration | FB-005, FB-024, FB-028, FB-059, FB-060, FB-063 | §5.2.1 | Done | Create and edit chat (name, prompt, initiator, opening and completion messages); Markdown editor layout and modes; System and User templates (save, load with replace, delete); inline help shown only when resource exists | TBD | Completion message template variables (`{{client_name}}`, `{{date}}`) not covered by any backlog item |
| 6 | Chat link management | FB-006, FB-062 | §5.2.2 | Done | Random link generation and uniqueness; custom link (Business only, conflict error); single-use, reusable, open-limit deactivation; password protection; QR code points to same URL | TBD | None |
| 7 | Link distribution | FB-014, FB-043, FB-069 | §5.7, US-008 | Done | Send by email or SMS with template; default template when none customized; send disabled until permission checkbox ticked; server rejects send without acknowledgment and stores audit timestamp; message quota counted | TBD | None |
| 8 | Client chat (ChatWebApp) | FB-007, FB-065, FB-068 | §5.4, US-009, US-010 | Done | Open link without registration; password gate; pre-chat notice and Enter Chat; mobile and desktop browsers (iOS Safari, Android Chrome, Chrome/Firefox/Edge); logo and background branding; ChatBranding capability gating | TBD | Browser matrix in BRD §7 needs a test environment list |
| 9 | AI conversation and extraction | FB-008, FB-024, FB-027, FB-028, FB-048, FB-050, FB-051, FB-052, FB-053 | §5.2.3, §5.4, US-011 | Done | Streaming replies; incremental JSON update after each message; service fields not exposed in user JSON; completion detection; composite completion gate for structured and appointment flows; "Unknown" shown in Portal when JSON is absent or unparsable | TBD | Historical advanced validation (FB-028 removed) must not be tested as current behavior |
| 10 | Attachments | FB-009, FB-025, FB-026 | §5.4, US-012 | Done | Upload documents and photos; plan restriction (Free: no attachments); size limit; delivery status icons; real-time appearance in Portal without reload | TBD | Maximum attachment size value is set in DB; test value to be confirmed |
| 11 | Session lifecycle | FB-055, US-016 | §5.5, §6.4 | Done (FB-055); **US-016 has no backlog item** | Auto transition to Abandoned after `AbandonedTimeout` (baseline 5 min); event sent once; re-entry shows "Unable to enter chat"; `FailedRecoverable` sessions excluded; block a session | TBD | US-016 (block session) has no FB item and no defined behavior |
| 12 | Operator hybrid mode | FB-011, US-014, US-015 | §5.5 | Done | Real-time message view; Pause bot stops AI; operator messages reach client; resume bot; parallel AI and operator messages when not paused; no edit or delete of sent messages | TBD | None |
| 13 | Session dashboard and analytics | FB-010, FB-019, FB-056, US-017, US-018 | §5.9.2, §6.5 | Done | Chat and session lists, statuses, filters; session transcript and collected fields; KPIs (completion rate, abandoned sessions, active chats, average time); drop-off by question | TBD | KPI values depend on FB-055 status logic |
| 14 | Events, notifications, webhooks | FB-012, FB-013 | §5.6 | Done | Event catalog (Chat Completed, Started, Abandoned, Attachment Uploaded, Operator Attention, Failed); email address confirmation by one-time code; webhook JSON POST; delivery status and retries; placeholders in body | TBD | Retry count and interval not stated in docs |
| 15 | Export | FB-036, FB-064 | §5.6, US-019 | Done | Export by template, status, period, text or ID; formats JSON, CSV, XLSX, PDF; local-time columns added while UTC columns kept | TBD | BRD §5.6 lists JSON and CSV only; XLSX and PDF come from FB-036 |
| 16 | Contacts | FB-057 | — (not in BRD) | Done | Contact created or updated only when phone or email exists; dedup by normalized phone or email within one account; Sessions filter; delete removes contact link but not sessions | TBD | No BRD section defines Contacts; requirements source is backlog only |
| 17 | Calendars and appointment booking | FB-047, FB-048, FB-050, FB-051, FB-052, FB-053, FB-054, FB-058, FB-064 | — (not in BRD) | Done | Calendar CRUD; one calendar per template; booking horizon, weekdays, excluded dates, capacity, duplicate booking; confirmation before add; month view; public ICS link with token and publication period; timezone handling (`Calendar.TimeZoneId`); server-only final booking | TBD | Not in BRD. Scope set only by backlog. Google Calendar out of scope |
| 18 | Campaigns | FB-015, FB-016, FB-017 | §5.8 | **Open** | Draft, scheduled, running, paused, completed, cancelled lifecycle; CSV and manual contact import; dedup; contact limits (Free 5, Pro 300, Business 1500); parallel thread limits (1, 5, 20); no repeat contact in same campaign; progress and summary report | TBD | Not implemented. Cannot be tested yet |
| 19 | Billing and payments | FB-029, FB-030, FB-032 | §8, §11, US-020, US-021, US-022 | Done | Stripe Checkout; plan assignment only after provider confirmation; payment error message; usage vs plan limit; limit approach notification | TBD | None |
| 20 | Billing management and lifecycle | FB-031, FB-033, FB-037, FB-041 | §8, §11 | **Open** | Billing account page; past_due, canceled, unpaid, payment failed handling; grace behavior; no deletion of chats or history; webhook reconciliation for unmatched events; Limit row order in Subscription card | TBD | FB-031, FB-033, FB-037, FB-041 unchecked. FB-037 needs a recovery mechanism decision |
| 21 | Technical support | FB-045, FB-046, FB-066 | — (not in BRD) | Done | Floating support widget; RAG bot response; ticket intent collects issue, login, severity, contact method; email delivery; confirmation (24 h) on success; retry message on failure | TBD | Not in BRD. Ticket recipient address is hardcoded in backlog; confirm it is configuration |
| 22 | Onboarding | FB-067, FB-071 | — (not in BRD) | Done | Tour steps for new users; per-user display state and global End Tour; Quick Setup agent creates template, optional calendar, and link; UI state cleared on leaving page; full conversation stored | TBD | Not in BRD |
| 23 | Observability and attribution | FB-018, FB-038, FB-049, FB-070 | §5.9, §7 | Done | Business metrics without PII; debug panel visible only to matching accounts; debug log with secret redaction; attribution parameters kept through registration; conversion events deduplicated | TBD | **Conflict: BRD §5.9 specifies ELK; FB-018 specifies Grafana.** Decide the target before testing |
| 24 | Security and compliance | FB-020, FB-021 (done part) | §7, §11 | **Open** (FB-020) | TLS 1.2+ in transit; ASP.NET Core Identity password hashing; no secrets in source; CCPA checks; PII boundaries in metrics and logs; authorization audit; retention rules | TBD | FB-020 unchecked. BRD §7 names CCPA only; HIPAA deferred |
| 25 | Personalized chats | FB-023 | — (not in BRD) | **Clarify** | Pass client name and external identifiers into a session; greeting uses name only when stored safely; precedence among API, context, and link values; behavior for missing or untrusted context | TBD | Input format, allowed fields, PII rules, and precedence are not defined yet. Not testable until clarified |

## 2. Post-MVP items (excluded from this matrix)

| Feature | Source |
|---|---|
| Multi-user and team accounts | BRD §10 |
| Google Calendar integration | BRD §10 |
| AI scoring and answer ranking | BRD §10 |
| Request deduplication | BRD §10 |
| Typing-speed analytics | BRD §10 |
| Formal SLA and uptime guarantee | BRD §10 |
| Direct billing and invoicing (FB-034) | BRD §10, backlog |
| Native mobile app | BRD §10 |

## 3. Requirement gaps and conflicts

1. **US-016 (block a session)** is in the BRD but has no backlog item and no defined behavior.
2. **Metrics platform:** BRD §5.9 says ELK (Elasticsearch, Logstash, Kibana). FB-018 says Grafana.
3. **Attachments on Free:** BRD §5.4 describes client attachments without a plan condition. The plan table (§8) and FB-040 say Free has no attachments. Confirm which applies to the client side.
4. **Custom link plan gate:** BRD §5.2.2 says custom links are Business-only. Confirm FB-006 enforces this.
5. **Completion message variables** (`{{client_name}}`, `{{date}}`, BRD §5.2.1) have no backlog item that tests them.
6. **Contacts, Calendars, Support, Onboarding** are present in the backlog but absent from the BRD. Their requirements source is the backlog alone.
7. **Campaigns (FB-015–017)** are open, so no test can run against them yet.
8. **FB-023 (personalized chats)** needs clarification before testing.

## 4. Coverage summary

- MVP functional areas: 25
- Done: 21 areas (see Status column; area 11 is Done with US-016 gap, area 20 is Open)
- Open: 3 areas (#18 Campaigns, #20 Billing management and lifecycle, #24 Security and compliance)
- Clarify: 1 area (#25 Personalized chats)
- Test cases assigned: 0 (TBD column to be filled when the test case specification is created)
