# Block 3 — DevOps Engineer Data Foundation · starter kit v1.0

Rabobank interview preparation (Motopp). **All data and names are invented.** Nothing is deployed to Azure.

## What is in this folder

| Folder / file | What | Part |
|---|---|---|
| `infra/main.bicep`, `infra/keyvault.bicep` | The storage of a small data platform, as code (Bicep) | A |
| `tests/test_infra.py` | Builds the Bicep file and checks the rules | A |
| `scripts/check.sh`, `scripts/check.ps1` | All checks in one script (Bash and PowerShell) | B |
| `.github/workflows/ci.yml` | The pipeline in GitHub Actions (it runs) | B |
| `azure-pipelines.yml` | The same pipeline in Azure DevOps (you write it) | B |
| `tests/test_pipelines.py` | Reads both pipeline files and checks them | B |
| `databricks/01_bronze.py` … `03_gold.py` | Your Block 1 notebook, split into three tasks for a job | C |
| `api/main.py`, `tests/test_api.py` | An API on the gold data (FastAPI) | D |
| `data/gold_deployments_per_week.csv` | The gold table of Block 1 (day 1 + day 2, 44 rows) | D |
| `Dockerfile` | The API in a container | D |
| `ANSWERS.md` | Twelve questions: answer them in your pull request | A–D |

## Start

```powershell
python -m venv .venv
.venv\Scripts\activate            # macOS: source .venv/bin/activate
pip install -e ".[dev]"
bicep --version                   # install the Bicep CLI first: see the assignment, step A2
pytest
```

**Expected at the start:** 6 tests fail (containers, Key Vault, two API endpoints, the OpenAPI paths, the Azure pipeline). That is your work. When you are finished, all 14 pass.

Run all checks: `./scripts/check.sh` (Bash) or `powershell -ExecutionPolicy Bypass -File scripts/check.ps1` (Windows).
