# Session 2 — Test Coverage and Test Cases

**Product**: ChatBy.Link (MVP)  
**Sources**: BRD v1.2, Feature Backlog (FB-005, FB-006, FB-024, FB-028, FB-035, FB-039, FB-059, FB-060, FB-062, FB-071)  
**Due**: November 21, 2026  
**Scope**: FA-02 … FA-06

---

## 1. Coverage summary and execution estimates (by app area)

| App area | Features | Test cases | Est. execution | Focus |
|---|---|---|---|---|
| FA-02 User profile and account settings | FB-035, FB-039 | TC-01 … TC-04 | **35 min** | Profile fields, mailing/billing, owner access, nav identity |
| FA-03 Quick Setup | FB-071 | TC-05 … TC-08 | **55 min** | Template/goal setup, calendar, test link, transcript, UI reset |
| FA-04 Chat-template management | FB-005, FB-024, FB-028 | TC-09 … TC-13 | **50 min** | Create/edit template, prompt sections, initiator, active state |
| FA-05 Prompt editor and reusable templates | FB-059, FB-060 | TC-14 … TC-18 | **45 min** | Markdown editor, system/user templates, replace/delete |
| FA-06 Chat links and access controls | FB-006, FB-062; BRD §5.2.2 | TC-19 … TC-25 | **70 min** | Random/custom links, limits, password, QR, activate/deactivate |
| **Total** | | **25 cases** | **~255 min (~4.25 h)** | |

Estimates assume a prepared test account, known plan (Free/Pro/Business as needed), and a stable Portal + ChatWebApp environment.

---

## 2. Test cases

### FA-02 — User profile and account settings (FB-035, FB-039)

---

#### TC-01-FB-035 — Save personal and business profile details

**Priority:** High  
**App area:** FA-02  
**Execution estimate:** 10 min  

| Action | Data | Expected result |
|---|---|---|
| Sign in to Portal | Valid owner credentials | Dashboard loads |
| Open User Settings → Profile | — | Profile form is shown |
| Type First Name | "Alex" | Field accepts value |
| Type Last Name | "QA" | Field accepts value |
| Type Business Name | "Portnov Rentals" | Field accepts value |
| Type mailing address (street, city, state, ZIP) | "100 Test St", "San Jose", "CA", "95112" | Fields accept values |
| Save profile | — | Success confirmation; values persist after refresh |
| Re-open Profile | — | Saved personal/business and mailing details are displayed |

**Expected result:** Profile personal/business details and mailing address are stored and shown only for this account.

---

#### TC-02-FB-035 — Billing address “same as mailing” toggle

**Priority:** High  
**App area:** FA-02  
**Execution estimate:** 8 min  

| Action | Data | Expected result |
|---|---|---|
| Open Profile with mailing address already set | Mailing from TC-01 | Form loads |
| Enable “Billing address same as mailing” | Checked | Billing fields copy mailing values (or become read-only mirrors) |
| Save | — | Billing matches mailing |
| Disable the toggle | Unchecked | Billing fields become editable independently |
| Change billing street | "200 Billing Ave" | Value differs from mailing |
| Save and refresh | — | Mailing unchanged; billing shows "200 Billing Ave" |

**Expected result:** Toggle correctly syncs or unlinks billing from mailing without corrupting either address.

---

#### TC-03-FB-035 — Profile data is owner-only

**Priority:** High  
**App area:** FA-02  
**Execution estimate:** 10 min  

| Action | Data | Expected result |
|---|---|---|
| As Owner A, note profile URL / user id if exposed | Owner A profile | URL or identifier recorded |
| Sign out; sign in as Owner B | Separate account | Owner B session active |
| Attempt to open Owner A profile (direct URL or API if available) | Owner A resource id | Access denied / not found; Owner A data not shown |
| Open own Profile as Owner B | — | Only Owner B data is shown |

**Expected result:** Another account cannot view or edit the first account’s profile.

---

#### TC-04-FB-039 — Current user email shown in navigation

**Priority:** Medium  
**App area:** FA-02  
**Execution estimate:** 7 min  

