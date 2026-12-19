# ChatBy.Link API test cases

**Product:** ChatBy.Link Management API 1.0.0 (OpenAPI 3.0.1)
**Site under test:** `https://platform-test.chatby.link` (test)
**Swagger:** `https://platform-test.chatby.link/swagger/index.html` (sign-in required)
**Collection:** `postman/collections/chatby-link-api` (38 requests, all 17 API operations)
**Environment:** `postman/environments/chatby-link-test.environment.yaml` (ChatBy.Link Test)

## How to read the tables

- **Action** is the exact step. **Data** is the value to use.
- **Expected result** is filled in only on steps that check something. `—` means there is nothing to check.
- Expected results follow the API definition. Where the test site behaved differently on December 4, 2026, the defect number is under the case.
- The cases that use a template or link run in order: TC-05 creates the ids that later cases use.

## Summary

| Case | What it covers | Collection requests |
|---|---|---|
| TC-01 | Create an API key for the account | — |
| TC-02 | Download the Swagger definition | — |
| TC-03 | Create the API collection from the Swagger file | — |
| TC-04 | Set up the environment and authorization | — |
| TC-05 | Chat templates: create, list, get, update | 1–4 |
| TC-06 | Chat templates: required fields | 5–6 |
| TC-07 | Chat links: create, list, get, update, deactivate, activate, regenerate | 7–13 |
| TC-08 | Chat links: required fields | 14–15 |
| TC-09 | Chat links: an empty update keeps the password and open limit | manual |
| TC-10 | Create responses return an `https` address | manual |
| TC-11 | Chat sessions: list, get, messages, structured data | 16–19 |
| TC-12 | Requests without an API key are refused | 20–36 |
| TC-13 | Cleanup | 37–38 |
| TC-14 | Run the whole collection | 1–38 |

---

## Setup

### TC-01: Create an API key for the account

| Action | Data | Expected result |
|---|---|---|
| In a browser, open the API Access page | `https://platform-test.chatby.link/ApiAccess` | The **Sign In** page shows if you are signed out |
| Fill in **Email** and **Password**, then click **Login** (or click **Sign in with Google**) | Your own test account | The **API Access** page shows |
| Type a name in **Key name** | `QA API tests` | — |
| Click **Create key** | — | A new key is shown, starting `cbl_sk_v1.` |
| Copy the whole key straight away | — | — |

Do not paste the key into a document, chat message or screenshot. The key list afterwards shows only the start of each key.

### TC-02: Download the Swagger definition

| Action | Data | Expected result |
|---|---|---|
| While signed in, open the definition file | `https://platform-test.chatby.link/swagger/v1/swagger.json` | The JSON text shows |
| Press **Ctrl+S** and save the file | File name `swagger.json` | — |

A copy is saved in this project as `postman/specs/chatby-link/openapi.json`.

### TC-03: Create the API collection from the Swagger file

| Action | Data | Expected result |
|---|---|---|
| In Postman, open your workspace and click **Import** | — | The import window opens |
| Select the definition file (or drag it into Postman) | `swagger.json` from TC-02 | — |
| Choose to import it as a **Postman Collection** | — | — |
| Click **Import** | — | The collection **ChatBy.Link Management API** appears in the sidebar, with requests for the API's 17 operations |

The submitted collection, `chatby-link-api`, was built from this definition. Checks, extra negative requests and cleanup requests were added, for 38 requests.

### TC-04: Set up the environment and authorization

