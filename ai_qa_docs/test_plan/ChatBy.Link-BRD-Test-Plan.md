# Test Plan: ChatBy.Link MVP

**Project**: ChatBy.Link MVP
**Source requirements**: `docs/ChatBy.Link-BRD.md` v1.2 (2026-04-28), with the FB-028 MVP update (2026-05-13)

## Document Revision History

| Date | Version | Description | Author | Reviewer | Approver |
|---|---|---|---|---|---|
| TBD | 0.1 | Test plan created from the BRD (10 test cases) | [author] | | |
| | | | | | |

## Table of Contents

1. Introduction
2. Scope
3. Quality Objectives
4. Test Approach
5. Roles and Responsibilities
6. Entry and Exit Criteria
7. Suspension Criteria and Resumption Requirements
8. Test Strategy
9. Resource and Environment Needs
10. Test Schedule
11. Test Cases
12. Open Conflicts
- Approvals
- Terms and Acronyms

## 1 Introduction

ChatBy.Link lets a platform user create an AI-driven data-collection chat, send a link to a client, and receive the collected data. The client needs no account. This document describes the approaches and methods for testing the MVP's functional and non-functional requirements. It covers objectives, responsibilities, entry and exit criteria, scope, schedule, and the test cases that check the BRD's requirements. It also identifies the test deliverables and what is in and out of scope.

## 2 Scope

The plan targets functional testing of the platform against the BRD, plus the non-functional checks in BRD §7.

### 2.1 Functions to be tested

- Authentication and account registration (BRD §5.1)
- Chat creation and configuration with prompt sections (BRD §5.2.1, FB-028)
- Link access settings: single-use, reusable, open limit, password, custom link (BRD §5.2.2)
- AI conversation and completion (BRD §5.4)
- Operator takeover: live view, pause, manual message, resume (BRD §5.5)
- Completion actions: email and webhook (BRD §5.6)
- Attachments by plan (BRD §8)
- Plan limits for active chats, link sends, and messages (BRD §8, §9)
- Non-functional: TLS, password hashing, secrets handling, browser support, metrics without PII (BRD §5.9.5, §7)

### 2.2 Functions not to be tested

- Team and multi-user accounts, Google Calendar integration, AI scoring, request deduplication, typing-speed analytics, native mobile apps, and billing or invoicing (BRD §10).
- Campaigns (BRD §5.8). They need their own plan.
- Link distribution by email and SMS (BRD §5.7), Google-only and Google-linked sign-in (BRD §5.1), and export (BRD §6.5). These were left out of the 10-case selection and can be added later.
- Required-field builder, criticality levels, and conditional branching. FB-028 removed them from the MVP.

## 3 Quality Objectives

### 3.1 Primary Objectives

Assure that the MVP meets the BRD requirements, including the functional and non-functional requirements in §5 and §7, and the user stories in §6. The core promise is that a client completes a chat without registering, and the platform delivers the collected data to the user through completion actions. Changes to the BRD or to the feature specs are documented and tested within the time available.

### 3.2 Secondary Objectives

Identify and expose all issues and associated risks, communicate known issues to the project team, and make sure all issues are addressed before release. Documentation conflicts between the BRD and the feature specs are logged and resolved before sign-off (see section 12).

## 4 Test Approach

The approach is analytical and requirements-based. The BRD is analyzed to plan and design tests. Each test case traces to a BRD section or user story (see section 11). Test cases are written from the BRD, with the feature specs used only to resolve gaps and conflicts. Experience-based testing and error guessing supplement the scripted cases, using the testers' experience with chat and form-based products.

### 4.1 Test Automation

- API checks for links, plan limits, and completion webhooks can be automated with Postman collections, reusing them in CI.
- The client chat flow (TC-06) and the operator flow (TC-09) can be automated with Playwright for .NET in `Portal.UiTests` for smoke runs. Performance data is captured during those runs.
- Unit tests remain part of the development process.

## 5 Roles and Responsibilities

| Role | Staff Member | Responsibilities |
|---|---|---|
| Project Manager | [name] | 1. Acts as the primary contact for the development and QA teams. 2. Responsible for the project schedule and the overall success of the project. |
| QA Lead | [name] | 1. Participates in the project plan creation and update. 2. Plans and organizes the test process for the release. 3. Coordinates QA on issues found during testing. 4. Reports progress to the PM. 5. Leads the Bug Triage Meetings. |
| QA | [name] | 1. Understands the BRD and feature specs. 2. Writes and executes test cases. 3. Prepares the requirements traceability matrix (RTM). 4. Reviews test cases and the RTM. 5. Reports and tracks defects. 6. Retests and runs regression testing. 7. Prepares test data. |