| Action | Data | Expected result |
|---|---|---|
| Sign in | Email `user.a@example.com` | Authenticated session |
| Inspect shared nav header / sidebar | — | Current user’s email is visible (not a “Username” placeholder) |
| Open profile dropdown | — | Profile / Subscription links and logout remain available |
| Sign out and sign in as another user | `user.b@example.com` | Nav shows `user.b@example.com` |

**Expected result:** Navigation always reflects the signed-in account’s email without breaking existing nav actions.

---

### FA-03 — Quick Setup (FB-071)

---

#### TC-05-FB-071 — Quick Setup from existing template

**Priority:** High  
**App area:** FA-03  
**Execution estimate:** 12 min  

| Action | Data | Expected result |
|---|---|---|
| Sign in; open Quick Setup from left menu (after Dashboard) | — | Quick Setup chat wizard opens (no attachments) |
| Select an existing chat template | Known template name | Agent acknowledges selection |
| Complete clarification / confirmation steps as prompted | Confirm create | Agent confirms creation |
| Skip optional calendar when asked | Decline calendar | No calendar created |
| View generated test link | — | Default chat link is shown for testing |
| Open the link in a new tab | Generated URL | ChatWebApp opens for that template |

**Expected result:** Template-based Quick Setup creates a usable chat template and test link.

---

#### TC-06-FB-071 — Goal-based Quick Setup with optional calendar

**Priority:** High  
**App area:** FA-03  
**Execution estimate:** 15 min  

| Action | Data | Expected result |
|---|---|---|
| Open Quick Setup | — | Wizard starts |
| Describe conversation goal (no pre-selected template) | "Screen rental applicants for income and move-in date" | Agent asks clarifying questions as needed |
| Confirm creation | Confirm | New Chat Template is created via the same mechanism as Chat Templates UI |
| Accept optional calendar; provide name | Calendar name "Showings Q1" | Calendar is created and associated as designed |
| Receive generated test link | — | Link is displayed |
| Open Chat Templates list | — | New template appears |

**Expected result:** Goal-based flow creates template, optional named calendar, and a testable link.

---

#### TC-07-FB-071 — Quick Setup transcript is persisted

**Priority:** Medium  
**App area:** FA-03  
**Execution estimate:** 12 min  

| Action | Data | Expected result |
|---|---|---|
| Complete a Quick Setup conversation (short path) | Unique phrase e.g. "SESSION2-TRANSCRIPT-MARKER" | Wizard finishes with link |
| Leave Quick Setup | Navigate away | UI wizard state clears (fresh start on return) |
| Verify backend/admin or agreed storage check for conversation | Search for marker / session id | Full Quick Setup conversation is stored in MS SQL for analysis |

**Expected result:** Conversation transcript persists in the database even after the UI is reset.

---

#### TC-08-FB-071 — UI state reset when leaving Quick Setup

**Priority:** Medium  
**App area:** FA-03  
**Execution estimate:** 16 min  

| Action | Data | Expected result |
|---|---|---|
| Start Quick Setup; send 2–3 messages without finishing | Partial goal text | Messages visible in wizard |
| Navigate to Dashboard (leave page) | — | Leave Quick Setup |
| Return to Quick Setup | — | Wizard UI is empty / reset; prior unfinished UI thread is not shown |
| Confirm stored transcript of prior attempt still exists (if query available) | — | Persistence unchanged; only UI cleared |

**Expected result:** Leaving the page clears wizard UI state; stored conversation data is not wiped by the reset.

---

### FA-04 — Chat-template management (FB-005, FB-024, FB-028)

---

#### TC-09-FB-005 — Create chat template with core fields

**Priority:** High  
**App area:** FA-04  
**Execution estimate:** 12 min  

| Action | Data | Expected result |
|---|---|---|
| Open Chat Templates → Create | — | Create form opens |
| Type Title | "Tenant Screen MVP" | Accepted |
| Set Dialog initiator | Bot | Opening message field required/enabled |
| Type Opening message | "Hi! I’ll ask a few questions about your rental." | Accepted |
| Type Completion message | "Thanks {{client_name}}, you’re all set." | Accepted |
| Enter System Prompt with Dialog instructions and Extraction rules | Instructions: ask income, employment, move-in; Extraction: JSON fields income, employer, move_in_date | Accepted |
| Save | — | Template created and listed on dashboard |

**Expected result:** New template saves with title, initiator, opening/completion messages, and prompt configuration.

