# ChatBy.Link: Session 2 — Test Coverage and Test Cases

**Scope**: FA-02 User profile and account settings, FA-03 Quick Setup, FA-04 Chat-template management, FA-05 Prompt editor and reusable templates, FA-06 Chat links and access controls
**Sources**: `ai_qa_docs/docs/ChatBy.Link-BRD.md` (§5.2.1, §5.2.2, §8), `ai_qa_docs/docs/Feature-Backlog.md`, feature specs under `ai_qa_docs/specs/` (FB-005, FB-006, FB-024, FB-028, FB-035, FB-039, FB-059, FB-060, FB-062, FB-071) and related fixes (FIX-060, FIX-061, FIX-063, FIX-083, FIX-086, FIX-088, FIX-089, FIX-090, FIX-092)
**Test environment**: Portal `http://localhost:64921` (docker compose stack from `Util/docker-compose.yml`); ChatWebApp public base URL from `Server__ChatBaseUrl`, default `https://chatby.link`
**Test accounts** (to be seeded before execution): `qa.free@example.test` (Free plan), `qa.pro@example.test` (Pro plan), `qa.business@example.test` (Business plan), `qa.other@example.test` (second owner for authorization checks). Password: per seed script.
**Date**: 2026-11-19

---

## 1. Estimation approach

Execution estimates are for **one manual run** of a test case by a tester who knows the Portal, including setup, steps, result check and basic logging of a defect if found.

| Size | Minutes | Used for |
|---|---:|---|
| S | 5 | Single-page check, 3–6 steps, no data preparation |
| M | 10 | Form flow with validation or reload, 7–12 steps, one preconditions set |
| L | 20 | Multi-page or multi-account flow, AI interaction, data verification in a second place (list, DB, ChatWebApp) |

Area estimate = sum of its test cases + **20% overhead** for environment setup, test data reset and defect reporting, rounded up to the nearest 0.5 h.

---

## 2. Test coverage matrix

| Area | Functional area | Feature IDs | Requirements covered | Test cases | Smoke / High / Medium / Low (Smoke cases are also counted in High) | Raw minutes | Estimate (with 20%) |
|---|---|---|---|---|---|---|---:|
| FA-02 | User profile and account settings | FB-035, FB-039 | FB-035 FR-001…FR-012, AUTH-001, AUTH-003; FB-039 FR-001…FR-005 | 10 | 2 / 6 / 4 / 0 | 70 | **1.5 h** |
| FA-03 | Quick Setup | FB-071, FIX-089, FIX-090, FIX-092 | FB-071 FR-001…FR-003, FR-005…FR-016, FR-020…FR-022, AUTH-001, AUTH-003 | 11 | 2 / 7 / 4 / 0 | 150 | **3.0 h** |
| FA-04 | Chat-template management | FB-005, FB-024, FB-028, FB-022 (quota touchpoint), FIX-086 | FB-005 FR-001…FR-003, FR-013, AUTH-003; FB-024 FR-002; FB-028 FR-001…FR-003, FR-012 | 11 | 2 / 7 / 4 / 0 | 95 | **2.0 h** |
| FA-05 | Prompt editor and reusable templates | FB-059, FB-060 | FB-059 FR-003…FR-014, FR-018, AUTH-004; FB-060 FR-001…FR-020, FR-022, FR-024, AUTH-002 | 12 | 1 / 6 / 6 / 0 | 105 | **2.5 h** |
| FA-06 | Chat links and access controls | FB-006, FB-062, FIX-060, FIX-061, FIX-063, FIX-083, FIX-088; BRD §5.2.2 | FB-006 FR-001, FR-003…FR-005, FR-008…FR-013, FR-016, AUTH-003, AUTH-005, AUTH-006; FB-062 FR-001…FR-008 | 16 | 3 / 11 / 5 / 0 | 150 | **3.0 h** |
| | **Total** | | | **60** | **10 / 37 / 23 / 0** | **570** | **12.0 h** |

Rough plan: 1.5 tester-days for a full pass. Smoke subset (10 cases, 95 min raw, about 2 h with overhead) is suitable for a build acceptance run.

### 2.1 Coverage notes and gaps

1. **Completion message variables** (`{{client_name}}`, `{{date}}`, BRD §5.2.1): no backlog item or spec covers substitution; TC-04-FB-005-09 only checks that the text is saved as entered. Runtime substitution is out of this scope.
2. **Custom link plan gate**: BRD §5.2.2 says Business only; FB-006 spec says "Gold"; FIX-088 confirms Pro must **not** have it. Test cases assume Business = yes, Pro = no, Free = no.
3. **Case sensitivity of custom identifier**: FB-006 FR-005 says *case-insensitive* uniqueness; the border-case text says comparison is "case-sensitive" but then gives the case-insensitive example (`mychat` vs `MyChat` must not coexist). Test cases follow FR-005 (case-insensitive).
4. **Random identifier length and character set** are stored in DB; the exact values must be read from `ChatLinkSettings` (or equivalent) before running TC-06-FB-006-01.
5. **Field length limits for Business Name and address components** are "fixed in planning and Database schema" (FB-035 FR-007/FR-008) and are not in the spec; the test uses 151 chars for First/Last Name (limit 150) and a 500-char string for other fields as an over-limit probe.
6. **Quick Setup AI answers are non-deterministic**: FA-03 cases assert on structure (steps, confirmation, artifacts created) rather than exact generated text, except the fixed initial message in FR-003.
7. **Quick Setup transcript persistence** (FB-071 FR-020/FR-021) needs read access to the MS SQL database; marked as DB verification in the step.

---

## 3. Test cases

Format: `TC-<area>-<feature>-<nn> — Title`, Priority, Preconditions, Steps (Action / Data / Expected result), Final expected result, Estimate.
Priority: **High** = core path or security; **Medium** = validation, alternate path, UI rule; **Low** = cosmetic. "Smoke" marks the build-acceptance subset.

---

## FA-02 User profile and account settings (FB-035, FB-039)

### TC-02-FB-035-01 — Open Profile page from User Settings menu (Smoke)

Priority: High
Estimate: S (5 min)
Preconditions: `qa.pro@example.test` is logged in; the account has a saved profile with First Name `Alex`.

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | Open url | `http://localhost:64921/Chats` | Authorized Portal page with left sidebar is shown |
| 2 | Click the profile dropdown in the sidebar `nav-header` | — | Dropdown opens with `Profile`, `Subscription`, `Logout` |
| 3 | Click `Profile` | — | Profile page opens; header `Profile`, section `Contact Information` |
| 4 | Check field `First Name` | — | Shows `Alex` (stored value) |
| 5 | Check the form contents | — | Fields present: `First Name`, `Last Name`, `Business Name`, Mailing address (`Street`, `City`, `State`, `ZIP`, `Country`), checkbox `Billing address is the same as mailing address`, Billing address block, button `Save` |

