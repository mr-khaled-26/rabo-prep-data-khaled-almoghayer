# Azure Data Platform Automation & Delivery Insights API

**Hands-on cloud engineering portfolio project** combining Infrastructure as Code, automated delivery, data processing, and an API on Microsoft Azure.

**Stack:** Azure · Bicep · Python · FastAPI · Docker · GitHub Actions · Azure Container Apps · Azure Blob Storage · Azure Container Registry · Managed Identity

> This is a learning/portfolio project using **synthetic deployment-event data**, not real bank or customer data. It demonstrates the implementation and deployment configuration; the public cloud endpoint is not guaranteed to remain online.

## What I built

- **Infrastructure as Code:** Bicep templates for Azure Storage (raw/bronze/silver/gold), Key Vault, Container Registry, Container Apps, managed identities, role assignments, and an Azure Data Factory integration blueprint.
- **Automated CI/CD:** GitHub Actions validates code and Bicep, then builds and pushes a Docker image to ACR and updates the Azure Container App. The deployment workflow authenticates to Azure using **OIDC**, rather than a stored Azure password.
- **Data processing:** Python scripts implement a **Bronze → Silver → Gold** pipeline with ingestion, deduplication, timestamp/status normalization, rejected-record handling, and weekly deployment metrics.
- **API delivery:** A FastAPI service exposes squad and weekly metrics. It reads a sample local CSV during local development or the gold CSV in Azure Blob Storage when `AZURE_BLOB_URL` is set, using `DefaultAzureCredential`.

## Architecture

```mermaid
flowchart TD
    RAW["Synthetic JSONL + squads.csv"] --> BLOB["Azure Blob Storage: raw"]
    BLOB --> JOB["Python data pipeline\nAzure Container Apps Job"]
    JOB --> BR["Bronze: ingest"]
    BR --> SI["Silver: clean / validate"]
    SI --> GO["Gold: weekly metrics CSV"]
    GO --> API["FastAPI\nAzure Container App"]
    API --> CLIENT["REST clients / Swagger UI"]
    GHA["GitHub Actions CI/CD"] --> ACR["Azure Container Registry"]
    ACR --> API
    BICEP["Bicep IaC"] -.-> BLOB
    BICEP -.-> JOB
    BICEP -.-> API
    ADF["Azure Data Factory\nOrchestration blueprint"] -.-> JOB
```

The Python pipeline is executed sequentially by `data_pipeline/run.py`. The Azure Data Factory template provides an orchestration integration; its presence in this repository is **not** a claim that a recurring schedule is active.

## API endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/squads` | List squads with available data |
| GET | `/squads/{squad}/weeks` | List weekly metrics for a squad |
| GET | `/squads/{squad}/weeks/{week}` | Retrieve one squad/week |
| GET | `/squads/{squad}/on/{day}` | Resolve a date to its ISO week **when the optional colleague package is installed** |

FastAPI provides interactive OpenAPI documentation at **`/docs`**. The optional fourth route returns HTTP 503 if `squad-metrics` is not installed; it is **not included** in the default Docker image.

## Repository guide

| Path | Purpose |
| --- | --- |
| `api/main.py` | FastAPI endpoints and local/Azure Blob data access |
| `data_pipeline/` | Python bronze, silver, gold transformations and job entry point |
| `databricks/` | Alternative Databricks notebook implementation of medallion layers |
| `infra/` | Azure Bicep templates and environment parameters |
| `.github/workflows/ci.yml` | Validation and Docker build workflow |
| `.github/workflows/cd.yml` | Azure image build, push, and Container App deployment on `azure-deployment` |
| `scripts/check.sh`, `scripts/check.ps1` | Repeatable local checks |
| `tests/` | API, IaC, and pipeline configuration tests |
| `data/` | Synthetic sample data for local API development |

## Run the API locally

Requires Python 3.11+.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
uvicorn api.main:app --reload
```

Open **http://127.0.0.1:8000/docs**. Without `AZURE_BLOB_URL`, the API reads `data/gold_deployments_per_week.csv`.

To run the tests:

```bash
pytest
```

For the full local validation script (Bicep build/lint, Ruff, pytest, and pip-audit), install the Bicep CLI and run `./scripts/check.sh` (or `scripts/check.ps1` on Windows).

### Run with Docker

```bash
docker build -t delivery-insights-api .
docker run --rm -p 8000:8000 delivery-insights-api
```

The container defaults to the bundled synthetic gold CSV. Cloud mode requires appropriate Azure identity permissions and `AZURE_BLOB_URL`.

## Deployment and identity

The `azure-deployment` branch contains the Azure CI/CD workflow. On pushes to that branch, the workflow runs checks before building and pushing an image to ACR and updating the Container App. Azure identity is handled by federated OIDC configuration and managed identities; values are referenced from GitHub Actions variables, not hardcoded login secrets.

The Bicep templates are a **project-specific demonstration**, with resource names and Azure configuration that must be adapted before reuse. No deployment should be attempted against another subscription without reviewing costs, RBAC, resource names, and identity settings.

## Why this project

I built this to practice the end-to-end responsibilities of **cloud/platform engineering**: describing infrastructure as code, automating repeatable checks and deployments, connecting services with managed identities, orchestrating data transformations, and exposing results through a maintainable REST API.

**Author:** Khaled Almoghayer
