"""Tests for the infrastructure code: build the Bicep file to an ARM template and check the rules.

These tests need the Bicep CLI (command: bicep). No Azure account is needed.
"""

import json
import shutil
import subprocess
from pathlib import Path

import pytest

MAIN = Path(__file__).parent.parent / "infra" / "main.bicep"
pytestmark = pytest.mark.skipif(shutil.which("bicep") is None, reason="Bicep CLI not installed")


@pytest.fixture(scope="module")
def template() -> dict:
    out = subprocess.run(
        ["bicep", "build", str(MAIN), "--stdout"], check=True, capture_output=True, text=True
    ).stdout
    return json.loads(out)


def resources(template: dict, kind: str) -> list[dict]:
    found = [r for r in template["resources"] if r["type"] == kind]
    for r in template["resources"]:  # also look inside modules
        if r["type"] == "Microsoft.Resources/deployments":
            found += [x for x in r["properties"]["template"]["resources"] if x["type"] == kind]
    return found


def test_storage_is_a_data_lake(template):
    (storage,) = resources(template, "Microsoft.Storage/storageAccounts")
    assert storage["properties"]["isHnsEnabled"] is True


def test_storage_is_safe(template):
    props = resources(template, "Microsoft.Storage/storageAccounts")[0]["properties"]
    assert props["minimumTlsVersion"] == "TLS1_2"
    assert props["allowBlobPublicAccess"] is False


def test_three_medallion_containers(template):
    assert template["variables"]["layers"] == ["bronze", "silver", "gold"]
    (containers,) = resources(template, "Microsoft.Storage/storageAccounts/blobServices/containers")
    assert containers["properties"]["publicAccess"] == "None"


def test_key_vault_uses_roles_and_soft_delete(template):
    (vault,) = resources(template, "Microsoft.KeyVault/vaults")
    assert vault["properties"]["enableRbacAuthorization"] is True
    assert vault["properties"]["enableSoftDelete"] is True


def test_env_is_limited(template):
    assert template["parameters"]["env"]["allowedValues"] == ["dev", "test", "prod"]