## 6 Entry and Exit Criteria

### 6.1 Entry Criteria

- Test environments are installed, configured, and working: local stack with Portal, ChatWebApp, and seeded MS SQL.
- The BRD and the relevant feature specs are available to testers.
- Test tools are installed and working, including the email and webhook test receivers.
- Test data is available: test accounts for Free, Pro, and Business plans; a test chat; the LiteLLM test target responding.
- The test environment has administration support.
- QA has read and understood the BRD and the FB-028 update.
- Test cases and the RTM have been reviewed.

### 6.2 Exit Criteria

- All P1 test cases pass.
- No open Severity 1 or Severity 2 defects. No open Priority 1 defects.
- All high-risk areas (authentication, link access, completion actions, plan limits) have been tested, with only minor residual risk left.
- Conflicts C2 to C6 (section 12) are resolved by the product owner, or the chosen behavior is recorded.
- The schedule has been met, or the change is approved.

## 7 Suspension Criteria and Resumption Requirements

### 7.1 Suspension Criteria

- The build contains serious defects that block or seriously limit testing progress (for example, login is broken or the AI never replies).
- Significant change in requirements suggested by the client.
- Software or hardware problems in the test environment.
- Assigned resources are not available when the test team needs them.

### 7.2 Resumption Criteria

Testing resumes only after the problems that caused the suspension are resolved and the QA Lead confirms the build is testable.

## 8 Test Strategy

### 8.1 QA Role in the Test Process

- **Understanding requirements:** the BRD and feature specs are reviewed. The FB-028 update is applied, and conflicts are logged.
- **Preparing test cases:** QA writes the cases in section 11, covering the BRD scenarios and the stated expected results.
- **Preparing the test matrix:** QA maps each test case to its BRD section and user story to show requirements coverage.
- **Reviewing test cases and the matrix:**
  - The QA Lead peer-reviews the cases and the matrix.
  - Comments are returned to the author, who reworks them and resubmits.
  - The reviewer approves the reworked items.
- **Creating test data:** QA creates test accounts, plans, chats, and links on the test environment, based on the scenarios.
- **Executing test cases:** QA runs the cases on the test environment, records the actual result and Pass/Fail in the test case document.
- **Defect logging and reporting:** defects are logged with severity and priority (section 8.4), and the developer is informed.
- **Retesting and regression:** fixed defects are retested by QA and the status is updated. Regression testing runs when needed.
- **Release:** once all reported defects are fixed and no new ones are found, the build is deployed to the test environment by the PM. QA signs off the test results.

### 8.2 Bug Life Cycle

All defects found during testing are logged in the defect tracker. The life cycle follows the states below:

- **New:** the defect is logged.
- **Assigned:** the developer takes ownership.
- **Resolved:** the developer reports the fix.
- **Verified:** QA confirms the fix works. The defect is closed.
- **Reopened:** QA is not satisfied with the fix. The defect returns to Assigned.
- **Closed:** the defect is closed after verification.

The possible resolutions are Fixed, Duplicate, Won't Fix, Works for Me, Invalid, Remind, and Later.

### 8.3 Testing Types

- **Black box testing:** tests the functional requirements of the platform. It derives input conditions that fully exercise each requirement, for example the link states in TC-03.
- **GUI testing:** tests the UI of the admin dashboard and the client chat. It covers look and feel, error messages, spelling, and BRD §7 browser support.
- **Integration testing:** tests the interaction between Portal, ChatWebApp, the shared MS SQL database, the AI provider, email, and webhooks. The completion-action flow in TC-07 is the main integration case.
- **Functional testing:** finds unexpected behavior in the platform. It checks correctness, reliability, and accuracy of collected data and of plan enforcement (TC-10).
- **System testing:** tests the complete, integrated system against the BRD.
- **Performance testing:**
  - check the page load time of the client chat (target: BRD §7 has no SLA, so the target is set by the QA Lead);
  - check the operation of the system under concurrent sessions.
- **Security checks:** TLS version, password storage, and secrets scanning from BRD §7.
- **User acceptance testing (UAT):** the client confirms the system is ready for operational use. UAT is done at the client's site. Alpha testing is run by the client on the developer's site. Beta testing is run by a limited group of client users.

### 8.4 Bug Severity and Priority Definition

Severity and priority are both used to classify defects and decide when they are fixed. Testing assigns a severity to every defect. The QA Lead makes sure the severity is correct.

