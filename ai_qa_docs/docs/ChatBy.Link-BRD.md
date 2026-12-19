# ChatBy.Link: Business Requirements Document (BRD)

**Version**: 1.2  
**Stage**: MVP  
**Market**: United States  
**Document status**: Draft — revisions based on v1.2 architectural decisions  
**Product**: ChatBy.Link  
**Scope**: MVP (minimum viable product)  
**Target market**: United States  
**Last updated**: 2026-04-28

> **MVP update, FB-028 (2026-05-13)**: advanced scenarios have been removed from the MVP.
> The current AI chat configuration uses a simple prompt flow:
> `Dialog instructions` control the conversation, while `Extraction rules` define
> prompt-based business JSON. The required-field builder, strict validation/retry
> collection state, and conditional branching are no longer supported MVP
> behavior and must not be included in new features without a separate backlog item.

**Related documents**:

- [Feature Backlog: ChatBy.Link MVP](Feature-Backlog.md)
- [Stripe integration reference for FB-029–FB-033](StripeDoc.md)

## 1. Executive Summary

ChatBy.Link is an AI platform for collecting structured data through a chat link.
A user creates a session and sends a unique link to a client, after which an AI bot
conducts the conversation independently: it collects, validates, and exports
information without requiring the client to register or install an application.

Core product value:

- Time savings: the operator does not need to interact with every client personally.
- Fewer errors: clients enter their own data, avoiding information loss during phone dictation.
- Instant start: the product is ready to use through a URL, with no integrations required.

## 2. Problem Statement

Collecting structured data from multiple candidates or clients through phone calls,
email, and paper forms is inefficient, error-prone, and difficult to scale.
Existing chatbots require deep technical integration or expensive enterprise
contracts. The market lacks a lightweight, AI-native tool that lets anyone launch
an intelligent data-collection form through a single link within minutes.

## 3. Target Users

### 3.1 Primary User (Platform Customer)

Any individual or business that needs to collect structured data from multiple
candidates. No technical expertise is required. The MVP targets single-user
accounts. Multi-user (team) access is outside the MVP scope, but the technical
solution must account for this capability so it can be implemented at later stages.

### 3.2 Priority Business Processes at Launch

| Business process | Primary use case | Key data |
|---|---|---|
| Long-term housing rental | Initial tenant screening before a showing | Income, employment, references, move-in date |
| HR / Recruitment | Candidate screening before an interview | Experience, availability, salary expectations, work authorization |
| Car sales | Buyer prequalification | Budget, trade-in, financing needs |
| Service appointments | Initial data collection before a visit (medical, legal, consulting) | Personal details, purpose of visit, documents |
| Real estate | Buyer and seller qualification; requests for repairs, maintenance, pest control, and other property services | Budget, mortgage approval, property preferences |

### 3.3 End Client (Link Recipient)

An individual who receives a link and completes the chat. This person is not a
registered platform user and interacts only through the web chat interface.
Registration and application installation are not required.

## 4. Solution Overview

The platform consists of three components:

1. Administrative web application: an account area for managing chats, reviewing
   responses, and configuring the account.
2. Chat web application: a mobile web page where the end client conducts a
   conversation with the AI.
3. Backend / API: orchestrates the AI, stores data, and manages deliveries and
   webhooks.

Primary workflow:

The user signs in → creates a chat (prompt sections, initiator/opening message,
link settings) → sends a unique link → the client opens the link and chats with
the AI → the bot follows `Dialog instructions` and updates business JSON according
to `Extraction rules` → the platform runs the configured completion actions
(email, webhook, SMS, export).

### 4.1 Technology Stack

- The administrative web application and Backend / API are implemented in .NET Core.
- The chat web application (client chat) is implemented as a separate `ChatWebApp`
  project in the current Solution. `ChatWebApp` must be a Docker-enabled .NET Core
  web application.
- `Portal` and `ChatWebApp` use the same MS SQL database.
- All projects are maintained in a single Solution (monorepository). The shared
  database schema is managed exclusively through the `Database` project.

## 5. Functional Requirements

### 5.0 General Architectural Requirements: Database-Backed Configuration

All business-configurable system parameters must be stored in the shared MS SQL
database rather than in code, YAML, JSON, or other file-based configuration.

- Plans, limits, link-generation parameters, provider settings (SMS, email, AI),
  Logstash/ELK parameters, and other managed business settings are stored in
  database tables.
- Changing plans, limits, and managed parameters does not require rebuilding or
  redeploying code if the database schema already supports the required fields.