Expected result: Profile page is reached in 2 clicks and shows the current user's stored contact information.

---

### TC-02-FB-035-02 — Save full contact information and verify persistence (Smoke)

Priority: High
Estimate: M (10 min)
Preconditions: `qa.pro@example.test` logged in; Profile page open; checkbox same-as-mailing is **off**.

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | Type into `First Name` | `Alex` | Value accepted |
| 2 | Type into `Last Name` | `Taylor` | Value accepted |
| 3 | Type into `Business Name` | `Taylor Leasing LLC` | Value accepted |
| 4 | Type into Mailing `Street` | `100 Main St` | Value accepted |
| 5 | Type into Mailing `City` | `Austin` | Value accepted |
| 6 | Type into Mailing `State` | `TX` | Value accepted |
| 7 | Type into Mailing `ZIP` | `78701` | Value accepted |
| 8 | Type into Mailing `Country` | `USA` | Value accepted |
| 9 | Type into Billing `Street`, `City`, `State`, `ZIP`, `Country` | `200 Oak Ave`, `Dallas`, `TX`, `75201-1234`, `USA` | Values accepted |
| 10 | Click `Save` | — | Success notification appears in the notification stack; no page error |
| 11 | Reload the page (F5) | — | All 13 values from steps 1–9 are shown exactly as entered |
| 12 | Check browser address bar after save | — | URL contains no name or address values (no PII in query string) |

Expected result: All contact fields are saved, survive reload and belong to the current user.

---

### TC-02-FB-035-03 — Billing address same as mailing: billing block not required and effective billing follows mailing

Priority: High
Estimate: M (10 min)
Preconditions: Profile saved as in TC-02-FB-035-02.

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | Tick checkbox `Billing address is the same as mailing address` | — | Billing address block is disabled or hidden |
| 2 | Click `Save` | — | Success notification; no validation error for billing fields |
| 3 | Reload the page | — | Checkbox is ticked; billing block stays disabled/hidden |
| 4 | Change Mailing `Street` | `101 Main St` | Value accepted |
| 5 | Click `Save` and reload | — | Checkbox still ticked; effective billing address (when shown or when checkbox is unticked) equals Mailing: `101 Main St`, `Austin`, `TX`, `78701`, `USA` |

Expected result: With the checkbox on, the user never re-enters a billing address and the effective billing address tracks the mailing address.

---

### TC-02-FB-035-04 — Turn off same-as-mailing and save a separate billing address

Priority: High
Estimate: S (5 min)
Preconditions: Checkbox same-as-mailing is **on** and saved (TC-02-FB-035-03).

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | Untick checkbox `Billing address is the same as mailing address` | — | Billing address block becomes enabled/visible and editable |
| 2 | Type into Billing `Street`, `City`, `State`, `ZIP`, `Country` | `300 Pine Rd`, `Houston`, `TX`, `77002`, `USA` | Values accepted |
| 3 | Click `Save` | — | Success notification |
| 4 | Reload the page | — | Checkbox unticked; Billing shows `300 Pine Rd / Houston / TX / 77002 / USA`; Mailing is unchanged |

Expected result: A separate billing address is stored and displayed independently of the mailing address.

---

### TC-02-FB-035-05 — Over-length field is rejected inline without losing input

Priority: Medium
Estimate: M (10 min)
Preconditions: Profile page open.

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | Type into `First Name` | 151-character string `A…A` | Value accepted by the control |
| 2 | Type into `Last Name` | `Taylor` | Value accepted |
| 3 | Click `Save` | — | No success notification; inline error shown next to `First Name` (max 150) |
| 4 | Check all other fields | — | Entered values are still present (not cleared) |
| 5 | Reload the page | — | `First Name` shows the previously saved value (151-char value was not stored or truncated) |

Expected result: Server-side validation blocks the save, the user keeps their input for correction, and the database is not truncated.

---

### TC-02-FB-035-06 — Invalid ZIP and State values are rejected

Priority: Medium
Estimate: S (5 min)
Preconditions: Profile page open.

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | Type into Mailing `ZIP` | `ABCDE` | Value accepted by the control |
| 2 | Type into Mailing `State` | 500-character string | Value accepted by the control |
| 3 | Click `Save` | — | Inline errors next to `ZIP` (must be US ZIP or ZIP+4) and `State` (too long); nothing saved |
| 4 | Replace `ZIP` with `78701-1234` and `State` with `TX`, click `Save` | — | Success notification |

Expected result: ZIP accepts only ZIP / ZIP+4 format, State is length-limited, and valid corrections save.

---

### TC-02-FB-035-07 — Empty optional fields are saved as empty, not placeholders

Priority: Medium
Estimate: S (5 min)
Preconditions: Profile has saved values in all fields.

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | Clear `Business Name` and all Billing fields | — | Fields empty |
| 2 | Click `Save` | — | Success notification (all fields are optional) |
| 3 | Reload the page | — | `Business Name` and Billing fields are empty; no `N/A`, `-` or other fictitious values |

Expected result: Empty values persist as no data.

---

### TC-02-FB-035-08 — Profile is scoped to the owner (another user's profile cannot be read or saved)

Priority: High
Estimate: M (10 min)
Preconditions: `qa.pro@example.test` has First Name `Alex`; `qa.other@example.test` has First Name `Sam`. Browser dev tools available.

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | Log in as `qa.other@example.test`, open Profile | — | `First Name` shows `Sam`, not `Alex` |
| 2 | Log out; open the Profile URL directly while anonymous | Profile URL copied from step 1 | Redirect to login page |
| 3 | Log in as `qa.other@example.test`; using dev tools, add a hidden form field or edit the POST body to include `UserId` of `qa.pro@example.test`; click `Save` with First Name `Hacked` | `UserId=<pro user id>` | Save either succeeds for `qa.other` only or is rejected; no error reveals the other user's data |
| 4 | Log in as `qa.pro@example.test`, open Profile | — | `First Name` is still `Alex` |

Expected result: Profile load and save use the current identity only; the owner field cannot be overridden from the form.

---

### TC-02-FB-039-01 — Current user's email shown in nav-header instead of `Username`

Priority: High
Estimate: S (5 min)
Preconditions: None.

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | Log in | `qa.pro@example.test` | Dashboard/Chats page opens |
| 2 | Look at the bold identity line in the sidebar `nav-header` | — | Shows `qa.pro@example.test` |
| 3 | Search the page for literal text | `Username` | Not found in the sidebar |
| 4 | Navigate to `Chat Templates`, `Calendars`, `Quick Setup` | — | Identity line shows `qa.pro@example.test` on every page |
| 5 | Click the identity dropdown | — | `Profile`, `Subscription`, `Logout` are present and open as before |