| Action | Data | Expected result |
|---|---|---|
| Create a new environment (**Environments**, then the add icon) and name it | `ChatBy.Link Test` | — |
| Add a variable for the site address | `baseUrl` = `https://platform-test.chatby.link` | — |
| Add a variable for the key and click **Secure** next to it | `apiKey` = the key from TC-01, with no quotes or spaces | The value is hidden |
| Add these variables and leave them empty | `templateId`, `linkId`, `sessionId`, `createdTemplateId`, `createdLinkId` | — |
| Select the environment in the environment selector at the top right | `ChatBy.Link Test` | — |
| Click the collection name and open **Variables** | `baseUrl` = `https://platform-test.chatby.link`, `page` = `1`, `pageSize` = `20` | — |
| On the collection, open **Authorization** and set **Auth Type** | `Bearer Token` | — |
| Fill in **Token** and press **Ctrl+S** | `{{apiKey}}` | **Token** shows `{{apiKey}}`, not the key itself |

---

## Test cases

For each request below, open it in the collection and click **Send**. Check the status next to the response, and the response body.

### TC-05: Chat templates: create, list, get, update

**Priority:** High

| Action | Data | Expected result |
|---|---|---|
| Send **ChatTemplates > Create chat template** (`POST /api/v1/chat-templates`) | `title`: `QA Postman template {{$timestamp}}`; `dialogInitiator`: `Client`; `systemPrompt`: `You are a test assistant created by an automated Postman QA run.`; `completionMessage`: `Thank you, the test conversation is complete.` | 200; the body has an `id`. It is saved as `createdTemplateId` |
| Send **ChatTemplates > List chat templates** (`GET /api/v1/chat-templates`) | `Page` = `1`, `PageSize` = `20` | 200; a paged list of templates |
| Send **ChatTemplates > Get chat template** (`GET /api/v1/chat-templates/{templateId}`) | `templateId` = `{{createdTemplateId}}` | 200 |
| Send **ChatTemplates > Update chat template** (`PUT /api/v1/chat-templates/{templateId}`) | Same body as the create step, with `title`: `QA Postman template (updated)` | 200 |

**Known result (December 4):** create returns 201 (DEF-002).

### TC-06: Chat templates: required fields

**Priority:** Medium

| Action | Data | Expected result |
|---|---|---|
| Send **ChatTemplates > Create chat template without required fields** | Body `{}` | 400; `code` is `validation_failed`. No template is created |
| Send **ChatTemplates > Update chat template without required fields** | `templateId` = `{{createdTemplateId}}`; body `{}` | 400; `code` is `validation_failed` |

**Known result (December 4):** both return 400 with no `code` field (DEF-003).

### TC-07: Chat links: create, list, get, update, deactivate, activate, regenerate

**Priority:** High
**Needs:** `createdTemplateId` from TC-05.

| Action | Data | Expected result |
|---|---|---|
| Send **ChatLinks > Create chat link** (`POST /api/v1/chat-templates/{templateId}/links`) | `identifierType`: `Random`; `usageMode`: `Reusable`; `displayName`: `QA Postman link`; `passwordProtected`: `false` | 200; the body has an `id`. It is saved as `createdLinkId` |
| Send **ChatLinks > List chat links** | `Page` = `1`, `PageSize` = `20` | 200 |
| Send **ChatLinks > Get chat link** | `linkId` = `{{createdLinkId}}` | 200 |
| Send **ChatLinks > Update chat link** (`PUT .../links/{linkId}`) | `usageMode`: `Reusable`; `displayName`: `QA Postman link (updated)`; `passwordProtected`: `false` | 200 |
| Send **ChatLinks > Deactivate chat link** (`POST .../links/{linkId}/deactivate`) | No body | 200 |
| Send **ChatLinks > Activate chat link** (`POST .../links/{linkId}/activate`) | No body | 200 |
| Send **ChatLinks > Regenerate chat link** (`POST .../links/{linkId}/regenerate`) | No body | 200 |

**Known result (December 4):** create returns 201 (DEF-002).

### TC-08: Chat links: required fields

**Priority:** High
**Needs:** `createdTemplateId` and `createdLinkId` from TC-05 and TC-07.