- Schema changes for new setting types are made only through the `Database`
  project and synchronized with the remote target database through schema
  compare/sync.
- The runtime behavior of `Portal` and `ChatWebApp` must read current parameters
  from the database through an agreed data-access layer and must not rely on file
  configuration for business rules.

### 5.1 Authentication

- Registration and sign-in with email and password. The email address must be
  confirmed during registration.
- Sign-in through Google (Gmail OAuth) is available on all plans, including Free.
- SMS OTP (Twilio) is an additional verification method available on Pro and
  higher plans. SMS messages are not sent on the Free plan.
- If a user registered manually (email and password) and later signs in through
  Gmail using the same email address, authentication succeeds for the same account.
- If an account was created through Gmail OAuth and the user attempts to sign in
  with email and password, the system returns an authentication error that advises
  the user to sign in with Google.

### 5.2 Chat Creation and Configuration

#### 5.2.1 Core Parameters

| Parameter | Description |
|---|---|
| Chat name | Internal label shown on the user's dashboard. |
| System prompt | Free-form text with `Dialog instructions` and `Extraction rules` sections; this is the only supported MVP method for configuring the AI conversation and business JSON. |
| Conversation initiator | Bot (the AI sends the first message) or Client (the client writes first). When “Bot” is selected, an opening-message text is specified. |
| Required fields (details) | The historical advanced builder was removed from the MVP in FB-028; new features use prompt-based `Extraction rules`. |
| Conditional logic | Historical conditional branching was removed from the MVP in FB-028; new features must not expect branch rules. |
| Completion message template | Configurable text sent by the bot after all data has been collected successfully. Supports variables such as `{{client_name}}` and `{{date}}`. |

#### 5.2.2 Link and Access Settings

| Option | Behavior |
|---|---|
| Single-use link | Deactivated after the first open. |
| Reusable (default) | Remains active until manually disabled. |
| Open limit | Numeric limit. The link is deactivated when the limit is reached. |
| Password protection | Optional. The user sets a password; the client enters it before accessing the chat. |
| Random link generation | A random URL string is generated automatically when a chat is created. The allowed character set and string length are stored in the database. Uniqueness is checked before saving. |
| Custom link | Available only on the highest plan (Business). The user specifies an arbitrary string, for example `https://chatby.link/mychat`. The string is checked for uniqueness; a conflict returns an error. |

#### 5.2.3 Data Extraction Rules

- In the MVP, data-collection rules are defined in `Extraction rules` within the
  system prompt.
- The system stores clean business JSON and an internal minimal metadata state
  (`missingFields`, `isComplete`, status/error/timestamps) without exposing
  service fields as user-facing business data.
- Advanced field-level validation, the regex builder, retry hints, and the strict
  required-field validation loop were removed from the MVP in FB-028.

### 5.3 Historical Field Criticality and Retry Mechanism

The section below is retained only as historical context from the early BRD. After
FB-028, strict required fields, field criticality, and retry-on-invalid are not part
of supported MVP behavior.

| Level | Code | AI behavior | Attempts |
|---|---:|---|---:|
| Mandatory | 1 | The AI does not move to subsequent questions until the field is completed. The conversation is blocked until the data is received. | Unlimited |
| High | 2 | The AI makes 4 attempts to obtain the data, then marks the field as missing and continues the conversation. | 4 |
| Medium | 3 | The AI makes 2 attempts to obtain the data, then marks the field as missing and continues the conversation. | 2 |
| Low | 4 | The AI asks once. If the data is not provided, it records the omission and continues. | 1 |

Format validation is applied only after data has been received. The number of
times the client is asked again after a format mismatch is set by a separate
parameter for each field (`retry_on_invalid`) and does not depend on criticality.

- `retry_on_invalid` is an integer specified by the user for every field that has
  a validation rule.
- After each failed validation, the AI repeats the question and provides an
  example of the correct format (`failure_hint`).
- Once `retry_on_invalid` is exhausted, behavior depends on field criticality:
  Mandatory fields continue to be required; all others are marked invalid and
  the conversation moves on.

### 5.4 AI Conversation Engine

- The AI independently conducts the conversation according to the user's system prompt.
- The bot uses `Dialog instructions` for the next question/response and
  `Extraction rules` for prompt-based business JSON.
- Portal Sessions displays simple business JSON; when the current JSON is absent,
  pending, failed, or cannot be parsed, it displays `Unknown`.
