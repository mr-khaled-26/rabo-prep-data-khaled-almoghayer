from fastapi.testclient import TestClient

from api.main import app

client = TestClient(app)


def test_squads():
    assert client.get("/squads").json() == [
        "Atlas",
        "Draco",
        "Lyra",
        "Metron",
        "Nova",
        "Orion",
        "Phoenix",
        "Vega",
    ]


def test_metron_week_47():
    body = client.get("/squads/Metron/weeks/2026-W47").json()
    assert (body["deployments"], body["attempts"], body["failed"]) == (6, 8, 2)


def test_metron_has_six_weeks():
    assert len(client.get("/squads/Metron/weeks").json()) == 6


def test_unknown_squad_is_404():
    assert client.get("/squads/Nobody/weeks").status_code == 404


def test_unknown_week_is_404():
    assert client.get("/squads/Metron/weeks/1999-W01").status_code == 404


def test_openapi_describes_the_paths():
    paths = client.get("/openapi.json").json()["paths"]
    assert {"/squads", "/squads/{squad}/weeks", "/squads/{squad}/weeks/{week}"} <= set(paths)
