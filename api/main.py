"""Expose the gold data through an API (vacancy: 'expose data via APIs').

Run:  uvicorn api.main:app --reload   → open http://127.0.0.1:8000/docs
The data is invented: data/gold_deployments_per_week.csv (gold table of Block 1, day 1 + day 2).
"""

import csv
from pathlib import Path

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
    with open(DATA, encoding="utf-8") as f:
        return [WeekMetrics(**row) for row in csv.DictReader(f)]


@app.get("/squads", response_model=list[str])
def squads() -> list[str]:
    """All squads that have data."""
    return sorted({m.squad for m in load()})


# TODO D1: GET /squads/{squad}/weeks → all weeks of one squad (list[WeekMetrics]).
#          Unknown squad → HTTPException with status_code 404.

# TODO D2: GET /squads/{squad}/weeks/{week} → one squad in one week (WeekMetrics).
#          No data → HTTPException with status_code 404.
