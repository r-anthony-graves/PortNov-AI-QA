# ChatBy.Link API test results

Source: `results/swagger-json-full-2.log`, December 3, 2026, `https://platform-test.chatby.link`.

| # | Test | Data | Expectation | Outcome | Result |
|---|---|---|---|---|---|
| 1 | List chat templates | Page 1, page size 20 | 200, paged list | 200 | Pass |
| 2 | Create chat template | Title, initiator "Client", system prompt, completion message | 200, new id | 201 | Fail (DEF-002) |
| 3 | Get chat template | Template made by this run | 200 | 200 | Pass |
| 4 | Update chat template | Template made by this run; new title | 200 | 200 | Pass |
| 5 | Create chat template without required fields | Body `{}` | 400, `validation_failed` | 400, no `code` | Fail (DEF-003) |
| 6 | Update chat template without required fields | Template made by this run; body `{}` | 400, `validation_failed` | 400, no `code` | Fail (DEF-003) |
| 7 | Create chat link | Random identifier, reusable, no password | 200, new id | 201 | Fail (DEF-002) |
| 8 | List chat links | Template made by this run; page 1, size 20 | 200 | 200 | Pass |
| 9 | Get chat link | Template and link made by this run | 200 | 200 | Pass |
| 10 | Update chat link | Template and link made by this run; reusable, new name, no password | 200 | 200 | Pass |
| 11 | Deactivate chat link | Template and link made by this run | 200 | 200 | Pass |
| 12 | Activate chat link | Template and link made by this run | 200 | 200 | Pass |
| 13 | Regenerate chat link | Template and link made by this run | 200 | 200 | Pass |
| 14 | Create chat link without required fields | Template made by this run; body `{}` | 400, `validation_failed` | 201, link created | Fail (DEF-004) |
| 15 | Update chat link without required fields | Template and link made by this run; body `{}` | 400, `validation_failed` | 200, accepted | Fail (DEF-004) |
| 16 | List chat sessions | Page 1, page size 20 | 200 | 200 | Pass |
| 17 | Get chat session | Existing session from the list | 200 | 200 | Pass |
| 18 | List session messages | Existing session; page 1, size 20 | 200 | 200 | Pass |
| 19 | Get session structured data | Existing session | 200 | 200 | Pass |
| 20 | Missing API key is rejected | No API key; list templates | 401, `unauthorized` | 401, `api_key_invalid` | Fail (DEF-001) |
| 21 | Create chat template without key | No API key | 401, `unauthorized` | 401, `api_key_invalid` | Fail (DEF-001) |
| 22 | Get chat template without key | No API key; all-zero id | 401, `unauthorized` | 401, `api_key_invalid` | Fail (DEF-001) |
| 23 | Update chat template without key | No API key; all-zero id | 401, `unauthorized` | 401, `api_key_invalid` | Fail (DEF-001) |
| 24 | Delete chat template without key | No API key; all-zero id | 401, `unauthorized` | 401, `api_key_invalid` | Fail (DEF-001) |
| 25 | List chat links without key | No API key; all-zero id | 401, `unauthorized` | 401, `api_key_invalid` | Fail (DEF-001) |
| 26 | Create chat link without key | No API key; all-zero id | 401, `unauthorized` | 401, `api_key_invalid` | Fail (DEF-001) |
| 27 | Get chat link without key | No API key; all-zero id | 401, `unauthorized` | 401, `api_key_invalid` | Fail (DEF-001) |
| 28 | Update chat link without key | No API key; all-zero id | 401, `unauthorized` | 401, `api_key_invalid` | Fail (DEF-001) |
| 29 | Delete chat link without key | No API key; all-zero id | 401, `unauthorized` | 401, `api_key_invalid` | Fail (DEF-001) |
| 30 | Activate chat link without key | No API key; all-zero id | 401, `unauthorized` | 401, `api_key_invalid` | Fail (DEF-001) |
| 31 | Deactivate chat link without key | No API key; all-zero id | 401, `unauthorized` | 401, `api_key_invalid` | Fail (DEF-001) |
| 32 | Regenerate chat link without key | No API key; all-zero id | 401, `unauthorized` | 401, `api_key_invalid` | Fail (DEF-001) |
| 33 | List chat sessions without key | No API key | 401, `unauthorized` | 401, `api_key_invalid` | Fail (DEF-001) |
| 34 | Get chat session without key | No API key; all-zero id | 401, `unauthorized` | 401, `api_key_invalid` | Fail (DEF-001) |
| 35 | List session messages without key | No API key; all-zero id | 401, `unauthorized` | 401, `api_key_invalid` | Fail (DEF-001) |
| 36 | Get session structured data without key | No API key; all-zero id | 401, `unauthorized` | 401, `api_key_invalid` | Fail (DEF-001) |
| 37 | Delete created chat link | Template and link made by this run | 200 | 204 | Fail (DEF-002) |
| 38 | Delete created chat template | Template made by this run | 200 | 204 | Fail (DEF-002) |