---

#### TC-10-FB-005 — Edit template and toggle active state

**Priority:** High  
**App area:** FA-04  
**Execution estimate:** 10 min  

| Action | Data | Expected result |
|---|---|---|
| Open existing template for edit | Template from TC-09 | Edit form loads with saved values |
| Change Title | "Tenant Screen MVP v2" | Field updates |
| Change Completion message | "Thank you. We will contact you soon." | Field updates |
| Set Active / Deactivate (as UI provides) | Inactive | Template marked inactive |
| Save; reopen | — | Title and completion message persist; inactive state retained |
| Reactivate | Active | Template available for linking/use again |

**Expected result:** Edits and active/inactive state persist correctly.

---

#### TC-11-FB-005 — Bot initiator requires opening message

**Priority:** High  
**App area:** FA-04  
**Execution estimate:** 8 min  

| Action | Data | Expected result |
|---|---|---|
| Create or edit template | — | Form open |
| Set Dialog initiator | Bot | Opening message control enabled |
| Clear Opening message; save | Empty opening message | Validation error; save blocked |
| Set Dialog initiator | Client | Opening message not required (or optional) |
| Save with Client initiator and empty opening message | Valid other fields | Save succeeds |

**Expected result:** Bot initiator cannot be saved without an opening message; Client initiator allows start without bot opening text.

---

#### TC-12-FB-024 — Simple prompt flow is the configuration method

**Priority:** High  
**App area:** FA-04  
**Execution estimate:** 10 min  

| Action | Data | Expected result |
|---|---|---|
| Open Template settings / System Prompt | Existing template | Markdown/prompt editor shown |
| Configure Dialog instructions | Free-text conversation guidance | Editable |
| Configure Extraction rules | Describe business JSON to collect | Editable |
| Save and start a test session | Test link | AI follows instructions and builds business JSON per extraction rules |
| Inspect Portal session result | Completed or in-progress session | Clean business JSON (no service fields like missingFields exposed as user data) |

**Expected result:** Chat behavior is driven only by Dialog instructions + Extraction rules.

---

#### TC-13-FB-028 — Advanced scenario controls are not present

**Priority:** High  
**App area:** FA-04  
**Execution estimate:** 10 min  

| Action | Data | Expected result |
|---|---|---|
| Open Create/Edit Chat Template UI | — | Template settings visible |
| Search UI for required-field builder, criticality levels, retry_on_invalid, conditional branching / Advanced tab | — | Controls are absent |
| Confirm only simple prompt sections remain | Dialog instructions, Extraction rules | No advanced mode toggle |

**Expected result:** MVP UI does not expose advanced scenarios removed by FB-028.

---

### FA-05 — Prompt editor and reusable templates (FB-059, FB-060)

---

#### TC-14-FB-059 — Markdown editor layout and View/Edit

**Priority:** Medium  
**App area:** FA-05  
**Execution estimate:** 8 min  

| Action | Data | Expected result |
|---|---|---|
| Open Chat Templates → Edit → Template settings | — | Title and Dialog initiator on first row; Opening and Completion messages on next row |
| Inspect System Prompt editor | — | Markdown editor; default View mode; View/Edit control present |
| Switch to Edit; type Markdown | "# Screen\n- Ask income" | Content editable |
| Switch to View | — | Rendered Markdown preview |
| Confirm toolbar | — | Link/image/code/quote actions are not present (per FB-059) |

**Expected result:** Layout and Markdown View/Edit behavior match FB-059.

---

#### TC-15-FB-060 — Load System Template replaces prompt after confirmation

**Priority:** High  
**App area:** FA-05  
**Execution estimate:** 10 min  

| Action | Data | Expected result |
|---|---|---|
| Open template with existing System Prompt | Unique current prompt text | Prompt visible |
| Open System Templates list | Catalog entry | List shown left of / near editor |
| Select a System Template; confirm replacement | Confirm dialog Yes | Current System Prompt is completely replaced by selected template |
| Cancel path (repeat with Cancel) | Cancel | Prompt unchanged |
| Edit replaced prompt freely; save template | Minor edit | Chat template saves edited prompt |

**Expected result:** System template load requires confirmation and fully replaces the current prompt when confirmed.

---

