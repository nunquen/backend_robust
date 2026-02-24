#!/usr/bin/env bash
set -euo pipefail

export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1

exec poetry run pytest -p pytest_asyncio.plugin -p anyio -p pytest_cov "$@"