Expected result: Every authorized page shows the signed-in account email; the placeholder is gone and dropdown behavior is unchanged.

---

### TC-02-FB-039-02 — Nav-header email changes per logged-in account (no cross-user leakage)

Priority: Medium
Estimate: S (5 min)
Preconditions: Two test accounts exist.

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | Log in as `qa.pro@example.test`; read nav-header | — | `qa.pro@example.test` |
| 2 | Click `Logout` | — | Returned to login page |
| 3 | Log in as `qa.other@example.test`; read nav-header | — | `qa.other@example.test` |
| 4 | Open a second browser (incognito) and log in as `qa.pro@example.test` while the first stays open | — | Each browser shows its own email |

Expected result: The value is taken from the current session, not hardcoded or shared.

**FA-02 raw total: 70 min → 84 min → 1.5 h with overhead.**

---

## FA-03 Quick Setup (FB-071, FIX-089, FIX-090, FIX-092)

### TC-03-FB-071-01 — Quick Setup menu item and initial wizard state (Smoke)

Priority: High
Estimate: S (5 min)
Preconditions: `qa.pro@example.test` logged in; at least two active System Templates exist in the catalog.

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | Open url | `http://localhost:64921/Chats` | Sidebar shows `Dashboard`, then `Quick Setup`, then `Chat Templates` in that order |
| 2 | Click `Quick Setup` | — | Page opens with a fixed-height chat panel and a bottom text composer |
| 3 | Read the first assistant message | — | Exactly: `In this wizard, you can quickly configure a Chat Template and explore what the system can do. Please describe the purpose of the chat, or choose one of the ready-made templates below.` |
| 4 | Check below the message | — | System Templates rendered as compact wrapping outline buttons (`btn-success` style) |
| 5 | Inspect composer area | — | No attach/paperclip button, no file input, drag-drop of a file onto the panel does nothing |

Expected result: Quick Setup is reachable from the sidebar, starts fresh with the fixed English message and template buttons, and has no attachment controls.

---

### TC-03-FB-071-02 — Selected template (no calendar) creates Chat Template and default link after confirmation (Smoke)

Priority: High
Estimate: L (20 min)
Preconditions: An active System Template without calendar intent exists (e.g. `Customer Feedback Survey`). Note the current count of templates in `Chat Templates`.

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | Open `Quick Setup` | — | Initial state as in TC-03-FB-071-01 |
| 2 | Click template button | `Customer Feedback Survey` | Agent acknowledges the selection and asks for a chat title (FIX-089); it does **not** ask any question about template content |
| 3 | Type into composer and send | `QS Feedback Nov` | Agent shows a concise setup summary (title, template, default link parameters) and asks for confirmation |
| 4 | Open `Chat Templates` in another tab before confirming | — | No new template created yet |
| 5 | Return and confirm | `yes` | Final assistant message contains the public chat URL rendered as a clickable link; the link message appears **once** (FIX-090) |
| 6 | Open `Chat Templates` | — | New template `QS Feedback Nov` is listed for this owner; count increased by 1 |
| 7 | Open `Edit` on the new template → `Template` tab | — | `System Prompt` equals the System Template body; `Title` = `QS Feedback Nov`; fields are editable with the standard editor |
| 8 | Open `Links` tab | — | Exactly one link: random identifier, `Reusable`, no open limit, no password, `Active`, default server |
| 9 | Click the final URL from step 5 | — | ChatWebApp opens in ready state (not "not found" or "inactive") |

Expected result: One Chat Template and one default active link are created only after explicit confirmation, through the standard template mechanism.

---

### TC-03-FB-071-03 — Selected Bot-initiated template does not auto-generate opening/completion messages (FIX-092)

Priority: Medium
Estimate: M (10 min)
Preconditions: An active System Template whose metadata sets `DialogInitiator=Bot`.

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | Run the selected-template flow with that template | Title `QS Bot Init` | Template created, link shown |
| 2 | Open `Chat Templates → Edit → Template` for `QS Bot Init` | — | `Dialog initiator` = `Bot`; `Opening message` and `Completion message` are **empty** (null), not auto-filled |

Expected result: Quick Setup does not persist generated opening/completion text for Bot-initiated templates.

---

### TC-03-FB-071-04 — Custom description generates a simple-prompt template with Dialog instructions and Extraction rules

Priority: High
Estimate: L (20 min)
Preconditions: Quick Setup open; LiteLLM reachable; `QuickSetupAgent__Model=gpt-oss:120b-cloud` set.

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | Type and send | `I want a chat that collects name, email and the size of the apartment a tenant is looking for. Friendly tone. Bot speaks first.` | Agent either asks 1–3 concise follow-up questions (goal, respondent, data, tone, completion) or presents a generated summary; no internal prompt-engineering text is exposed |
| 2 | Answer any follow-ups | e.g. `Finish when all three are collected and thank them.` | Agent presents a concise generated summary and asks for confirmation |
| 3 | Confirm | `yes` | Clickable public link shown once |
| 4 | Open the created template in `Chat Templates → Edit` | — | `Title` is non-empty; `Dialog initiator` = `Bot`; `System Prompt` contains sections `### Dialog instructions ###` and `### Extraction rules ###`; no required-field builder, strict state or branch rules anywhere |
| 5 | Edit `Title`, click `Save` | `QS Custom Edited` | Saves through the normal editor |

Expected result: A free description becomes a standard, fully editable Chat Template using the MVP simple prompt flow.

---

### TC-03-FB-071-05 — Calendar intent asks only for calendar name and creates an assigned calendar

Priority: High
Estimate: L (20 min)
Preconditions: Note the current count in `Calendars`.

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | Type and send | `Book a 30-minute apartment viewing appointment with prospective tenants.` | Agent states (in English) that a calendar will be created and asks **only** for `Calendar name` |
| 2 | Send | `Viewings North` | Agent shows setup summary including calendar `Viewings North`; asks for confirmation |
| 3 | Check `Calendars` in another tab | — | No new calendar yet |
| 4 | Confirm | `yes` | Final link shown; agent mentions the calendar parameters can be changed in `Calendars` |
| 5 | Open `Calendars` | — | New active calendar `Viewings North` owned by current user; editable via existing UI |
| 6 | Open created template → calendar settings/assignment | — | Calendar `Viewings North` is assigned to the template |

Expected result: Calendar is created with default parameters and linked to the template, only after confirmation, with a single extra question.

---

### TC-03-FB-071-06 — Empty or invalid calendar name is re-asked; nothing is created