- The strict field-validation loop and conditional-branch activation were removed
  from the MVP in FB-028.
- The client can attach documents and photos. Attachments are stored and associated
  with the session.

### 5.5 Operator Intervention Mode (Hybrid Mode)

- The platform user sees all incoming client messages on the dashboard in real time.
- A “Pause bot” button is available for every session. When pressed, the AI stops
  responding and the operator switches to manual mode.
- If the operator has not paused the bot, the AI and operator may write in parallel;
  the client receives messages from both.
- Sent messages cannot be edited or deleted.
- The operator can resume the bot at any time.

### 5.6 Chat Completion Actions

After a chat is marked complete, one or more configured actions are executed.

| Action type | Description |
|---|---|
| Email notification | Sends a summary of the collected data to the configured address. |
| SMS notification | Sends a summary or confirmation through Twilio to the configured number. |
| Webhook | Sends a POST request containing JSON data to a user-specified URL. |
| Export | Makes session data available in JSON and CSV formats from the dashboard. |

Multiple actions can be configured for a single completed chat.

### 5.7 Notifications and Link Distribution

- The launch SMS provider is Twilio. Sending logic is abstracted behind an
  interface so additional providers can be connected in the future.
- Email delivery uses configurable SMTP or a provider API.
- Message templates (SMS and email) for sending links are configured in the
  account area. Default templates must be provided automatically when
  customization is not required.
- Message usage is counted per user and charged against the plan quota.

### 5.8 Campaigns

A campaign is a bulk launch of a chat for a predefined contact list. The user
associates a list of email addresses and/or phone numbers with an existing chat,
after which the platform automatically sends invitations and manages parallel
sessions.

#### 5.8.1 Campaign Parameters

| Parameter | Description |
|---|---|
| Campaign name | Internal identifier used on the dashboard. |
| Chat template | Existing chat whose settings are used to open sessions. |
| Contact list | Uploaded as a CSV file or entered manually. Fields: email and/or phone. Duplicates within one campaign are filtered during import. |
| Delivery channel | Email, SMS, or both. If a contact has only one channel, that channel is used. |
| Maximum parallel threads | Maximum number of simultaneously active sessions in the campaign. Configured by the user within the plan limit. |
| Campaign start | Immediately or on a schedule (date + time + time zone). |
| Contact limit per campaign | Determined by the plan (Free: 5, Pro: 300, Business: 1500). Stored in the database. |

#### 5.8.2 Campaign Lifecycle

| Status | Description |
|---|---|
| Draft | The campaign has been created but not started. |
| Scheduled | The campaign is scheduled for a future time. |
| Running | The campaign is active; sessions are opened as parallel capacity becomes available. |
| Paused | The user paused the campaign; active sessions continue, but no new sessions are opened. |
| Completed | All contacts have been processed. |
| Cancelled | The user cancelled the campaign; unfinished sessions are closed. |

#### 5.8.3 Additional Requirements

- Campaign progress is displayed in real time: sent / opened / completed / skipped.
- The user can manually pause or cancel the campaign at any time.
- After completion, a summary report is available with completion rate, time to
  first response, and drop-off by question.
- Parallel-thread and per-campaign contact limits are stored in the database and
  enforced at runtime.
- A recipient cannot be contacted more than once within the same campaign.
  Re-running a campaign for the same contacts requires creating a new campaign.

### 5.9 Client Metrics and ELK Integration

The platform collects operational and business metrics and sends them to the ELK
stack (Elasticsearch + Logstash + Kibana) for monitoring, dashboards, and alerts.
Metrics are collected through structured backend event logging and then
transported by a Logstash agent.

#### 5.9.1 User and Activity Metrics

| Metric | Description |
|---|---|
| User sign-ins | Every successful sign-in (method, time, IP, user_id). |
| Active users (DAU/WAU/MAU) | Unique users who performed at least one action during the day/week/month. |
| Registrations | New accounts broken down by method (email, Gmail OAuth) and source. |
| Plan changes | Upgrades and downgrades between plans with timestamps. |

#### 5.9.2 Chat and Session Metrics

| Metric | Description |
|---|---|
| Total chats in the system | Total number of chats created, both active and archived. |
| Chat activity | Number of chats with at least one session during the selected period. |
| Most active chats | Chats with the highest number of sessions during the period. |
| Most active customers | Platform users with the highest number of opened or completed sessions. |
| Opened sessions | Number of sessions started by end clients: open / completed / abandoned. |
| Completion rate | Share of sessions that successfully completed prompt-based AI data collection. |
| Drop-off by question | The question (field) where clients most often end the conversation. |
| Average completion time | Median and average time from opening a session to completion. |
| Missing fields | Fields most often left incomplete, grouped by criticality. |