**Severity list**

| ID | Severity | Description |
|---|---|---|
| 1 | Critical | The platform crashes or causes unrecoverable conditions. Examples: a server crash, data corruption, potential data loss, a hang requiring a restart. |
| 2 | High | A major component is unusable because of a failure or incorrect functionality. Examples: a client cannot finish a chat, a limit is not enforced, a paused bot still replies. The defect may have a workaround, but it is inconvenient. |
| 3 | Medium | Incorrect functionality of a component or process. A simple workaround exists. |
| 4 | Minor | Documentation errors, or cosmetic issues that were already accepted as severity 3. |

**Priority list**

| ID | Priority | Description |
|---|---|---|
| 1 | Must Fix | The defect must be fixed immediately. The release cannot ship with it. |
| 2 | Should Fix | An important problem to fix as soon as possible. Shipping it would embarrass the company. |
| 3 | Fix When Have Time | Fix within the time available. If it does not delay the release, fix it. |
| 4 | Low Priority | Fix after all other defects. Enhancements and good-to-have features are out of the current scope. |

**Bug Triage Meetings:** the QA Lead, the Development Lead, and the PM meet on a regular schedule to assign priority to all active defects, both new and unresolved.

## 9 Resource and Environment Needs

### 9.1 Testing Tools

| Process | Tool |
|---|---|
| Test case design and management | Markdown test plans in the repo (`ai_qa_docs/test_plan/`) |
| Test case tracking and RTM | Markdown RTM (section 11); spreadsheet only if the team requires one |
| Manual test execution | Browsers: Chrome, Firefox, Edge (desktop); iOS Safari and Android Chrome (mobile) |
| API checks | Postman CLI (installed on this machine) |
| UI automation (smoke) | Playwright for .NET, in `Portal.UiTests` (uses `UiBrowserLauncher.cs`) |
| Backend tests | `dotnet test` on `Portal.Tests` |
| Database schema checks | `Database` project (`Database.sqlproj`) through Visual Studio / SSDT |
| Container checks | Docker (`Util/docker-compose.yml`) |
| Log and metric checks | Serilog output, viewed in Kibana (ELK stack) |
| Spec and planning workflow | Spec Kit (`/speckit.*`) with `AGENTS.md` |
| Defect management | [defect tracker: confirm the tool] |
| Test reporting | Markdown report, exported to PDF when shared |

### 9.2 Configuration Management

- Code CM: Git, one monorepo solution (`Portal`, `ChatWebApp`, `Database`, and the test projects).
- Branch naming: one branch per feature or fix, named after its spec (`FB-xxx-...` or `FIX-xxx-...`).
- Specs and docs: `specs/` and `docs/` folders, with the active feature pointer in `AGENTS.md`. [confirm whether these are committed to Git or kept separately]

### 9.3 Test Environment

- **Application stack:** C# / .NET 8. `Portal` is ASP.NET Core MVC with Razor views, EF Core, ASP.NET Core Identity, Serilog, and SignalR for real-time updates. `ChatWebApp` is a separate ASP.NET Core app that runs in a Linux Docker container. The UI uses Bootstrap, INSPINIA, and Font Awesome.
- **Database:** one shared MS SQL database. `Portal` objects are in `dbo`, and `ChatWebApp` objects are in `chat`. The schema is owned by the `Database` project and synced to the target database by schema compare. EF migrations are not used.
- **Local stack:**
  - Build: `dotnet build Portal.sln`.
  - Start: `docker compose -f Util/docker-compose.yml up --build -d`. Stop: `docker compose -f Util/docker-compose.yml down`.
  - Portal readiness check: `GET http://localhost:64921/Chats` before UI runs.
  - Connection string comes from the `ConnectionStrings__DefaultConnection` environment variable, not from a tracked file.
  - Seed Free, Pro, and Business plans.
- **AI provider:** LiteLLM test target `litellm.corp.ltaresearch.com` with model `llama3`, from the FB-008 spec. The key comes from a local environment variable and never from tracked files.
- **Integrations:**
  - Email: the existing SMTP or local-test adapter (reused from FB-014).
  - SMS: Twilio test account.
  - Payments: Stripe test mode with test keys and test cards, for FB-029 and later.
  - Webhooks: a local test receiver that captures the POST body and headers.
- **Logs and metrics:** Serilog events go to Logstash, then Elasticsearch, and are viewed in Kibana.
- **Support level 1 (browsers):**
  - Desktop: Chrome, Firefox, and Edge (latest), for manual testing. Chromium through Playwright for UI automation.
  - Mobile: iOS Safari and Android Chrome (BRD §7).
