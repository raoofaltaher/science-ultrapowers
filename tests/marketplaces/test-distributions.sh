#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
py=$(command -v python || command -v python3)
"$py" -m unittest discover -s tests/marketplaces -p 'test_*.py'
