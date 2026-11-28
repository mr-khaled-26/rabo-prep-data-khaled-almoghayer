"""Expose the gold data through an API (vacancy: 'expose data via APIs').

Run:  uvicorn api.main:app --reload   → open http://127.0.0.1:8000/docs
The data is invented: data/gold_deployments_per_week.csv (gold table of Block 1, day 1 + day 2).
"""

import csv
import os
from io import StringIO
from pathlib import Path

from azure.identity import DefaultAzureCredential
from azure.storage.blob import BlobClient
from fastapi import FastAPI, HTTPException  # noqa: F401  (you need HTTPException in D1 and D2)
from pydantic import BaseModel

DATA = Path(__file__).parent.parent / "data" / "gold_deployments_per_week.csv"
app = FastAPI(title="Delivery insights API", version="0.1.0")


class WeekMetrics(BaseModel):
    squad: str
    week: str
    deployments: int
    attempts: int
    failed: int
    change_failure_rate: float


def load() -> list[WeekMetrics]:
    blob_url = os.getenv("AZURE_BLOB_URL")

    if blob_url:
        credential = DefaultAzureCredential()

        blob = BlobClient.from_blob_url(
            blob_url,
            credential=credential
        )

        content = blob.download_blob().readall().decode("utf-8")

        return [
            WeekMetrics(**row)
            for row in csv.DictReader(StringIO(content))
        ]

    with open(DATA, encoding="utf-8") as f:
        return [WeekMetrics(**row) for row in csv.DictReader(f)]

@app.get("/squads", response_model=list[str])
def squads() -> list[str]:
    """All squads that have data."""
    return sorted({m.squad for m in load()})



@app.get("/squads/{squad}/weeks", response_model=list[WeekMetrics])
def squad_weeks(squad: str) -> list[WeekMetrics]:
    results = [m for m in load() if m.squad == squad]

    if not results:
        raise HTTPException(status_code=404, detail="Squad not found")

    return results


@app.get("/squads/{squad}/weeks/{week}", response_model=WeekMetrics)
def squad_week(squad: str, week: str) -> WeekMetrics:
    result = next(
        (m for m in load() if m.squad == squad and m.week == week),
        None
    )

    if result is None:
        raise HTTPException(status_code=404, detail="No data found")

    return result


@app.get("/squads/{squad}/on/{day}", response_model=WeekMetrics)
def on_day(squad: str, day: str) -> WeekMetrics:
    try:
        from squad_metrics.events import parse_timestamp
        from squad_metrics.metrics import iso_week
    except ImportError:
        raise HTTPException(
            status_code=503,
            detail="Colleague package not installed"
        ) from None

    date = parse_timestamp(day)

    if date is None:
        raise HTTPException(
            status_code=400,
            detail="Invalid date"
        )

    week = iso_week(date)

    return squad_week(squad, week)