| Action | Data | Expected result |
|---|---|---|
| Send **ChatLinks > Create chat link without required fields** | Body `{}` | 400; `code` is `validation_failed`. No link is created |
| Send **ChatLinks > Update chat link without required fields** | Body `{}` | 400; `code` is `validation_failed` |

**Known result (December 4):** create returns 201 and update returns 200 (DEF-004). The collection deletes the wrongly created link.

### TC-09: Chat links: an empty update keeps the password and open limit

**Priority:** High
**Needs:** `createdTemplateId` from TC-05. Manual case. It works on copies of requests, with their scripts removed, so the saved ids are not replaced.

| Action | Data | Expected result |
|---|---|---|
| Duplicate **ChatLinks > Create chat link**, delete the text on its **Scripts** tab, change the body and click **Send** | `identifierType`: `Random`; `usageMode`: `Reusable`; `displayName`: `QA evidence protected link`; `openLimit`: `5`; `passwordProtected`: `true`; `password`: `Qa!1234567890abcdef` | The link is created; note its `id` |
| Duplicate **ChatLinks > Get chat link**, set the path variable and click **Send** | `linkId` = the `id` just noted | `passwordProtected` is `true`; `openLimit` is `5` |
| Duplicate **ChatLinks > Update chat link**, delete its scripts, set the path variable and body, and click **Send** | `linkId` = the same `id`; body `{}` | 400; `code` is `validation_failed` |
| Click **Send** on the copy of **Get chat link** again | — | `passwordProtected` is still `true`; `openLimit` is still `5` |
| Duplicate **Cleanup > Delete created chat link**, delete its scripts, set the path variable and click **Send** | `linkId` = the same `id` | — |
| Delete the duplicated requests from the collection | — | — |

**Known result (December 3):** the empty update returns 200 and removes the password and the limit (DEF-004).

### TC-10: Create responses return an `https` address

**Priority:** Medium
Manual case.

| Action | Data | Expected result |
|---|---|---|
| Duplicate **ChatTemplates > Create chat template**, delete the text on its **Scripts** tab so the saved ids are not replaced, and click **Send** | Same body as in TC-05 | The template is created; note its `id` |
| Open the response **Headers** tab and read `Location` | — | The address starts with `https://` |
| Duplicate **Cleanup > Delete created chat template**, delete its scripts, set the path variable and click **Send** | `templateId` = the `id` just noted | — |
| Delete the duplicated requests from the collection | — | — |

**Known result (December 3):** `Location` starts with `http://` (DEF-005).

### TC-11: Chat sessions: list, get, messages, structured data

**Priority:** Medium
**Needs:** at least one chat session on the account. Without one, the last three requests are skipped.

| Action | Data | Expected result |
|---|---|---|
| Send **ChatSessions > List chat sessions** (`GET /api/v1/chat-sessions`) | `Page` = `1`, `PageSize` = `20` | 200. The first session's `id` is saved as `sessionId` if that variable is empty |
| Send **ChatSessions > Get chat session** | `sessionId` = `{{sessionId}}` (on December 4: `1e5b5c89-7a42-4690-8d2b-1f4f124d920a`) | 200 |
| Send **ChatSessions > List session messages** | Same `sessionId`; `Page` = `1`, `PageSize` = `20` | 200 |
| Send **ChatSessions > Get session structured data** | Same `sessionId` | 200 |

### TC-12: Requests without an API key are refused

**Priority:** High
These requests are set to **No Auth**. `{zero}` means `00000000-0000-0000-0000-000000000000`.

