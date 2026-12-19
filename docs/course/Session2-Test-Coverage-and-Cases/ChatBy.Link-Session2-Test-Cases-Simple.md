# ChatBy.Link — Session 2: Test Coverage and Test Cases (simple version)

**What I tested**: 5 parts of the ChatBy.Link Portal
**Where I got the requirements**: BRD (section 5.2), Feature Backlog, feature specs FB-005, FB-006, FB-024, FB-028, FB-035, FB-039, FB-059, FB-060, FB-062, FB-071
**Test site**: `http://localhost:64921`
**Test users**: `qa.free@example.test` (Free plan), `qa.pro@example.test` (Pro plan), `qa.business@example.test` (Business plan), `qa.other@example.test` (a second user, to check that users cannot see each other's data)

---

## 1. How I estimated time

Each test case gets one of three sizes:

| Size | Time | When |
|---|---|---|
| Small | 5 min | A few clicks, one page |
| Medium | 10 min | Fill a form, save, check the result |
| Large | 15 min | Several pages, or waiting for the AI to answer |

For each area I add **20% extra** for setup and writing down bugs.

---

## 2. Coverage matrix

| Area | What it is about | Features | Test cases | Time (raw) | Time (with 20%) |
|---|---|---|---|---|---|
| FA-02 | User profile and account settings | FB-035, FB-039 | 6 | 45 min | **1 h** |
| FA-03 | Quick Setup | FB-071 | 6 | 70 min | **1.5 h** |
| FA-04 | Chat-template management | FB-005, FB-024, FB-028 | 6 | 45 min | **1 h** |
| FA-05 | Prompt editor and reusable templates | FB-059, FB-060 | 6 | 55 min | **1 h** |
| FA-06 | Chat links and access controls | FB-006, FB-062, BRD §5.2.2 | 10 | 95 min | **2 h** |
| | **Total** | | **34** | **310 min** | **6.5 h (about one working day)** |

---

## 3. Test cases

Format: **TC-<area>-<feature>-<number> — Name**, Priority, Time, then the steps.

---

## FA-02 — User profile and account settings

### TC-02-FB-035-01 — Open the Profile page
Priority: High
Time: 5 min

| Action | Data | Expected result |
|---|---|---|
| Open url | `http://localhost:64921/Chats` | Portal page opens with the left menu |
| Click your email at the top of the left menu | — | A menu with `Profile`, `Subscription`, `Logout` opens |
| Click `Profile` | — | Profile page opens with the `Contact Information` form |

Expected result: The Profile page opens and shows First Name, Last Name, Business Name, Mailing address, Billing address and a `Save` button.

---

### TC-02-FB-035-02 — Save contact information
Priority: High
Time: 10 min

| Action | Data | Expected result |
|---|---|---|
| Open the Profile page | — | Form is shown |
| Type into First Name | `Alex` | — |
| Type into Last Name | `Taylor` | — |
| Type into Business Name | `Taylor Leasing LLC` | — |
| Type into Mailing Street / City / State / ZIP / Country | `100 Main St` / `Austin` / `TX` / `78701` / `USA` | — |
| Click `Save` | — | Green "saved" message appears |
| Reload the page (F5) | — | All values are still there |

Expected result: The data is saved and shown again after reload.

---

### TC-02-FB-035-03 — "Billing address is the same as mailing address" checkbox
Priority: High
Time: 10 min

| Action | Data | Expected result |
|---|---|---|
| Open the Profile page | — | — |
| Tick `Billing address is the same as mailing address` | — | Billing address fields become grey (disabled) or hidden |
| Click `Save` | — | Saved message; no error about billing fields |
| Reload the page | — | Checkbox is still ticked |
| Untick the checkbox | — | Billing fields become editable |
| Type into Billing Street / City / State / ZIP / Country | `300 Pine Rd` / `Houston` / `TX` / `77002` / `USA` | — |
| Click `Save`, reload | — | Billing address is saved separately; mailing address is unchanged |

Expected result: With the checkbox ticked you do not have to type the billing address; with it unticked you can save a different one.

---

### TC-02-FB-035-04 — Too-long name is not saved
Priority: Medium
Time: 5 min

| Action | Data | Expected result |
|---|---|---|
| Open the Profile page | — | — |
| Type into First Name | 151 letters `AAAA…` | — |
| Click `Save` | — | Red error under First Name (max 150); nothing saved; other fields keep their values |

Expected result: The form shows an error and does not save.

---

### TC-02-FB-035-05 — Another user cannot see my profile
Priority: High
Time: 10 min

| Action | Data | Expected result |
|---|---|---|
| Log in as `qa.pro@example.test`, open Profile | — | First Name shows `Alex` |
| Log out | — | Login page |
| Log in as `qa.other@example.test`, open Profile | — | Form is empty or shows this user's own data, **not** `Alex` |
| Log out, then paste the Profile URL in the address bar | — | You are sent to the login page |

Expected result: Each user sees only their own profile; the page needs a login.

---

### TC-02-FB-039-01 — My email is shown in the left menu
Priority: High
Time: 5 min

| Action | Data | Expected result |
|---|---|---|
| Log in | `qa.pro@example.test` | Portal opens |
| Look at the top of the left menu | — | It shows `qa.pro@example.test`, not the word `Username` |
| Click `Chat Templates`, then `Calendars` | — | The email is still shown on every page |
| Click the email | — | Menu with `Profile`, `Subscription`, `Logout` still works |

Expected result: The logged-in user's email is shown everywhere instead of a placeholder.

**FA-02 total: 45 min → about 1 hour with extra time.**

---

## FA-03 — Quick Setup

### TC-03-FB-071-01 — Open Quick Setup
Priority: High
Time: 5 min

| Action | Data | Expected result |
|---|---|---|
| Log in and look at the left menu | — | `Quick Setup` is right after `Dashboard` |
| Click `Quick Setup` | — | A chat window opens with a text box at the bottom |
| Read the first message | — | It says: `In this wizard, you can quickly configure a Chat Template and explore what the system can do. Please describe the purpose of the chat, or choose one of the ready-made templates below.` |
| Look under the message | — | Buttons with ready-made templates are shown |
| Look for a paperclip / attach-file button | — | There is none |

Expected result: Quick Setup opens with the welcome message and template buttons, and has no file attachment.

---

### TC-03-FB-071-02 — Create a chat from a ready-made template
Priority: High
Time: 15 min

| Action | Data | Expected result |
|---|---|---|
| Open `Quick Setup` | — | Welcome message |
| Click one template button | `Customer Feedback Survey` | The agent asks for a chat name; it does **not** ask questions about the template content |
| Type and send | `QS Feedback Nov` | The agent shows a short summary and asks you to confirm |
| Type and send | `yes` | The agent shows a link you can click |
| Click `Chat Templates` in the left menu | — | `QS Feedback Nov` is in the list |
| Open it → `Links` tab | — | One active link exists |
| Click the link from the agent | — | The chat opens in a new tab |

Expected result: One new template and one link are created only after you say "yes".

---

### TC-03-FB-071-03 — Create a chat by describing it in your own words
Priority: High
Time: 15 min

| Action | Data | Expected result |
|---|---|---|
| Open `Quick Setup` | — | — |
| Type and send | `I want a chat that collects a tenant's name, email and the apartment size they want. Friendly tone.` | The agent asks 1–3 short questions or shows a summary |
| Answer the questions, then confirm | `yes` | A clickable link is shown |
| Open the new template in `Chat Templates → Edit` | — | Title is filled; System Prompt has the parts `### Dialog instructions ###` and `### Extraction rules ###` |

Expected result: A normal, editable template is created from a plain-language description.

---

### TC-03-FB-071-04 — Booking chat also creates a calendar
Priority: High
Time: 15 min

| Action | Data | Expected result |
|---|---|---|
| Open `Quick Setup` | — | — |
| Type and send | `Book a 30-minute apartment viewing appointment with tenants.` | The agent says a calendar will be created and asks **only** for a calendar name |
| Type and send | `Viewings North` | Summary shown, asks to confirm |
| Type and send | `yes` | Link shown; the agent says you can change the calendar in `Calendars` |
| Click `Calendars` | — | `Viewings North` is in the list |

Expected result: A calendar is created and connected to the new template.

---

### TC-03-FB-071-05 — Leaving the page clears the chat
Priority: High
Time: 10 min

| Action | Data | Expected result |
|---|---|---|
| Open `Quick Setup`, type and send | `I need a survey chat` | Agent answers |
| Click `Dashboard` | — | Dashboard opens |
| Click `Quick Setup` | — | Only the welcome message is shown; your earlier message is gone |

Expected result: Quick Setup always starts fresh.

---

### TC-03-FB-071-06 — Empty message cannot be sent
Priority: Medium
Time: 10 min

| Action | Data | Expected result |
|---|---|---|
| Open `Quick Setup` | — | — |
| Click Send with an empty text box | — | Nothing is sent; a hint asks for text |
| Type only spaces and click Send | `     ` | Same: nothing sent |

Expected result: Blank messages are blocked.

**FA-03 total: 70 min → about 1.5 hours with extra time.**

---

## FA-04 — Chat-template management

### TC-04-FB-005-01 — Create a template where the client writes first
Priority: High
Time: 10 min

| Action | Data | Expected result |
|---|---|---|
| Open url | `http://localhost:64921/Chats` | Chat Templates list |
| Click `Create` | — | Form opens; System Prompt is empty |
| Type into Title | `Tenant Intake` | — |
| Select Dialog initiator | `Client` | — |
| Click `View/Edit` on System Prompt and type | `### Dialog instructions ###` + Enter + `Ask for name and email.` + Enter + `### Extraction rules ###` + Enter + `Return name and email.` | — |
| Leave Opening message empty; click `Save` | — | Saved; `Tenant Intake` appears in the list |

Expected result: A template saves without an opening message when the Client starts.

---

### TC-04-FB-005-02 — Bot needs an opening message
Priority: High
Time: 5 min

| Action | Data | Expected result |
|---|---|---|
| Click `Create`, type Title | `Bot First` | — |
| Select Dialog initiator | `Bot` | — |
| Type a System Prompt | `Greet the user.` | — |
| Leave Opening message empty; click `Save` | — | Red error on Opening message; not saved |
| Type into Opening message | `Hi! I can help you book a viewing.` | — |
| Click `Save` | — | Saved |

Expected result: When the Bot starts, the opening message is required.

---

### TC-04-FB-005-03 — Title and System Prompt are required
Priority: High
Time: 5 min

| Action | Data | Expected result |
|---|---|---|
| Click `Create`; leave Title empty; type a prompt; click `Save` | — | Error on Title |
| Type Title, clear System Prompt, click `Save` | `No Prompt` | Error on System Prompt |

Expected result: You cannot save without a title or a prompt.

---

### TC-04-FB-005-04 — Edit a template
Priority: High
Time: 10 min

| Action | Data | Expected result |
|---|---|---|
| In the list click `Edit` on `Tenant Intake` | — | Edit page opens with saved values |
| Change Title | `Tenant Intake v2` | — |
| Type into Completion message | `Thanks, {{client_name}}. We will contact you on {{date}}.` | — |
| Click `Save`, then reload | — | Both changes are saved; the completion text is stored exactly as typed |

Expected result: Changes are saved and visible after reload.

---

### TC-04-FB-005-05 — Delete a template
Priority: High
Time: 5 min

| Action | Data | Expected result |
|---|---|---|
| Open the Edit page of a test template, click `Delete` | — | A confirmation dialog appears |
| Click `Cancel` | — | Template is still there |
| Click `Delete` again, then confirm | — | Back to the list; the template is gone |

Expected result: Delete asks for confirmation and then removes the template.

---

### TC-04-FB-028-01 — No "Advanced" tab anymore
Priority: Medium
Time: 10 min

| Action | Data | Expected result |
|---|---|---|
| Open `Create` and any `Edit` page; look at all tabs | — | No `Advanced` or `Branches` tab, no "required fields" builder, no `Enable advanced features` switch |
| Log in as `qa.other@example.test`; open the Edit URL of `qa.pro`'s template | copy the URL from the other user | "Not found" page; nothing about the template is shown |

Expected result: Old advanced settings are gone, and other users cannot open my templates.

**FA-04 total: 45 min → about 1 hour with extra time.**

---

## FA-05 — Prompt editor and reusable templates

### TC-05-FB-059-01 — Editor layout and View/Edit
Priority: High
Time: 5 min

| Action | Data | Expected result |
|---|---|---|
| Open a template Edit page (desktop screen) | — | Title and Dialog initiator are on one line; Opening and Completion message are side by side above the prompt |
| Look at System Prompt | — | Shows in read-only "View" mode; a `View/Edit` button is present |
| Look at the editor toolbar | — | No buttons for link, image, code or quote |
| Click `View/Edit` | — | You can type |

Expected result: The layout and editor match the spec.

---

### TC-05-FB-059-02 — Markdown shows nicely and is safe
Priority: High
Time: 10 min

| Action | Data | Expected result |
|---|---|---|
| Click `View/Edit` and type | `## Instructions` + Enter + `- Ask **name**` + Enter + `<script>alert(1)</script>` | — |
| Click `View/Edit` again | — | Heading, bullet and bold are shown; **no** pop-up appears |
| Click `Save`, reload | — | Text is saved as typed |

Expected result: Formatting works and scripts do not run.

---

### TC-05-FB-059-03 — Pick a System Template (asks before replacing)
Priority: High
Time: 10 min

| Action | Data | Expected result |
|---|---|---|
| Type into System Prompt | `ORIGINAL` | — |
| Open the `System Templates` dropdown and pick one | `Leasing — Schedule viewing` | A dialog warns that the prompt will be fully replaced; the editor still shows `ORIGINAL` |
| Click `Cancel` | — | Still `ORIGINAL` |
| Pick it again and confirm | — | The editor now shows the template text; `ORIGINAL` is gone |
| Type an extra line and `Save` | `My extra line` | Saved with the extra line |

Expected result: The template replaces the prompt only after you confirm, and you can still edit it.

---

### TC-05-FB-060-01 — Save my prompt as a User Template
Priority: High
Time: 10 min

| Action | Data | Expected result |
|---|---|---|
| Type into System Prompt | `MY PROMPT v1` | — |
| Click the `Save` arrow button next to User Templates | — | A small window asks for a Template name |
| Click OK with an empty name | — | Error: name required |
| Type a name and click OK | `My Leasing Prompt` | `My Leasing Prompt` appears in the User Templates list |
| Click `Save` again with the same name | `My Leasing Prompt` | Error: name already used |

Expected result: The prompt is saved as a personal template with a unique name.

---

### TC-05-FB-060-02 — Load and delete a User Template
Priority: High
Time: 10 min

| Action | Data | Expected result |
|---|---|---|
| Type into System Prompt | `CURRENT` | — |
| Click `Load` with nothing selected | — | Button is disabled or shows a message |
| Select `My Leasing Prompt`, click `Load` | — | Dialog warns about replacing; click confirm |
| Look at the editor | — | Shows `MY PROMPT v1` |
| Select `My Leasing Prompt`, click `Delete User Template`, confirm | — | It disappears from the list; the editor text does not change |

Expected result: Load replaces the prompt after confirmation; delete removes only the personal template.

---

### TC-05-FB-060-03 — User Templates are private
Priority: Medium
Time: 10 min

| Action | Data | Expected result |
|---|---|---|
| As `qa.pro`, save a User Template | `Pro Only` | In list |
| Log out, log in as `qa.other@example.test`, open `Chat Templates → Create` | — | `Pro Only` is **not** in User Templates |
| Look at the System Templates dropdown | — | Same system list as `qa.pro` sees |

Expected result: Personal templates are only visible to their owner; system templates are shared.

**FA-05 total: 55 min → about 1 hour with extra time.**

---

## FA-06 — Chat links and access controls

### TC-06-FB-006-01 — Create a random link
Priority: High
Time: 10 min

| Action | Data | Expected result |
|---|---|---|
| Open a template → `Links` tab | — | Link table and a create form |
| Select Identifier | `Random` | — |
| Select Usage | `Reusable` | — |
| Leave Open limit empty, password off; click `Create` | — | A new row with a public URL, status `Active`, opens `0` |
| Click `Create` again | — | A second link with a different code |
| Open the first public URL in a new private window | — | The chat page opens |

Expected result: Random links are created, are different from each other, and open.

---

### TC-06-FB-006-02 — Custom link on the Business plan
Priority: High
Time: 10 min

| Action | Data | Expected result |
|---|---|---|
| Log in as `qa.business@example.test`, open a template → `Links` | — | — |
| Select Identifier | `Custom` | A text field appears |
| Type | `mychat-viewings` | — |
| Click `Create` | — | Row with URL ending in `/mychat-viewings` |
| Create again with | `mychat-viewings` | Error: already used |
| Create again with | `MyChat-Viewings` | Error: already used (upper/lower case does not matter) |

Expected result: Business users can pick their own link name, and it must be unique.

---

### TC-06-FB-006-03 — Custom link is not allowed on Free and Pro
Priority: High
Time: 5 min

| Action | Data | Expected result |
|---|---|---|
| Log in as `qa.pro@example.test`, open a template → `Links` | — | `Custom` option is greyed out with a plan message |
| Log in as `qa.free@example.test`, same | — | Same |

Expected result: Only the Business plan can use custom links.

---

### TC-06-FB-006-04 — Bad custom names are rejected
Priority: Medium
Time: 10 min

| Action | Data | Expected result |
|---|---|---|
| As Business, create Custom with | (empty) | Error |
| Create with | `my chat` | Error (space) |
| Create with | `my/chat?x` | Error (bad characters) |
| Create with | `ab` | Error (too short) |

Expected result: Each bad name shows a clear error.

---

### TC-06-FB-006-05 — Single-use link works once
Priority: High
Time: 10 min

| Action | Data | Expected result |
|---|---|---|
| Create a link with Usage | `Single-use` | Active, opens `0` |
| Open the public URL in a private window | — | Chat opens |
| Refresh the Links tab | — | Opens `1`; link is no longer active |
| Open the URL again in a new private window | — | Message: link not available |

Expected result: The link stops working after the first open.

---

### TC-06-FB-006-06 — Open limit
Priority: High
Time: 15 min

| Action | Data | Expected result |
|---|---|---|
| Create a link, Usage `Reusable`, Open limit | `2` | Row shows limit 2 |
| Open the URL in private window 1 | — | Chat opens |
| Open in private window 2 | — | Chat opens; Links tab shows opens `2` |
| Open in private window 3 | — | Message: limit reached |
| Create a link with Open limit | `0` | Error: must be a positive number |

Expected result: The link stops at the limit; zero is not allowed.

---

### TC-06-FB-006-07 — Password protection
Priority: High
Time: 10 min

| Action | Data | Expected result |
|---|---|---|
| Turn on the `Password protected` switch | — | A password field appears |
| Type | `Secret123!` | — |
| Click `Create` | — | Row shows password: Yes; the password itself is **not** shown anywhere |
| Open the public URL | — | The page asks for a password; the chat does not start |

Expected result: The password is hidden after saving and the client is asked for it.

---

### TC-06-FB-006-08 — Edit, deactivate, activate, delete a link
Priority: High
Time: 10 min

| Action | Data | Expected result |
|---|---|---|
| Click `Edit Link` on a link | — | A pop-up window opens |
| Change Open limit to | `10` | — |
| Turn password off; save | — | Row shows limit 10, password No |
| Click `Deactivate`, confirm | — | Status `Inactive`; opens counter unchanged |
| Open the public URL | — | Message: link inactive |
| Click `Activate`, confirm | — | Status `Active`; URL works again |
| Click `Delete`, confirm | — | Link removed; the template and other links are still there |

Expected result: All link actions work and ask for confirmation.

---

### TC-06-FB-062-01 — QR code
Priority: High
Time: 10 min

| Action | Data | Expected result |
|---|---|---|
| In the link's `Actions`, click `QR code` | — | Pop-up with a QR picture, the link text, `Copy link` and `Download PNG`; no error text |
| Scan the QR with a phone | — | It opens the same public URL |
| Click `Copy link` | — | Link is in the clipboard |
| Click `Download PNG` | — | A PNG file downloads |
| Close and refresh the Links tab | — | Nothing about the link changed (no new link, same counters) |

Expected result: The QR code points to the same link and changes nothing.

---

### TC-06-FB-062-02 — No QR for inactive links; password not in QR
Priority: Medium
Time: 5 min

| Action | Data | Expected result |
|---|---|---|
| Look at `Actions` of an inactive link | — | `QR code` is hidden or greyed out |
| Open `QR code` on a password-protected active link and scan | — | QR gives only the URL; no password in it |

Expected result: QR follows link availability and never contains the password.

**FA-06 total: 95 min → about 2 hours with extra time.**

---

## 4. Summary

| Area | Test cases | Raw time | With 20% |
|---|---|---|---|
| FA-02 User profile | 6 | 45 min | 1 h |
| FA-03 Quick Setup | 6 | 70 min | 1.5 h |
| FA-04 Chat templates | 6 | 45 min | 1 h |
| FA-05 Prompt editor | 6 | 55 min | 1 h |
| FA-06 Chat links | 10 | 95 min | 2 h |
| **Total** | **34** | **310 min** | **6.5 h (one working day)** |

## 5. Things I was not sure about

1. The BRD says custom links are for **Business** only; the FB-006 spec says "Gold" (old name). I tested as Business only.
2. The exact length and allowed characters of random links are stored in the database, so I did not check them exactly.
3. Completion message words like `{{client_name}}` and `{{date}}` — I only checked that they are saved, not that they are replaced in the chat.
4. Quick Setup answers come from an AI, so the exact wording can change; I checked the steps, not the words.