#### 5.9.3 Campaign Metrics

| Metric | Description |
|---|---|
| Campaigns started / completed | Number of campaigns by status during the period. |
| Campaign reach | Invitations sent / sessions opened / sessions completed. |
| Time to first response | Median time between sending an invitation and the client's first message. |
| Parallel load | Peak and average number of simultaneous campaign sessions. |

#### 5.9.4 System and Operational Metrics

| Metric | Description |
|---|---|
| AI latency | LLM provider response time; p50/p95/p99. |
| API errors | HTTP 4xx/5xx by endpoint and type. |
| SMS/email delivery | Delivered successfully / error / pending by provider. |
| Quota usage | User message consumption relative to the plan limit. |
| Webhook delivery | Successful calls / errors / retries for each webhook. |

#### 5.9.5 Metrics Collection Architecture

- The backend (.NET Core) emits structured JSON events for every action: sign-in,
  chat creation, session opening, completion, errors, and so on.
- The Logstash agent collects events from stdout/file logs and sends them to an
  Elasticsearch index.
- Each event contains required fields: `event_type`, `timestamp`, `user_id` (when
  applicable), `chat_id` (when applicable), `environment`, and `version`.
- Kibana is used to visualize dashboards and configure alerts.
- PII (names, phone numbers, and end-client email addresses) is not sent in metrics;
  only anonymous session identifiers are included.
- Logstash configuration (host, port, index) is stored in the database and read
  by the application at runtime.

## 6. User Stories

### 6.1 Authentication

- **US-001 — Registration**: As a new user, I want to create an account using
  email and password (with address confirmation) or a Google account so that I
  can access the platform.
- **US-002 — Sign-in**: As a registered user, I want to sign in using email and
  password or Gmail with one click so that I can manage my chats securely.

### 6.2 Chat Configuration

- **US-003 — Create a chat**: As a user, I want to create a new chat and specify
  its name and a system prompt with `Dialog instructions` and `Extraction rules`
  so the AI knows how to conduct the conversation and which business JSON to collect.
- **US-004 — Configure extraction rules**: As a user, I want to describe in the
  prompt which data must be collected and how the result must be structured.
- **US-005 — Conditional logic**: Superseded by FB-028; conditional branching is
  outside the supported MVP scope.
- **US-006 — Configure the link**: As a user, I want to select the link type and
  protect it with a password when needed.
- **US-007 — Completion actions**: As a user, I want to configure an email, SMS,
  or webhook action when the chat is completed.
- **US-008 — Send the link**: As a user, I want to send the link to a client by
  email or SMS using a configurable template.

### 6.3 End-Client Experience

- **US-009 — Open a chat by link**: As a client, I want to open the link in a
  browser without registering.
- **US-010 — Enter a password**: As a client, I want to enter a password before
  accessing the chat when one is configured.
- **US-011 — Complete the chat**: As a client, I want the AI to ask questions,
  validate my answers, and notify me when the process is completed successfully.
- **US-012 — Attach documents**: As a client, I want to upload documents or
  photos during the chat.

### 6.4 Monitoring and Management

- **US-013 — View chat in real time**: As a user, I want to see all client
  messages in real time.
- **US-014 — Pause the bot and take over manually**: As a user, I want to press
  “Pause bot” and write to the client directly.
- **US-015 — Resume the bot**: As a user, I want to resume the AI after manual
  intervention.
- **US-016 — Block a session**: As a user, I want to block a specific session
  when the client violates the rules.

### 6.5 Analytics and Dashboard

- **US-017 — Completion metrics**: As a user, I want to see the percentage of
  completed chats, average completion time, and drop-off points.
- **US-018 — Session details**: As a user, I want to open a session and see its
  transcript and collected data.
- **US-019 — Export data**: As a user, I want to download session data in JSON
  or CSV format.

### 6.6 Plans and Billing

- **US-020 — Select a plan**: As a user, I want to select a plan appropriate for
  my message volume.
- **US-021 — View usage**: As a user, I want to see message usage and the plan limit.
- **US-022 — Reach the limit**: As a user, I want to receive a notification when
  I approach the plan limit.

## 7. Non-Functional Requirements

