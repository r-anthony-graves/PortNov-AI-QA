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
│       └── chatby-link/    Postman workspace for the ChatBy.Link Management API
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

## Secrets

API keys never go in Git. Local files that hold them (`.env`, `local.postman_environment.json`) are ignored. Copy `.env.example` to `.env` to create your own.