Priority: Medium
Estimate: M (10 min)
Preconditions: Calendar step reached (TC-03-FB-071-05 steps 1).

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | Send | `   ` (spaces only) | Composer validation blocks the send or the agent asks for a valid name; no inference of an empty value |
| 2 | Send | 300-character string | Agent asks for a valid (shorter) name |
| 3 | Check `Calendars` and `Chat Templates` | — | No new rows |
| 4 | Send | `Viewings South` | Flow continues to the summary |

Expected result: No template, calendar or link is finalized until a valid calendar name is given.

---

### TC-03-FB-071-07 — Empty message is not sent to the agent

Priority: Medium
Estimate: S (5 min)
Preconditions: Quick Setup open.

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | Click send with empty composer | — | Validation hint; no assistant turn appears |
| 2 | Type whitespace and send | `     ` | Same as step 1 |
| 3 | Open browser Network tab and repeat step 1 | — | No request to the Quick Setup message endpoint |

Expected result: Empty/whitespace input never calls inference.

---

### TC-03-FB-071-08 — Leaving the page resets the wizard UI (no transcript restore)

Priority: High
Estimate: M (10 min)
Preconditions: Quick Setup open.

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | Send a message | `I need a survey chat` | Agent replies |
| 2 | Click `Dashboard` in the sidebar | — | Dashboard opens |
| 3 | Click `Quick Setup` | — | Fresh dialog: only the initial assistant message and template buttons; step 1 text is **not** shown |
| 4 | Repeat step 1, then reload the page (F5) | — | Fresh dialog again |

Expected result: The UI state is cleared whenever the user leaves; the previous transcript is never restored to the UI.

---

### TC-03-FB-071-09 — Full conversation persisted in DB without redaction (DB verification)

Priority: High
Estimate: L (20 min)
Preconditions: DB read access to the Quick Setup conversation tables.

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | In Quick Setup, send a message that contains PII-like text | `My phone is 512-555-0101 and email jane.doe@example.test` | Agent replies |
| 2 | Leave the page without completing | — | — |
| 3 | Query the Quick Setup conversation/message tables for the current owner's latest conversation | SQL | Both the user message with the exact string `512-555-0101` and `jane.doe@example.test` and the assistant message are stored in full; status `abandoned` (or equivalent non-completed) |
| 4 | Complete a flow (TC-03-FB-071-02) and query again | — | Conversation marked `completed`; model name, turn timing, selected template reference and created template/link ids are stored |
| 5 | Browse all ordinary Portal lists (Sessions, Contacts, Chat Templates) | — | Quick Setup transcripts do **not** appear there |

Expected result: Transcripts are stored raw and complete for analysis and are not surfaced to ordinary users.

---

### TC-03-FB-071-10 — Quick Setup is owner-scoped and requires authentication

Priority: High
Estimate: M (10 min)
Preconditions: Two accounts.

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | Log out; open the Quick Setup URL directly | `/QuickSetup` (actual route) | Redirect to login |
| 2 | Log in as `qa.other@example.test`; open `Chat Templates` and `Calendars` | — | Templates/calendars created by `qa.pro` in earlier cases are **not** listed |
| 3 | As `qa.other`, call the Quick Setup message endpoint with the conversation id of `qa.pro` (via dev tools replay) | conversation id of another user | Request rejected (403/404); no data returned |

Expected result: All Quick Setup endpoints and artifacts are limited to the authenticated owner.

---

### TC-03-FB-071-11 — Active chats quota blocks Quick Setup creation with user-facing reason

Priority: Medium
Estimate: L (20 min)
Preconditions: `qa.free@example.test` (Free: 3 active chats) already has 3 active (non-archived) chat templates.

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | Log in as `qa.free`, open `Quick Setup`, select a template, give title, confirm | `QS Quota` | Agent reports the creation was blocked with a clear quota reason (same rule as the main editor) |
| 2 | Open `Chat Templates` | — | Still 3 templates; no partial template or orphan link |
| 3 | Archive one template, repeat step 1 | — | Template created |

Expected result: Quick Setup applies the same `ActiveChats` quota and persistence rules as the main Chat Templates UI.

**FA-03 raw total: 150 min → 180 min → 3.0 h with overhead.**

---

## FA-04 Chat-template management (FB-005, FB-024, FB-028, FIX-086)

### TC-04-FB-005-01 — Create a Client-initiated template with minimum fields (Smoke)

Priority: High
Estimate: M (10 min)
Preconditions: `qa.pro@example.test` logged in; under the active-chats limit.

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | Open url | `http://localhost:64921/Chats` | Chat Templates list |
| 2 | Click `Create` | — | `/Chats/Create` opens; `System Prompt` editor is **empty** (FIX-086) |
| 3 | Type into `Title` | `Tenant Intake` | Accepted |
| 4 | Select `Dialog initiator` | `Client` | Accepted |
| 5 | Switch `System Prompt` editor to Edit and type | `### Dialog instructions ###\nAsk for name and email.\n### Extraction rules ###\nReturn name and email.` | Accepted |
| 6 | Leave `Opening message` empty; click `Save` | — | Success; redirected to list or edit page |
| 7 | Open `/Chats` | — | `Tenant Intake` is listed for this owner |

Expected result: A template with title, prompt and Client initiator saves without an opening message.

---

### TC-04-FB-005-02 — Bot initiator requires an opening message

Priority: High
Estimate: S (5 min)
Preconditions: `/Chats/Create` open.

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | Type into `Title` | `Bot First` | Accepted |
| 2 | Select `Dialog initiator` | `Bot` | Accepted |
| 3 | Enter `System Prompt` | `### Dialog instructions ###\nGreet.\n### Extraction rules ###\nNone.` | Accepted |
| 4 | Leave `Opening message` empty; click `Save` | — | Inline error on `Opening message`; template not saved; entered values retained |
| 5 | Type into `Opening message` | `Hi! I can help you book a viewing.` | Accepted |
| 6 | Click `Save` | — | Success |

Expected result: Opening message is mandatory only when the Bot starts the dialog.

---

### TC-04-FB-005-03 — Title and System Prompt are required

Priority: High
Estimate: S (5 min)
Preconditions: `/Chats/Create` open.

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | Leave `Title` empty, enter a valid prompt, click `Save` | — | Inline error on `Title`; not saved |
| 2 | Enter `Title` `No Prompt`, leave `System Prompt` empty, click `Save` | — | Inline error on `System Prompt` (required, FIX-086 FR-002); not saved |
| 3 | Enter `System Prompt` as whitespace only, click `Save` | `   ` | Inline error; not saved |

Expected result: Required-field validation blocks save without losing input.

---

