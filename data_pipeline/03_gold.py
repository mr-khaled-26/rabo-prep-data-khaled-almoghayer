import csv
import json
from datetime import datetime
from io import StringIO

from azure.identity import DefaultAzureCredential
from azure.storage.blob import BlobServiceClient

ACCOUNT_URL = "https://stdfcddevdata.blob.core.windows.net"

service = BlobServiceClient(
    account_url=ACCOUNT_URL,
    credential=DefaultAzureCredential()
)

silver = service.get_container_client("silver")
gold = service.get_container_client("gold")

content = silver.download_blob(
    "silver_deployments.jsonl"
).readall().decode("utf-8")

records = [
    json.loads(line)
    for line in content.splitlines()
    if line.strip()
]

metrics = {}

for record in records:

    if record.get("environment") != "prod":
        continue

    dt = datetime.fromisoformat(record["started_at"])

    week = f"{dt.year}-W{dt.isocalendar().week:02d}"

    key = (record["squad"], week)

    if key not in metrics:
        metrics[key] = {
            "deployments": 0,
            "attempts": 0,
            "failed": 0
        }

    metrics[key]["attempts"] += 1

    if record["status"] == "success":
        metrics[key]["deployments"] += 1

    elif record["status"] == "failed":
        metrics[key]["failed"] += 1

rows = []

for (squad, week), values in sorted(metrics.items()):

    rows.append({
        "squad": squad,
        "week": week,
        "deployments": values["deployments"],
        "attempts": values["attempts"],
        "failed": values["failed"],
        "change_failure_rate": round(
            values["failed"] / values["attempts"], 2
        )
    })

output = StringIO()

writer = csv.DictWriter(
    output,
    fieldnames=[
        "squad",
        "week",
        "deployments",
        "attempts",
        "failed",
        "change_failure_rate"
    ]
)

writer.writeheader()
writer.writerows(rows)

gold.upload_blob(
    name="gold_deployments_per_week.csv",
    data=output.getvalue().encode("utf-8"),
    overwrite=True
)

print(f"Gold processing completed: {len(rows)} rows")