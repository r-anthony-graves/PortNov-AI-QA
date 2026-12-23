# AI-QA

QA automation and test documentation for the ChatBy.Link course project, in one repository.

## Layout

```text
.
├── docs/
│   ├── product/            BRD, feature backlog, coverage matrix, specs/
│   ├── test-plans/         test plans
│   ├── test-cases/         manual and API test cases
│   ├── defects/            defect reports
│   ├── evidence/           run logs and results
│   ├── course/             course sessions, week 4 material
│   └── ui-framework.md     how the UI test framework works
├── src/ai_qa/              shared code (settings; page objects go here)
├── tests/
│   ├── conftest.py         browser, context and page fixtures
│   ├── ui/                 Playwright + pytest (BDD scenarios in ui/bdd/)
│   └── api/
│       ├── chatby-link/    Postman workspace for the ChatBy.Link Management API
│       ├── image-ai/       pytest tests for the image and speech AI API
│       └── license-plate/  data/ (photos), postman/, postman-cloud/,
│                           hoppscotch/, playwright-js/
├── test-management/xray/   Xray and Jira import files
├── scripts/                setup.bat, run_bdd.bat, record.py, capture-evidence.ps1
├── AGENTS.md               rules for AI assistants working in this repo
├── pytest.ini  requirements.txt  .env.example
└── LICENSE
```

## Run the UI tests

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m playwright install
Copy-Item .env.example .env
.\.venv\Scripts\python.exe -m pytest
```

`scripts\setup.bat` does the same in one step. See [docs/ui-framework.md](docs/ui-framework.md) for markers, settings and reports.

## Run the API tests

- **ChatBy.Link API:** open `tests/api/chatby-link/` in Postman or run it with the Postman CLI. Test cases are in `docs/test-cases/chatby-link-api.md`, defects in `docs/defects/`, evidence in `docs/evidence/chatby-link-api/`, and `scripts/capture-evidence.ps1` regenerates it.
- **BDD scenarios for the API test cases in Jira:** `.\.venv\Scripts\python.exe -m pytest tests/ui/test_image_ai_api.py tests/ui/test_license_plate_api.py tests/ui/test_chatby_api.py`. The feature files are in `tests/ui/bdd/features/` and each `@TEST_AIQO26-…` tag is the Jira test number. `@to_confirm` scenarios are expected to fail until the expected result is confirmed; the run fails when one starts passing, so the tag can be removed. ChatBy.Link scenarios need `CHATBY_API_KEY` in `.env`.
- **Image and speech AI:** set `IMAGE_AI_API_KEY` in `.env`, then run `.\.venv\Scripts\python.exe -m pytest tests/api/image-ai`. Tests that need the key are skipped without it. The face tests also need `person.jpg` and `other-person.jpg` in `tests/data/image_ai_faces/`, which Git ignores.
- **License plate:** each folder under `tests/api/license-plate/` runs the same checks in a different tool. The photos are in `data/`. The Postman and Playwright folders each have a `set-key-and-run.ps1` that asks for your API key without echoing it.

## Secrets

API keys never go in Git. Local files that hold them (`.env`, `local.postman_environment.json`, the generated Hoppscotch environment) are ignored. Copy `.env.example` to `.env` to create your own.
