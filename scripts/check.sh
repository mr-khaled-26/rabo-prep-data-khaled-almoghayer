#!/bin/bash
# Check everything before you push (Bash: macOS, Linux, the pipeline). Run: ./scripts/check.sh
set -e   # stop at the first command that fails
echo "1. Build the infrastructure code"; bicep build infra/main.bicep --stdout > /dev/null
echo "2. Lint the infrastructure code";  bicep lint infra/main.bicep
echo "3. Lint the Python code";          ruff check .
echo "4. Tests";                         pytest
echo "5. Security scan"; pip-audit --skip-editable
echo "All checks passed."