- **Support level 2:** other browsers not listed above.
- **Support level 3:** anything else, out of scope for this release.

## 10 Test Schedule

Dates are not set in the BRD. The PM fills them in.

| Task Name | Start | Finish | Effort | Comments |
|---|---|---|---|---|
| Test planning | TBD | TBD | | |
| Review requirements (BRD and feature specs) | TBD | TBD | | Log conflicts in section 12 |
| Create test basis (test cases and RTM) | TBD | TBD | | Section 11 is the starting point |
| Staff and train test resources | TBD | TBD | | |
| First deploy to QA test environment | TBD | | | |
| Functional testing: Iteration 1 | TBD | TBD | | TC-01 to TC-05 |
| Iteration 2 deploy to QA test environment | TBD | | | |
| Functional testing: Iteration 2 | TBD | TBD | | TC-06 to TC-10 |
| System testing | TBD | TBD | | |
| Regression testing | TBD | TBD | | |
| UAT | TBD | TBD | | At the client's site |
| Resolution of final defects and final build testing | TBD | TBD | | |
| Deploy to staging environment | TBD | | | |
| Performance testing | TBD | TBD | | |
| Release to production | TBD | | | |

## 11 Test Cases

Each case traces to the BRD. The feature specs were used only to resolve conflicts (noted in each case).

### TC-01: Email registration requires address confirmation (P1)
- **Trace**: US-001, §5.1.
- **Steps**: register with a new email and password. Try to sign in before confirming. Confirm the address, then sign in.
- **Expected**: sign-in is refused before confirmation and succeeds after it.

### TC-02: Create a chat from the two prompt sections (P1)
- **Trace**: US-003, US-004, §5.2.1, FB-028.
- **Steps**: create a chat with a name, a system prompt containing `Dialog instructions` and `Extraction rules`, a Bot initiator with an opening message, and a completion message with `{{client_name}}`.
- **Expected**: the chat saves and lists correctly. A Bot initiator without an opening message is rejected. The editor shows no required-field builder, criticality levels, or conditional branch controls (FB-028).
- **Conflict note**: BRD §5.3, §5.4, and §9 still describe those controls (C1).

### TC-03: Single-use, reusable, and open-limit links behave as specified (P1)
- **Trace**: §5.2.2.
- **Steps**:
  1. Create a single-use link. Open it once, then again.
  2. Create a reusable link. Open it several times.
  3. Create a link with an open limit of 2. Open it three times.
- **Expected**: the single-use link is deactivated after the first open. The reusable link stays active until disabled. The limited link is deactivated when the limit is reached, and the third open is refused.

### TC-04: Password-protected link asks for the password before the chat (P1)
- **Trace**: US-006, US-010, §5.2.2.
- **Steps**: create a link with a password. Open it, enter a wrong password, then the correct one.
- **Expected**: the chat opens only after the correct password. The wrong password is refused and the chat doesn't open.

### TC-05: Custom link is available only on the Business plan (P1)
- **Trace**: §5.2.2, §8.
- **Steps**: as a Free and a Pro user, try to set a custom link. As a Business user, set a custom link, then try to set a duplicate.
- **Expected**: Free and Pro users are refused. Business users can create the link. A duplicate is refused with an error, and the user's input is kept.
- **Conflict note**: the BRD says "Business" but FB-006 says "Gold" (C2).

### TC-06: Client completes the chat and receives the completion message (P1)
- **Trace**: US-009, US-011, §5.2.1, §5.4.
- **Steps**: open a reusable link as a client without registering. Answer the AI's questions until the data is collected. Confirm the completion message shows the substituted `{{client_name}}` and `{{date}}`.
- **Expected**: the client never needs to register. The completion message appears with both variables filled in, not as raw placeholders. The session is marked completed.

### TC-07: Completion actions send the collected data by email and POST it to a webhook (P1)
- **Trace**: US-007, §5.6.
- **Steps**:
  1. Configure an email action and a webhook action on a chat. Complete a session.
  2. Check the email at the configured address.
  3. Check the POST at the configured URL.
- **Expected**: the email contains a summary of the collected data. The webhook receives a POST with JSON data. Both happen once per completed session, not on every refresh. Multiple actions can be set on one chat.

### TC-08: Attachments are available on Pro and Business and not on Free (P1)
- **Trace**: US-012, §8.
- **Steps**: as a Free user, try to attach a file in a chat. As a Pro user, attach a PDF and a photo.
- **Expected**: Free users are refused with a clear message. Pro users can attach both files, and the owner can see them in the session.
- **Conflict note**: FB-009 allows attachments on Free, and FB-040 disables them there (C3).

