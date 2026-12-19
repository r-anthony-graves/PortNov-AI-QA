# AGENTS.md: ChatBy.Link API testing

Instructions for an AI agent working in this folder.

## Goal

Test the ChatBy.Link Management API with a Postman collection built from its Swagger definition, using the account's own API key.

- Site under test: `https://platform-test.chatby.link` (test only)
- Swagger: `https://platform-test.chatby.link/swagger/index.html` (the user signs in; never enter their password)
- Definition file: `https://platform-test.chatby.link/swagger/v1/swagger.json`, saved as `postman/specs/chatby-link/openapi.json`
- API key: created by the user at `https://platform-test.chatby.link/ApiAccess`

## Rules for writing test cases

1. **Exact steps in the app.** Name the page, folder, request and button as they appear. One action per row.
2. **Specific test data.** Give the real value to type or send, such as `title`: `QA no-key check`. Do not write "a valid value". The API key is the one exception: never write it.
3. **Expected results only where needed.** Fill in **Expected result** only on steps that check something. Use `—` otherwise.

Use the table layout `| Action | Data | Expected result |`. Expected results follow the API definition. When the site behaves differently, note the defect number under the case; do not change the expected result to match the site.

The test cases are in `test-cases.md`.

## Folder layout

| Path | Contents |
|---|---|
| `postman/specs/chatby-link/openapi.json` | The API definition (17 operations) |
| `postman/collections/chatby-link-api/` | The collection: 38 requests, including negative checks and cleanup |
| `postman/environments/chatby-link-test.environment.yaml` | Environment **ChatBy.Link Test** |
| `.postman/resources.yaml` | Link to the Postman cloud workspace |
| `test-cases.md` | Step-by-step test cases |
| `defects/` | One file per defect, `DEF-00N-short-name.md` |
| `results/` | Run logs and result tables |
| `scripts/capture-evidence.ps1` | Collects evidence for DEF-003 and DEF-004 |
| `archive/` | An older collection; do not run or edit it |

## Building and changing the collection

- Build requests from the definition file. Cover every operation.
- A request that creates something must run before any request that uses its id. Create saves `createdTemplateId` and `createdLinkId`.
- Update and delete only the ids this run created. Skip the request when the id is empty.
- Delete everything the run creates, including anything created by a request that should have been refused.
- Authorization on the collection is **Bearer Token** with `{{apiKey}}`. Requests under "without key" use **No Auth**.
- After a change, check the files:

```powershell
postman collection lint "postman\collections\chatby-link-api"
```

## Running

Ask the user before a run against the site: it creates and deletes test data.

From this folder, with the key already in the environment file:

```powershell
postman collection run "postman\collections\chatby-link-api" -e "postman\environments\chatby-link-test.environment.yaml"
```

To run the cloud copy, pass the key on the command line (the cloud environment did not supply it to the command line on December 4, 2026):

```powershell
$k = (Select-String -List -LiteralPath "postman\environments\chatby-link-test.environment.yaml" -Pattern "value: '(cbl_[^']+)'").Matches[0].Groups[1].Value
```

```powershell
postman collection run 58968112-94f69d78-5232-4664-a344-5c9b22e2e17a -e 58968112-c1ef9c8f-efb3-4d0b-bfc2-9c6d7fe32d37 --env-var "apiKey=$k"
```

```powershell
Remove-Variable k
```

Running the cloud copy uploads the run record to Postman Cloud.

Last result (December 4, 2026): 119 checks, 90 passed, 29 failed. All failures belong to DEF-001 to DEF-004.

## API key safety

- The key goes only in `apiKey` in the environment, as a secret value. Never write it anywhere else: not in the collection, test cases, defects, results, scripts or chat.
- The collection's token field must read `{{apiKey}}`. Never paste a key, or a line from the environment file, into it.
- **Do not delete or blank the key during testing**, in the environment file or in the cloud environment. A run, a cleanup step, a fix or a push must leave `apiKey` as it is.
- Set `apiKey` back to `value: ''` only when the user says testing is finished and the folder is to be shared or handed in.
- `postman workspace push` from this folder uploads the environment file, including a saved key. Tell the user first. Do not push with the key blanked: that empties the cloud environment's `apiKey`. To change only the cloud collection, push a copy that maps the collection alone. Do not use `--push-strategy force-sync`.

## Defects

Each file has: a field table, **Summary**, **Steps to reproduce**, **Expected result**, **Actual result**, **Evidence**, **Impact**, **Suggested fix**, **Notes and limits**. Write only what a run showed, and name the result file that shows it.