| Action | Data | Expected result |
|---|---|---|
| Send **Negative checks > Missing API key is rejected** | `GET /api/v1/chat-templates` | 401; `code` is `unauthorized`. The same applies to every row below |
| Send **Create chat template without key** | `POST /api/v1/chat-templates`; `title`: `QA no-key check`; `dialogInitiator`: `Client`; `systemPrompt`: `QA no-key check.` | — |
| Send **Get chat template without key** | `GET /api/v1/chat-templates/{zero}` | — |
| Send **Update chat template without key** | `PUT /api/v1/chat-templates/{zero}` | — |
| Send **Delete chat template without key** | `DELETE /api/v1/chat-templates/{zero}` | — |
| Send **List chat links without key** | `GET /api/v1/chat-templates/{zero}/links` | — |
| Send **Create chat link without key** | `POST /api/v1/chat-templates/{zero}/links`; `identifierType`: `Random`; `usageMode`: `Reusable` | — |
| Send **Get chat link without key** | `GET /api/v1/chat-templates/{zero}/links/{zero}` | — |
| Send **Update chat link without key** | `PUT /api/v1/chat-templates/{zero}/links/{zero}` | — |
| Send **Delete chat link without key** | `DELETE /api/v1/chat-templates/{zero}/links/{zero}` | — |
| Send **Activate chat link without key** | `POST /api/v1/chat-templates/{zero}/links/{zero}/activate` | — |
| Send **Deactivate chat link without key** | `POST /api/v1/chat-templates/{zero}/links/{zero}/deactivate` | — |
| Send **Regenerate chat link without key** | `POST /api/v1/chat-templates/{zero}/links/{zero}/regenerate` | — |
| Send **List chat sessions without key** | `GET /api/v1/chat-sessions` | — |
| Send **Get chat session without key** | `GET /api/v1/chat-sessions/{zero}` | — |
| Send **List session messages without key** | `GET /api/v1/chat-sessions/{zero}/messages` | — |
| Send **Get session structured data without key** | `GET /api/v1/chat-sessions/{zero}/structured-data` | — |

**Known result (December 4):** all 17 return 401, but `code` is `api_key_invalid` (DEF-001).

### TC-13: Cleanup

**Priority:** High
**Needs:** the ids from TC-05 and TC-07.

| Action | Data | Expected result |
|---|---|---|
| Send **Cleanup > Delete created chat link** | `{{createdTemplateId}}`, `{{createdLinkId}}` | 200 |
| Send **Cleanup > Delete created chat template** | `{{createdTemplateId}}` | 200 |

**Known result (December 4):** both return 204 (DEF-002).

---

## Run everything

### TC-14: Run the whole collection

This creates test data on the test site and deletes it at the end.

**In Postman**

| Action | Data | Expected result |
|---|---|---|
| In the sidebar, open **Collections**, select the collection and click **Run** | `chatby-link-api` | The run settings open |
| Select the environment at the top right | `ChatBy.Link Test`, with `apiKey` filled in | — |
| Under **Run type**, select **Functional**, then **Local** | — | — |
| Click **Start run** | — | The requests run in order and every check passes |

**From PowerShell**

| Action | Data | Expected result |
|---|---|---|
| Open the environment file and put the key between the quotes after `apiKey`'s `value:` | `postman/environments/chatby-link-test.environment.yaml` | — |
| In PowerShell, go to the project folder | `Set-Location "D:\AI -QA\assignments\assignment12_3-chatby-api"` | — |
| Run the collection | `postman collection run "postman\collections\chatby-link-api" -e "postman\environments\chatby-link-test.environment.yaml"` | Every check passes |

Keep the key saved during testing. Take it out of the environment file (`value: ''`) only when testing is finished and the folder is to be shared or handed in.

**Known result (December 4):** 119 checks, 90 passed and 29 failed, from DEF-001 to DEF-004.

---

## Notes and limits

- The API requests and their results were run against the test site with Postman CLI and in Seven. The manual cases TC-09 and TC-10 are written from the defect evidence; they have not been repeated by hand in the Postman screens.
- Postman screen steps were not clicked through for this document. Labels for importing, environments and running come from Postman's documentation; check the ones for authorization, variables, duplicating a request and its scripts on your screen.
- The sign-in, **Key name** and **Create key** labels in TC-01 were seen on the test site on December 3 and 4. Creating a key was not repeated for this document.
