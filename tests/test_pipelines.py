"""Tests for the two pipeline files.

They do not run the pipelines: they read the YAML and check it.
"""

from pathlib import Path

import yaml

ROOT = Path(__file__).parent.parent


def load(name: str) -> dict:
    return yaml.safe_load((ROOT / name).read_text(encoding="utf-8"))


def commands(steps: list[dict]) -> str:
    return "\n".join(str(s.get("run") or s.get("script") or "") for s in steps)


def test_github_actions_runs_the_check_script():
    steps = load(".github/workflows/ci.yml")["jobs"]["checks"]["steps"]
    assert "./scripts/check.sh" in commands(steps)


def test_azure_pipeline_runs_on_main_and_pull_requests():
    pipeline = load("azure-pipelines.yml")
    assert pipeline["trigger"]["branches"]["include"] == ["main"]
    assert pipeline["pr"]["branches"]["include"] == ["main"]


def test_azure_pipeline_does_the_same_as_github_actions():
    steps = load("azure-pipelines.yml")["steps"]
    text = commands(steps)
    assert "./scripts/check.sh" in text
    assert "docker build" in text
    assert any(s.get("task", "").startswith("UsePythonVersion") for s in steps)
