# Local Setup (macOS + Homebrew)

This guide covers local setup using Python 3.14 and Poetry, plus recommended testing and VS Code configuration.

## Prerequisites

- macOS with Homebrew
- Git

## Install Python 3.14

```bash
brew install python@3.14
/opt/homebrew/opt/python@3.14/bin/python3.14 --version
```

## Install Poetry

```bash
brew install poetry
poetry --version
```

## Create Local Virtualenv

Use an in-project virtualenv so VS Code and CLI tools are consistent.

```bash
poetry config virtualenvs.in-project true --local
poetry env use /opt/homebrew/opt/python@3.14/bin/python3.14
```

## Install Dependencies

```bash
poetry install --with test
```

## Run the App Locally

```bash
poetry run uvicorn --host=0.0.0.0 --port=3001 --reload 'src.app.instances.api:api'
```

## Run Tests (Recommended)

This project ships a warning-free test runner that avoids extra pytest plugins.

```bash
make test
```

Alternative:

```bash
./scripts/pytest_clean.sh --cov=src --cov-report xml -s --capture=no tests
```

### Tests With Coverage

Coverage XML is produced by the default `make test` target. If you want an explicit command:

```bash
./scripts/pytest_clean.sh --cov=src --cov-report xml -s --capture=no tests
```

## VS Code Testing Setup

1. Open **Command Palette** → **Python: Select Interpreter**
2. Choose the in-project venv:
   - `./.venv/bin/python`
3. Verify pytest discovery uses `.venv` and not `/opt/homebrew/opt/python@3.13/bin/python3.13`

## Docker (Local)

```bash
docker compose up --build
```

## Troubleshooting

- **VS Code error: `No module named pytest`**
  - Ensure interpreter is `./.venv/bin/python`.
  - Reinstall test deps: `poetry install --with test`.
- **Warning spam during tests**
  - Use `make test` or `./scripts/pytest_clean.sh` to disable noisy plugin autoloading and warnings.