### TC-04-FB-005-04 — Edit an existing template and verify changes (Smoke)

Priority: High
Estimate: M (10 min)
Preconditions: `Tenant Intake` exists.

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | From `/Chats`, click `Edit` on `Tenant Intake` | — | `/Chats/Edit/{id}` opens with saved values |
| 2 | Change `Title` | `Tenant Intake v2` | Accepted |
| 3 | Change `Dialog initiator` to `Bot`, type `Opening message` | `Welcome!` | Accepted |
| 4 | Type into `Completion message` | `Thanks, {{client_name}}. We will contact you on {{date}}.` | Accepted |
| 5 | Click `Save` | — | Success notification |
| 6 | Reload the edit page | — | All four changes persisted; completion text stored exactly as entered including `{{client_name}}` and `{{date}}` |

Expected result: Edits are saved and shown after reload; template variables are stored as literal template text.

---

### TC-04-FB-005-05 — Delete a template with confirmation dialog

Priority: High
Estimate: S (5 min)
Preconditions: Template `To Delete` exists.

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | Open `/Chats/Edit/{id}` of `To Delete`; click `Delete` | — | Standard Portal confirmation dialog appears (not a native browser `confirm`) |
| 2 | Click `Cancel` | — | Dialog closes; template still exists |
| 3 | Click `Delete` again, then confirm | — | Redirect to `/Chats`; `To Delete` is not listed |
| 4 | Open the old edit URL directly | `/Chats/Edit/{id}` | 404 or safe not-found page |

Expected result: Deletion is a confirmed POST action and removes the template from the list.

---

### TC-04-FB-005-06 — Owner scoping: another user's template is not accessible

Priority: High
Estimate: M (10 min)
Preconditions: `qa.pro` owns `Tenant Intake v2` with id `{id}`; `qa.other` logged in.

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | Open `/Chats` | — | `Tenant Intake v2` not listed |
| 2 | Open url | `/Chats/Edit/{id}` | 404 / not found; no title or prompt disclosed; same response as a non-existent id |
| 3 | Submit a POST to the edit route for `{id}` via dev tools with a new title | `Owned By Other` | Rejected (403/404) |
| 4 | Log in as `qa.pro`, open the template | — | Title unchanged |

Expected result: Direct URLs neither reveal nor modify another owner's template.

---

### TC-04-FB-028-01 — Advanced tab, required fields and branch rules are absent

Priority: High
Estimate: S (5 min)
Preconditions: Any template edit page open.

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | Review all tabs on `/Chats/Create` and `/Chats/Edit/{id}` | — | No `Advanced` or `Branches` tab; no `Enable advanced features` switch; no required-field builder |
| 2 | Open url with legacy hash | `/Chats/Edit/{id}#advanced` | Page lands on the remaining editor surface; no blank or broken area |
| 3 | Inspect page source for hidden inputs | `AdvancedFeaturesEnabled`, `RequiredFields` | Not present |

Expected result: Legacy advanced configuration is fully removed from the UI and deep links degrade safely.

---

### TC-04-FB-028-02 — Legacy advanced fields cannot be enabled by crafted POST

Priority: Medium
Estimate: M (10 min)
Preconditions: Dev tools; template edit page.

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | Submit the edit form with an added field | `AdvancedFeaturesEnabled=true` | Save succeeds ignoring the field or is rejected; reload shows no advanced behavior |
| 2 | Submit with added fields | `RequiredFields[0].Key=email` | Same as step 1; no required fields stored |

Expected result: Server ignores or rejects legacy advanced inputs.

---

### TC-04-FB-024-01 — Prompt sections guide the AI (simple prompt flow)

Priority: Medium
Estimate: L (20 min)
Preconditions: Template with prompt containing `### Dialog instructions ###` (ask only for favourite color) and `### Extraction rules ###` (return `{"color": ...}`); active reusable link exists.

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | Open the public link in ChatWebApp | — | Chat starts per initiator rule |
| 2 | Answer | `Blue` | Bot follows Dialog instructions (asks about color only), completes |
| 3 | Open the session in Portal `Sessions` | — | Collected data shows color `Blue`; no internal metadata exposed |
| 4 | Create a template with a prompt that has **no** section headers, run a session | plain text prompt | Session works; whole prompt is used as dialog instructions (no error) |

Expected result: Simple prompt flow is the only dialog mode and tolerates missing section headers.

---

### TC-04-FB-005-07 — Template list shows only own templates with title and state

Priority: Medium
Estimate: S (5 min)
Preconditions: `qa.pro` has 2 active templates and 1 archived.

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | Open `/Chats` | — | Two active templates visible with titles; archived template shown as archived or hidden per list filter |
| 2 | Compare with `Subscription` usage | — | Active chats usage `2 of <limit>` counts only non-archived templates |

Expected result: List and quota agree on what is an active template.

---

### TC-04-FB-022-01 — Creating beyond active-chats limit is blocked

Priority: Medium
Estimate: M (10 min)
Preconditions: `qa.free` has 3 active templates (Free limit 3).

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | Open `/Chats/Create`, fill valid data, click `Save` | `Fourth` | Save blocked; user-facing quota message; no template created |
| 2 | Archive one template; repeat | — | `Fourth` is created |

Expected result: Active-chats quota is enforced before insert with a clear reason.

**FA-04 raw total: 95 min → 114 min → 2.0 h with overhead.**

---

## FA-05 Prompt editor and reusable templates (FB-059, FB-060)

### TC-05-FB-059-01 — Template settings layout and Markdown editor defaults (Smoke)

Priority: High
Estimate: S (5 min)
Preconditions: Desktop viewport ≥ 1200 px; `/Chats/Edit/{id}` open.

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | Inspect first row of `Template settings` | — | `Title` (col-8) and `Dialog initiator` (col-4) on one line |
| 2 | Inspect next row | — | `Opening message` and `Completion message` side by side (col-6 / col-6), **above** the templates/System Prompt block (FB-060 FR-021) |
| 3 | Inspect `System Prompt` editor | — | Markdown editor opens in `View` mode; toggle button labelled `View/Edit`; working height ≈ 400 px (FB-060 FR-022) |
| 4 | Inspect toolbar | — | No link, image, code or quote insert buttons |
| 5 | Inspect left column | — | `System Templates` selector (placeholder like `Select system template`), `User Templates` list below it, `Save` and `Load` arrow actions between User Templates and the editor, `Delete User Template` under the list aligned left |

Expected result: Layout, editor mode, height and toolbar match FB-059/FB-060.

---

### TC-05-FB-059-02 — Edit prompt in Markdown and preview renders sanitized

