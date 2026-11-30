# Azure Data Platform Automation & Delivery Insights API

**Cloud engineering portfolio project** — Microsoft Azure, Bicep, Python/FastAPI, Docker, GitHub Actions, Azure Container Apps, and a Bronze → Silver → Gold data pipeline.

> **Start with the [full Azure implementation on the `azure-deployment` branch](https://github.com/mr-khaled-26/rabo-prep-data-khaled-almoghayer/tree/azure-deployment).** The default `main` branch contains the earlier baseline/starter implementation; the `azure-deployment` branch contains the cloud deployment and expanded data pipeline work.

## Project at a glance

This project works with **synthetic software-deployment event data**. The goal is to demonstrate practical infrastructure automation, data processing, and API delivery — not to present any real bank or customer information.

- **Infrastructure as Code:** Azure Bicep templates define secure storage, Key Vault, container infrastructure, identities, and access roles.
- **Automation:** GitHub Actions runs code checks and builds Docker images. The `azure-deployment` branch adds an Azure CD workflow with ACR and Container Apps.
- **Data platform:** Python transforms raw input into bronze, silver, and gold layers. The gold dataset contains weekly delivery metrics.
- **REST API:** FastAPI exposes the result through endpoints for squads and weekly metrics, with interactive documentation at `/docs`.
- **Cloud access:** The deployed API implementation can read its gold CSV from Azure Blob Storage using managed identity, with a local CSV fallback.

## High-level architecture

```mermaid
flowchart LR
    RAW["Synthetic raw data"] --> P["Python pipeline\nBronze → Silver → Gold"]
    P --> ST["Azure Blob Storage\nGold CSV"]
    ST --> API["FastAPI / Container Apps"]
    API --> USER["REST API clients"]
    GHA["GitHub Actions"] --> ACR["Azure Container Registry"]
    ACR --> API
    BICEP["Bicep infrastructure"] -.-> ST
    BICEP -.-> API
```

## Explore the implementation

**[View the complete project branch](https://github.com/mr-khaled-26/rabo-prep-data-khaled-almoghayer/tree/azure-deployment)**, including:

| Area | Source |
| --- | --- |
| API implementation | [`api/main.py`](https://github.com/mr-khaled-26/rabo-prep-data-khaled-almoghayer/blob/azure-deployment/api/main.py) |
| Azure infrastructure | [`infra/`](https://github.com/mr-khaled-26/rabo-prep-data-khaled-almoghayer/tree/azure-deployment/infra) |
| Bronze / Silver / Gold processing | [`data_pipeline/`](https://github.com/mr-khaled-26/rabo-prep-data-khaled-almoghayer/tree/azure-deployment/data_pipeline) |
| CI/CD automation | [Azure GitHub Actions workflow](https://github.com/mr-khaled-26/rabo-prep-data-khaled-almoghayer/blob/azure-deployment/.github/workflows/cd.yml) |
| Container build | [`Dockerfile`](https://github.com/mr-khaled-26/rabo-prep-data-khaled-almoghayer/blob/azure-deployment/Dockerfile) |

## Run the baseline API locally (`main`)

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
uvicorn api.main:app --reload
```

Then visit **http://127.0.0.1:8000/docs**. Run `pytest` for the tests. The fourth API route requires an optional colleague package; the bundled sample data and core endpoints work without it.

> A learning/portfolio repository with synthetic data. Cloud deployment configuration is present in the implementation branch, but the live Azure endpoint is not promised to remain available.

**Author:** Khaled Almoghayer