| Category | Requirement |
|---|---|
| Observability | API response time, error rate, AI latency, message-delivery success, and chat completion rate must be collected. |
| Data retention | Chat transcripts and attachments are retained throughout the lifetime of the account. |
| Scalability | The architecture supports simultaneous sessions without performance degradation. Specific SLA targets are post-MVP. |
| Security | All data in transit is encrypted (TLS 1.2+). Passwords are hashed using the standard ASP.NET Core Identity mechanism. API keys and secrets are not stored in source code and are supplied through the agreed secrets/environment-variable mechanism. |
| Compliance | Data processing complies with CCPA. PII is stored only for legitimate business purposes. A manual compliance review is required before launch. |
| Browser support | The chat web application works in iOS Safari, Android Chrome, and desktop Chrome/Firefox/Edge. |
| Availability | The MVP has no formal SLA. Uptime metrics are collected and reviewed manually. |

## 8. Plans (MVP)

| Feature | Free | Pro | Business |
|---|---:|---:|---:|
| Monthly price | $0 | Paid | Paid |
| Messages per month | 250 | 3000 | 25000 |
| SMS sending | No | Yes | Yes |
| Webhook / export | No | Yes | Yes |
| Active chats | 3 | 10 | 50 |
| Chat-link sends per month | 10 | 50 | Unlimited |
| Chat history | Yes | Yes | Yes |
| File attachments | No | Yes | Yes |
| Campaigns (maximum contacts) | 5 | 300 | 1500 |
| Maximum parallel campaign threads | 1 | 5 | 20 |

- Specific prices for paid plans are a commercial decision outside the scope of
  this document.
- The message limit applies to incoming and outgoing SMS messages.
- Plan quotas are stored in the database and can be configured without a code
  deployment when the change does not require a new schema.

## 9. Configurable System Limits

The following limits are stored in the database rather than in code or file-based
configuration so they can be changed without a deployment:

- Maximum number of active chats per user by plan.
- Maximum attachment size (MB).
- Maximum number of messages in one session.
- Message quota by plan.
- Maximum number of repeated requests after a validation error before marking
  the session as problematic.

## 10. Outside the MVP Scope

| Feature | Rationale / Target release |
|---|---|
| Multi-user / team accounts | Post-MVP — single-user accounts are sufficient for the initial segment. |
| Google Calendar integration | Post-MVP — required for the service-appointment vertical. |
| AI scoring and answer ranking | Post-MVP — the custom-logic framework is deferred. |
| Request deduplication | Post-MVP — low demand in the initial verticals. |
| Typing-speed analytics | Post-MVP — low business priority. |
| Formal SLA / uptime guarantee | Post-MVP — manual monitoring is sufficient at launch. |
| Direct billing / invoicing | Post-MVP — the subscription model covers the MVP. |
| Native mobile application (iOS/Android) | Post-MVP — the web application covers MVP use cases. |

## 11. Assumptions and Dependencies

- Twilio is the launch SMS provider. All SMS logic is abstracted behind an
  interface so the provider can be replaced in the future.
- The AI engine uses LiteLLM, with the model selected in application configuration.
- The MVP payment provider is Stripe. Portal's billing model stores `ProviderKey`,
  normalized statuses, and audit/idempotency records, but a generic payment-gateway
  abstraction is not introduced until there is a second real provider. Stripe is
  connected as a concrete module with feature flags/provider settings; Stripe-specific
  Checkout/webhook flow details are documented in the
  [Stripe integration reference](StripeDoc.md).
- All end clients are assumed to be individuals (B2C) within the MVP. B2B scenarios
  are outside the scope.
- CCPA compliance is mandatory. HIPAA compliance is deferred until legal review.

## 12. Glossary

| Term | Definition |
|---|---|
| Platform user | A registered ChatBy.Link customer who creates and manages chats. |
| End client | An individual who received a link and completed the conversation. Not a registered user. |
| Chat | A configured AI data-collection experience with a unique URL. |
| Session | One instance of an end client's interaction with a chat link. |
| Required field | Historical advanced term; the strict required-field builder was removed from the MVP in FB-028. |
| System prompt | Free-form text supplied by the platform user, with `Dialog instructions` and `Extraction rules` that define conversation behavior and business JSON. |
| Completion rate | Share of opened sessions that successfully completed prompt-based AI data collection. |
| Hybrid mode | A session in which the platform user paused the bot and communicates with the client directly. |
| Conditional logic | Historical advanced term; conditional branching was removed from the MVP in FB-028. |
| Webhook | An HTTP POST request sent to the user's URL when a chat is completed. |

— End of document —