Priority: High
Estimate: M (10 min)
Preconditions: Edit page open.

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | Click `View/Edit` | — | Editor switches to editable text mode |
| 2 | Type | `## Dialog instructions\n- Ask **name**\n<script>alert(1)</script><img src=x onerror=alert(2)>` | Text accepted |
| 3 | Click `View/Edit` | — | View mode shows heading, bullet and bold; **no** alert fires; script/img are stripped or shown as text |
| 4 | Click `Save`, reload | — | Raw text (including the literal `<script>` string) is saved and shown in the editor; view still sanitized |

Expected result: Markdown renders in View mode and unsafe HTML never executes inside the Portal.

---

### TC-05-FB-059-03 — Selecting a System Template requires confirmation and fully replaces the prompt

Priority: High
Estimate: M (10 min)
Preconditions: Editor contains `ORIGINAL PROMPT`; active System Template `Leasing — Schedule viewing` exists.

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | Open `System Templates` dropdown | — | Each option shows domain/area and description (e.g. `Leasing — Schedule viewing`) |
| 2 | Select | `Leasing — Schedule viewing` | Shared confirmation dialog warns the current `System Prompt` will be completely replaced; editor text still `ORIGINAL PROMPT` |
| 3 | Click `Cancel` | — | Editor unchanged (`ORIGINAL PROMPT`) |
| 4 | Select again and confirm | — | Editor text is exactly the template body; `ORIGINAL PROMPT` is gone |
| 5 | Switch to Edit, append a line | `Custom line` | Editable |
| 6 | Click `Save`, reload | — | Saved prompt = template body + `Custom line` (final text stored, not a reference) |

Expected result: Preset is applied only after confirmation, replaces everything, and stays freely editable.

---

### TC-05-FB-060-01 — Save current System Prompt as a User Template

Priority: High
Estimate: M (10 min)
Preconditions: Editor has unsaved text `MY PROMPT v1` (chat template not yet saved).

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | Click the `Save` arrow action (right-to-left) | — | Modal opens with required field `Template name` |
| 2 | Click confirm with empty name | — | Validation error; modal stays |
| 3 | Type | `  My Leasing Prompt  ` | Accepted |
| 4 | Confirm | — | Modal closes; `My Leasing Prompt` (trimmed) appears in `User Templates` without leaving the page |
| 5 | Open `/Chats/Create` in a new tab | — | `My Leasing Prompt` is listed in `User Templates` there too |
| 6 | Check `Chat Templates` list | — | No chat template was created by saving a user template |

Expected result: The current editor text (even unsaved) is stored as a personal template with a trimmed, required name.

---

### TC-05-FB-060-02 — User template name must be unique per owner; whitespace body rejected