#### TC-16-FB-060 — Save current prompt as User Template

**Priority:** High  
**App area:** FA-05  
**Execution estimate:** 8 min  

| Action | Data | Expected result |
|---|---|---|
| Set a distinctive System Prompt | "USER-TMPL-SESSION2" | In editor |
| Click Save current prompt | — | Modal asks for name |
| Enter name and save | "My Rental Screener" | Appears under User Templates (owner-scoped) |
| Sign in as another user; check User Templates | Other account | "My Rental Screener" is not listed |

**Expected result:** Personal template is saved and visible only to the owner.

---

#### TC-17-FB-060 — Load User Template with replacement confirmation

**Priority:** High  
**App area:** FA-05  
**Execution estimate:** 10 min  

| Action | Data | Expected result |
|---|---|---|
| Change System Prompt to different text | "TEMPORARY PROMPT" | Editor shows temporary text |
| Select User Template; choose Load to system prompt | "My Rental Screener" | Confirmation required |
| Confirm | Yes | System Prompt becomes the personal template content |
| Decline on a second attempt with changed text | Cancel | Prompt remains unchanged |

**Expected result:** Load replaces the full System Prompt only after explicit confirmation.

---

#### TC-18-FB-060 — Delete User Template after confirmation

**Priority:** Medium  
**App area:** FA-05  
**Execution estimate:** 9 min  

| Action | Data | Expected result |
|---|---|---|
| Select a User Template | "My Rental Screener" | Selected |
| Delete; cancel confirmation | Cancel | Template still listed |
| Delete; confirm | Confirm | Template removed from User Templates |
| Verify System Prompt of open chat is unchanged | — | Deleting a personal template does not wipe the chat’s current prompt |

**Expected result:** Delete requires confirmation; only the personal catalog entry is removed.

---

### FA-06 — Chat links and access controls (FB-006, FB-062; BRD §5.2.2)

---

#### TC-19-FB-006 — Random link generation and uniqueness

**Priority:** High  
**App area:** FA-06  
**Execution estimate:** 10 min  

| Action | Data | Expected result |
|---|---|---|
| Open Chat Templates → Edit → Links | Active template | Links UI available |
| Create link with random identifier | Default / Generate | Random URL segment created using configured charset/length |
| Create a second random link on same or another template | Generate again | Second link differs; uniqueness check passes |
| Copy public URL and open | Random URL | ChatWebApp resolves the correct chat |

**Expected result:** Random links are unique and open the intended chat.

---

#### TC-20-FB-006 — Custom link uniqueness and plan gate

**Priority:** High  
**App area:** FA-06  
**Execution estimate:** 12 min  

| Action | Data | Expected result |
|---|---|---|
| On Business (highest) plan, create custom link | Identifier `session2-custom-qa` | Link saved as `…/session2-custom-qa` (or product URL pattern) |
| Attempt same custom identifier on another chat/account | `session2-custom-qa` | Uniqueness conflict error; not saved |
| On Free/Pro account, attempt custom link | Any custom string | Custom link unavailable / blocked by plan (Business-only per BRD §5.2.2) |

**Expected result:** Custom links are unique; only the highest plan may create them.

---

#### TC-21-FB-006 — Single-use link deactivates after first open

**Priority:** High  
**App area:** FA-06  
**Execution estimate:** 10 min  

| Action | Data | Expected result |
|---|---|---|
| Create single-use link | Single-use option | Link active |
| Open link once as client | Public URL | Chat opens |
| Open the same link again (new browser/private window) | Same URL | Access denied / link inactive; chat does not start |

**Expected result:** Single-use link deactivates after the first open.

---

#### TC-22-FB-006 — Reusable link and open-limit deactivation

**Priority:** High  
**App area:** FA-06  
**Execution estimate:** 12 min  

| Action | Data | Expected result |
|---|---|---|
| Create reusable link with no open limit | Reusable default | Remains active across multiple opens |
| Open link 3 times in separate sessions | Same URL | Each open succeeds while active |
| Create another link with open limit = 2 | Limit 2 | Link active |
| Open twice | Two opens | Both succeed |
| Open a third time | Third open | Link deactivated; access blocked |

**Expected result:** Reusable links stay active until disabled or open limit is reached.

---