### TC-09: Owner sees messages live, pauses the bot, takes over, and resumes it (P1)
- **Trace**: US-013, US-014, US-015, §5.5.
- **Steps**:
  1. Open a session in the owner's dashboard. Send a client message from another browser. Check that it appears without a refresh.
  2. Press Pause bot. Send a client message. Confirm no AI reply starts.
  3. Send a manual message. Check it appears in the client's chat.
  4. Press Resume bot. Send a client message.
- **Expected**: messages appear in real time. The AI stays silent while paused and resumes afterward. The client sees the owner's message.
- **Conflict note**: the BRD allows parallel AI and operator messages (§5.5). FB-011 forbids manual messages without a pause in its first slice (C4).

### TC-10: Plan limits are enforced for chats, link sends, and messages (P1)
- **Trace**: US-020, US-021, US-022, §8, §9.
- **Steps**:
  1. On a Free account, create the 4th active chat. It should be refused (Free allows 3).
  2. Use up the Free link-send quota of 10. The 11th send should be refused.
  3. Use up the monthly message quota of 250. The next message should be refused.
  4. Check that usage is shown, and that a notification appears near the limit.
- **Expected**: each limit blocks the action at exactly the stated number. Usage and a warning are shown. Limits come from the database, not from code.
- **Conflict note**: the SMS quota is not in the BRD plan table (C5).

### Non-functional checks (BRD §7, §5.9.5)

| Requirement | How to check | Priority |
|---|---|---|
| TLS 1.2+ for all traffic | Check the TLS version the server accepts with a scanner | P1 |
| Passwords hashed with ASP.NET Core Identity | Inspect the stored value; it must not be plain text | P1 |
| Secrets not in source | Search tracked files for API keys; the scan must find none | P1 |
| Browser support | Run TC-06 on iOS Safari, Android Chrome, and desktop Chrome, Firefox, and Edge | P3 |
| Metrics without PII | Check the event logs for names, phone numbers, or end-client emails; there must be none | P2 |

### RTM (summary)

| TC | BRD reference | Priority |
|---|---|---|
| TC-01 | US-001, §5.1 | P1 |
| TC-02 | US-003, US-004, §5.2.1 | P1 |
| TC-03 | §5.2.2 | P1 |
| TC-04 | US-006, US-010, §5.2.2 | P1 |
| TC-05 | §5.2.2, §8 | P1 |
| TC-06 | US-009, US-011, §5.2.1, §5.4 | P1 |
| TC-07 | US-007, §5.6 | P1 |
| TC-08 | US-012, §8 | P1 |
| TC-09 | US-013, US-014, US-015, §5.5 | P1 |
| TC-10 | US-020, US-021, US-022, §8, §9 | P1 |

## 12 Open Conflicts

These conflicts are between the BRD and other documents. Each must be resolved, or the chosen behavior recorded, before sign-off (section 6.2).

| # | Conflict | BRD says | Other source says | Affects |
|---|---|---|---|---|
| C1 | Required fields and conditional branches | §5.3, §5.4, §9 still describe them | FB-028 removes them from the MVP | TC-02 |
| C2 | Custom-link plan name | §5.2.2: Business | FB-006 FR-004: Gold; FB-004 uses Free/Basic/Gold | TC-05 |
| C3 | Attachments on Free | §8: No | FB-009: allowed; FB-040: disabled | TC-08 |
| C4 | Parallel operator messages | §5.5: allowed | FB-011 FR-010: forbidden in first slice | TC-09 |
| C5 | SMS quota on Free and Pro | §8 counts messages, no SMS quota | FB-040: Pro 50, Business 200 SMS, no Free value | TC-10 |
| C6 | Plan names | §8: Free/Pro/Business | FB-004: Free/Basic/Gold | all plan cases |
| C7 | Validation retry limit | §9 mentions a retry limit | Superseded by FB-028 | not tested |

## Approvals

| | Project Manager | QA Lead |
|---|---|---|
| Name | | |
| Signature | | |

## Terms and Acronyms

| Term | Definition |
|---|---|
| API | Application Program Interface |
| BRD | Business Requirements Document |
| CM | Configuration Management |
| GUI | Graphical user interface |
| MVP | Minimum viable product |
| PM | Project manager |
| QA | Quality Assurance |
| RTM | Requirements Traceability Matrix |
| TLS | Transport Layer Security |
| UAT | User acceptance testing |