Priority: Medium
Estimate: M (10 min)
Preconditions: `My Leasing Prompt` exists for `qa.pro`.

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | Click `Save`, name | `My Leasing Prompt` | Validation error: name already exists; not saved |
| 2 | Click `Save`, name | `my leasing prompt` | Error if uniqueness is case-insensitive, otherwise saved — record actual behavior (spec says unique among owner's active templates) |
| 3 | Clear editor to whitespace, click `Save`, name | `Blank` | Error: body must be non-empty; not saved |
| 4 | Log in as `qa.other`, save a user template named | `My Leasing Prompt` | Saved (uniqueness is per owner) |

Expected result: Uniqueness is scoped to the owner's active templates; empty bodies are rejected.

---

### TC-05-FB-060-03 — Load a User Template into System Prompt with confirmation

Priority: High
Estimate: M (10 min)
Preconditions: `My Leasing Prompt` exists; editor contains `CURRENT`.

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | With no user template selected, click `Load` arrow | — | Button disabled or validation message; editor unchanged |
| 2 | Select `My Leasing Prompt`, click `Load` | — | Shared confirmation dialog about complete replacement |
| 3 | Cancel | — | Editor still `CURRENT` |
| 4 | Load again and confirm | — | Editor text = `MY PROMPT v1` exactly |
| 5 | Edit, then `Save` chat template, reload | append ` edited` | Saved prompt is the edited final text |

Expected result: Load replaces the editor only after confirmation and remains editable.

---

### TC-05-FB-060-04 — Delete a User Template with confirmation; chat templates unaffected

Priority: Medium
Estimate: M (10 min)
Preconditions: Chat template `Tenant Intake v2` was saved with prompt loaded from `My Leasing Prompt`.

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | With no selection, click `Delete User Template` | — | Disabled or validation message |
| 2 | Select `My Leasing Prompt`, click `Delete User Template` | — | Shared confirmation dialog |
| 3 | Cancel | — | Template remains |
| 4 | Delete and confirm | — | `My Leasing Prompt` disappears from the list; editor text unchanged |
| 5 | Open `Tenant Intake v2` | — | Its `System Prompt` is intact |
| 6 | DB check (optional) | `SELECT DeletedUtc …` | Row has `DeletedUtc` set (soft delete) |

Expected result: Deletion is soft, confirmed, and does not touch the current editor or saved chat templates.

---

### TC-05-FB-060-05 — User Templates are owner-scoped

Priority: High
Estimate: M (10 min)
Preconditions: `qa.pro` has user template `Pro Only`; `qa.other` logged in.

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | Open `/Chats/Create` as `qa.other` | — | `Pro Only` not in `User Templates` |
| 2 | Replay the load/delete request with the id of `Pro Only` (dev tools) | user template id | 403/404; nothing loaded or deleted |
| 3 | As `qa.pro`, check list | — | `Pro Only` still present |

Expected result: Personal templates are invisible and immutable to other owners.

---

### TC-05-FB-059-04 — Empty System Templates catalog does not block editing/saving

Priority: Medium
Estimate: M (10 min)
Preconditions: All System Templates deactivated in DB (test environment only) or catalog endpoint blocked.

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | Open `/Chats/Create` | — | Page loads; `System Templates` shows empty/unavailable state, no JS error |
| 2 | Enter title, initiator, prompt; click `Save` | `No Catalog` | Template saved |
| 3 | Restore the catalog | — | — |

Expected result: Catalog problems degrade gracefully.

---

### TC-05-FB-060-06 — System Templates visible to every authenticated user (global read-only)

Priority: Medium
Estimate: S (5 min)
Preconditions: Two accounts.

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | As `qa.pro`, list `System Templates` options | — | Note the list |
| 2 | As `qa.other`, list `System Templates` options | — | Same list |
| 3 | Look for any edit/delete control on a System Template | — | None exists |

Expected result: System catalog is shared and read-only.

---

### TC-05-FB-060-07 — Mobile layout: no overlap or horizontal overflow

Priority: Medium
Estimate: S (5 min)
Preconditions: Viewport 375×812 (device emulation).

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | Open `/Chats/Edit/{id}` | — | Fields stack vertically; selector, User Templates list, Save/Load/Delete buttons and editor are all visible |
| 2 | Scroll horizontally | — | No horizontal page scroll; no clipped labels |
| 3 | Toggle `View/Edit`, type | `test` | Works |

Expected result: Editor and template controls are usable on mobile.

---

### TC-05-FB-060-08 — Logs and notifications do not include full prompt bodies

Priority: Medium
Estimate: M (10 min)
Preconditions: Access to Portal Serilog output.

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | Save a user template with a unique marker in the body | `MARKER-7f3a` | Success notification text does **not** contain `MARKER-7f3a` |
| 2 | Search recent logs | `MARKER-7f3a` | No matches |

Expected result: Prompt content stays out of notifications and logs.

**FA-05 raw total: 105 min → 126 min → 2.5 h with overhead.**

---

## FA-06 Chat links and access controls (FB-006, FB-062, FIX-060/061/063/083/088; BRD §5.2.2)

### TC-06-FB-006-01 — Create a random reusable link (Smoke)

Priority: High
Estimate: M (10 min)
Preconditions: `qa.pro` owns template `Tenant Intake v2`; read allowed charset/length from DB settings beforehand.

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | Open `/Chats/Edit/{id}` → `Links` tab | — | Links table and create form shown |
| 2 | Check `Server` dropdown | — | Default option text `Default (<Server__ChatBaseUrl>)` (FIX-083); other active DB servers listed if any |
| 3 | Select identifier type | `Random` | Custom identifier field hidden/disabled |
| 4 | Usage mode | `Reusable` | — |
| 5 | Leave `Open limit` empty, `Password protected` off; click `Create` | — | New row: `PublicUrl` = `<base>/<id>`; identifier length and charset match DB settings; status `Active`; opens `0`; mode `Reusable`; no limit; password `No` |
| 6 | Click `Create` again | — | Second link with a **different** identifier (uniqueness) |
| 7 | Open `PublicUrl` of link 1 in ChatWebApp | — | Ready state |

Expected result: Random links are generated from DB-managed rules, are unique and resolve publicly.

---

### TC-06-FB-006-02 — Business user creates a custom link (Smoke)

Priority: High
Estimate: M (10 min)
Preconditions: `qa.business@example.test` owns a template.

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | Links tab → identifier type | `Custom` | Option enabled; custom identifier field appears |
| 2 | Type identifier | `mychat-viewings` | Accepted |
| 3 | Click `Create` | — | Row with `PublicUrl` `<base>/mychat-viewings`, `Active` |
| 4 | Open the URL in ChatWebApp | — | Ready state |

Expected result: Business plan can set a human-readable identifier.

---

### TC-06-FB-006-03 — Custom identifier uniqueness is case-insensitive; conflict keeps input

Priority: High
Estimate: M (10 min)
Preconditions: `mychat-viewings` exists on the default server (TC-06-FB-006-02).

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | Create custom link | `mychat-viewings` | Uniqueness error; form keeps the entered value; no row added |
| 2 | Create custom link | `MyChat-Viewings` | Uniqueness error (case-insensitive, FR-005) |
| 3 | Log in as another Business user, create | `mychat-viewings` | Uniqueness error (global per server base URL, not per owner) |

Expected result: Identifier conflicts are rejected regardless of case or owner.

---

### TC-06-FB-006-04 — Custom identifier validation (empty, spaces, invalid chars, length, reserved)

Priority: Medium
Estimate: M (10 min)
Preconditions: Business user; Links tab.

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | Create custom | `` (empty) | Error: required |
| 2 | Create custom | `my chat` | Error: invalid characters (space) |
| 3 | Create custom | `my/chat?x=1` | Error: invalid characters |
| 4 | Create custom | `ab` | Error: too short (per DB rule) |
| 5 | Create custom | 300-char string | Error: too long |
| 6 | Create custom | `api` (or a reserved route from DB list) | Error: reserved value |

Expected result: Each invalid identifier is rejected with an understandable message.

---

### TC-06-FB-006-05 — Custom link not available on Free and Pro (FIX-088)

Priority: High
Estimate: M (10 min)
Preconditions: `qa.free` and `qa.pro` each own a template.

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | As `qa.pro`, open Links tab | — | `Custom` identifier option is **disabled**; message explains plan limitation |
| 2 | Using dev tools, enable the option and POST a custom identifier | `pro-hack` | Server rejects; no link created |
| 3 | Repeat steps 1–2 as `qa.free` | `free-hack` | Same |

Expected result: Custom-link entitlement is enforced server-side for Business only.

---

### TC-06-FB-006-06 — Single-use link deactivates after first open

Priority: High
Estimate: M (10 min)
Preconditions: Template with no other links.

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | Create link | `Random`, usage `Single-use`, no password | Row `Active`, opens `0` |
| 2 | Open `PublicUrl` in ChatWebApp (private window) | — | Ready state; chat can be entered |
| 3 | Refresh Links tab | — | Opens `1`; link no longer available (inactive / exhausted) |
| 4 | Open `PublicUrl` again in a new private window | — | Safe public message: link unavailable; no template details |

Expected result: A single-use link is consumed by the first successful open.

---

### TC-06-FB-006-07 — Open limit deactivates link when reached; empty limit means unlimited

Priority: High
Estimate: L (20 min)
Preconditions: Template available.

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | Create link | `Reusable`, `Open limit` = `2` | Row shows limit `2`, opens `0` |
| 2 | Open `PublicUrl` in private window #1 | — | Ready |
| 3 | Open in private window #2 | — | Ready; Links tab shows opens `2` |
| 4 | Open in private window #3 | — | Public message: limit reached / unavailable |
| 5 | Create link | `Reusable`, `Open limit` empty | Row shows no limit |
| 6 | Open it 3 times | — | All ready; still `Active` |
| 7 | Create link | `Open limit` = `0` and then `-1` | Validation error: must be a positive number |

Expected result: Limit is enforced exactly, empty means no limit, non-positive values are rejected.

---

### TC-06-FB-006-08 — Password protection: switch control, password never shown, public resolver asks for password

Priority: High
Estimate: M (10 min)
Preconditions: Links tab.

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | Inspect `Password protected` control | — | Rendered as custom on/off switch (FIX-061), not a plain checkbox |
| 2 | Switch on, type password | `Secret123!` | Password field accepted |
| 3 | Click `Create` | — | Row shows password protection `Yes`; the password value is **not** displayed anywhere in the row or edit modal |
| 4 | Open `PublicUrl` in ChatWebApp | — | Password-required state; chat does not start |
| 5 | Check Portal logs for `Secret123!` | — | Not found (only protection on/off is logged) |

Expected result: Password is stored securely, never echoed, and the public resolver reports password-required.

---

### TC-06-FB-006-09 — Edit link in modal: change mode, limit, password; disable password

Priority: High
Estimate: M (10 min)
Preconditions: Password-protected link from TC-06-FB-006-08.

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | Click `Edit Link` | — | Bootstrap modal `#edit-link-modal-{linkId}` opens (FIX-063); no inline expanded row |
| 2 | Change `DisplayName`, `OpenLimit` | `Autumn promo`, `10` | Accepted |
| 3 | Switch `Password protected` off; save | — | Row shows password `No`, limit `10`, name `Autumn promo` |
| 4 | Open `PublicUrl` | — | Ready state (no password gate) |
| 5 | Edit again: switch password on with new value, save | `NewPass456` | Row shows `Yes`; original/new password not displayed |

Expected result: Link settings are editable in a modal and take effect immediately.

---

### TC-06-FB-006-10 — Deactivate and reactivate a link; template and counters preserved

Priority: High
Estimate: M (10 min)
Preconditions: Active link with opens `2`.

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | Click `Deactivate` | — | Standard Portal confirmation dialog (not native `confirm`) |
| 2 | Confirm | — | Status `Inactive`; opens still `2`; template still exists |
| 3 | Open `PublicUrl` | — | Public message: link inactive; no private details |
| 4 | Click `Activate`, confirm | — | Status `Active`; public URL ready again |

Expected result: Deactivation stops new entries without deleting history or the template.

---

### TC-06-FB-006-11 — Delete a link with confirmation; other links unaffected

Priority: Medium
Estimate: S (5 min)
Preconditions: Template has links A and B.

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | Click `Delete` on link A | — | Confirmation dialog |
| 2 | Cancel | — | A remains |
| 3 | Delete A and confirm | — | A removed from table; B unchanged and still resolves; template remains |
| 4 | Open A's `PublicUrl` | — | Not found message |

Expected result: Deletion affects only the chosen link.

---

### TC-06-FB-006-12 — Links are owner-scoped

Priority: High
Estimate: M (10 min)
Preconditions: `qa.pro` has link id `{linkId}` on template `{id}`; `qa.other` logged in.

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | Open `/Chats/Edit/{id}` Links tab as `qa.other` | — | 404 / not found |
| 2 | POST `UpdateLink` / `Deactivate` for `{linkId}` via dev tools | — | 403/404; no change |
| 3 | As `qa.pro`, check link | — | Unchanged |

Expected result: Another owner cannot read or change links via direct URLs.

---

### TC-06-FB-006-13 — Public resolver discloses only safe status

Priority: Medium
Estimate: S (5 min)
Preconditions: Links in states: active, inactive, limit reached, password required, and a non-existent identifier.

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | Open each public URL and view page source / resolver JSON | 5 URLs | Only status (ready / not found / inactive / limit reached / password required); **no** owner id, template title, system prompt, password hash |
| 2 | Compare "not found" vs "inactive" responses | — | Both are safe messages; inactive does not reveal template content |

Expected result: Public resolution leaks nothing private.

---

### TC-06-FB-062-01 — QR code modal shows QR for the exact public URL; copy and download work (Smoke)

Priority: High
Estimate: M (10 min)
Preconditions: Active link with `PublicUrl` known; phone or QR reader available.

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | In `Actions` for the link, click `QR code` | — | Modal opens with QR preview, read-only link field equal to `PublicUrl`, `Copy link` and `Download PNG` buttons; **no** error text shown (FIX-060) |
| 2 | Scan the QR | — | Decoded value equals `PublicUrl` exactly |
| 3 | Click `Copy link` | — | Clipboard contains `PublicUrl` |
| 4 | Click `Download PNG` | — | PNG file downloads; scanning it gives `PublicUrl` |
| 5 | Close modal; refresh Links tab | — | Identifier, status, opens, limit, password unchanged; no new link; no send-history entry |

Expected result: QR encodes the same URL and is a read-only operation.

---

### TC-06-FB-062-02 — QR for password-protected link excludes the password

Priority: Medium
Estimate: S (5 min)
Preconditions: Password-protected active link.

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | Open `QR code` modal | — | Read-only field shows `PublicUrl` only |
| 2 | Scan QR | — | Decoded value = `PublicUrl`; no password in payload |
| 3 | Inspect modal labels and page source | — | No password value present |

Expected result: QR payload is the URL only.

---

### TC-06-FB-062-03 — QR action unavailable for inactive or exhausted links

Priority: Medium
Estimate: S (5 min)
Preconditions: One inactive link and one link with limit reached.

| # | Action | Data | Expected result |
|---|---|---|---|
| 1 | Inspect `Actions` for inactive link | — | `QR code` hidden or visibly disabled, consistent with the `Send` action |
| 2 | Inspect `Actions` for limit-reached link | — | Same |
| 3 | Reactivate the inactive link | — | `QR code` becomes available |

Expected result: QR availability follows link availability.

**FA-06 raw total: 150 min → 180 min → 3.0 h with overhead.**

---

## 4. Execution summary

| Area | Cases | Smoke | Raw min | Estimate |
|---|---:|---:|---:|---:|
| FA-02 User profile and account settings | 10 | 2 | 70 | 1.5 h |
| FA-03 Quick Setup | 11 | 2 | 150 | 3.0 h |
| FA-04 Chat-template management | 11 | 2 | 95 | 2.0 h |
| FA-05 Prompt editor and reusable templates | 12 | 1 | 105 | 2.5 h |
| FA-06 Chat links and access controls | 16 | 3 | 150 | 3.0 h |
| **Total** | **60** | **10** | **570** | **12.0 h (≈ 1.5 tester-days)** |

Assumptions behind the estimates: test accounts and plans are pre-seeded; the compose stack is already running; LiteLLM is reachable for FA-03 (AI latency is the main variance; add 1 h if the model is slow or rate-limited); DB read access is available for the three DB-verification steps (otherwise skip those steps and note them as not verified).

## 5. Traceability to requirement gaps

| Gap | Impact on test cases |
|---|---|
| Completion message variable substitution undefined | TC-04-FB-005-04 checks storage only |
| Custom link plan gate (BRD Business vs spec Gold vs FIX-088 Pro) | TC-06-FB-006-02/05 assume Business only |
| Identifier case-sensitivity wording conflict in FB-006 | TC-06-FB-006-03 follows FR-005 (case-insensitive) |
| Field length limits for address/business name not in spec | TC-02-FB-035-05/06 use over-limit probes; exact limit to be confirmed from schema |
| Random identifier charset/length in DB | TC-06-FB-006-01 requires reading settings first |
