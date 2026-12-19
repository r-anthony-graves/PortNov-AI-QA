# AI-QA Project

A comprehensive AI Quality Assurance project containing test automation frameworks, API testing collections, and documentation.

## Project Structure

```
ai-qa/
├── README.md                    # This file
├── generated/                   # Generated artifacts (license tests, reports)
│   └── license_plate_tests.zip
├── bbd-assignment/              # Python Playwright BDD test framework
│   ├── bdd/
│   │   ├── features/           # Gherkin feature files
│   │   └── steps/              # Step definitions
│   ├── config.py               # Configuration
│   ├── conftest.py            # Pytest fixtures
│   ├── pytest.ini              # Pytest settings
│   ├── requirements.txt       # Python dependencies
│   ├── record.py              # Playwright recorder script
│   ├── run_bdd.bat            # Windows batch runner
│   ├── setup.bat              # Setup script
│   └── tests/
│       ├── test_bdd.py
│       ├── test_login_chatby.py
│       ├── test_quote_form.py
│       └── recorded_test.py
├── course-materials/            # Course reference materials
│   ├── Session1-AI-in-QA/
│   └── Week4/
│       └── chatby-link-api.postman_collection.json
├── assignments/                 # Individual assignment folders
│   └── assignment12_3-chatby-api/
│       ├── AGENTS.md
│       ├── test-cases.md
│       ├── defects/
│       │   └── DEF-*.md
│       └── jira/
│           └── xray_tests_FA-02-to-FA-06.csv
├── xray-imports/                # Xray test execution exports
├── ai_qa_docs/                  # Additional documentation
└── test_not_sample.py          # Stray test file (to be reviewed)
```

## Quick Start

### BDD Tests
```bash
cd bbd-assignment
pip install -r requirements.txt
python run_bdd.bat
```

### API Tests
Use the Postman collection in `course-materials/Week4/chatby-link-api.postman_collection.json`

## License
MIT