#### TC-23-FB-006 — Password-protected link

**Priority:** High  
**App area:** FA-06  
**Execution estimate:** 10 min  

| Action | Data | Expected result |
|---|---|---|
| Create link with password | Password `QaLink!23` | Link saved with protection |
| Open public URL without password | — | Password gate shown; chat not accessible |
| Enter wrong password | `wrong` | Error; remain on gate |
| Enter correct password | `QaLink!23` | Chat becomes accessible |

**Expected result:** Client must enter the correct password before the chat.

---

#### TC-24-FB-006 — Manual activation and deactivation

**Priority:** Medium  
**App area:** FA-06  
**Execution estimate:** 8 min  

| Action | Data | Expected result |
|---|---|---|
| Create reusable active link | — | Opens successfully |
| Deactivate link from Links UI | Deactivate | Client open fails / inactive message |
| Reactivate link | Activate | Client open succeeds again |

**Expected result:** Owner can manually deactivate and reactivate links.

---

#### TC-25-FB-062 — QR code points to the same public URL

**Priority:** Medium  
**App area:** FA-06  
**Execution estimate:** 8 min  

| Action | Data | Expected result |
|---|---|---|
| Open Links; choose QR code action for a link | Existing public URL | QR code is generated/displayed |
| Decode or scan QR (phone or decoder) | — | Encoded URL equals the link’s public URL |
| Confirm open count / send history unchanged by generating QR | Before/after stats | Statistics and send history unchanged |

**Expected result:** QR encodes the same public URL without altering link stats or history.

---

## 3. Traceability matrix

| Test case | Feature | App area | Priority | Est. (min) |
|---|---|---|---|---|
| TC-01-FB-035 | FB-035 | FA-02 | High | 10 |
| TC-02-FB-035 | FB-035 | FA-02 | High | 8 |
| TC-03-FB-035 | FB-035 | FA-02 | High | 10 |
| TC-04-FB-039 | FB-039 | FA-02 | Medium | 7 |
| TC-05-FB-071 | FB-071 | FA-03 | High | 12 |
| TC-06-FB-071 | FB-071 | FA-03 | High | 15 |
| TC-07-FB-071 | FB-071 | FA-03 | Medium | 12 |
| TC-08-FB-071 | FB-071 | FA-03 | Medium | 16 |
| TC-09-FB-005 | FB-005 | FA-04 | High | 12 |
| TC-10-FB-005 | FB-005 | FA-04 | High | 10 |
| TC-11-FB-005 | FB-005 | FA-04 | High | 8 |
| TC-12-FB-024 | FB-024 | FA-04 | High | 10 |
| TC-13-FB-028 | FB-028 | FA-04 | High | 10 |
| TC-14-FB-059 | FB-059 | FA-05 | Medium | 8 |
| TC-15-FB-060 | FB-060 | FA-05 | High | 10 |
| TC-16-FB-060 | FB-060 | FA-05 | High | 8 |
| TC-17-FB-060 | FB-060 | FA-05 | High | 10 |
| TC-18-FB-060 | FB-060 | FA-05 | Medium | 9 |
| TC-19-FB-006 | FB-006 | FA-06 | High | 10 |
| TC-20-FB-006 | FB-006 | FA-06 | High | 12 |
| TC-21-FB-006 | FB-006 | FA-06 | High | 10 |
| TC-22-FB-006 | FB-006 | FA-06 | High | 12 |
| TC-23-FB-006 | FB-006 | FA-06 | High | 10 |
| TC-24-FB-006 | FB-006 | FA-06 | Medium | 8 |
| TC-25-FB-062 | FB-062 | FA-06 | Medium | 8 |
| **Total** | | | | **255** |

---

## 4. Notes for execution

1. **Plan gate for custom links:** BRD §5.2.2 = Business-only; if the environment labels the top plan differently, record the actual plan name in the defect/result.
2. **FB-028:** Do not treat required-field builders, criticality, or conditional branches as expected current behavior.
3. **Quick Setup transcript check (TC-07):** If no admin UI exists, mark as blocked pending DB/API access and still run the UI-reset case (TC-08).
4. **Variables in completion messages** (`{{client_name}}`, `{{date}}`): included in create data for realism; full variable substitution can be a follow-up case outside this session if not required.
