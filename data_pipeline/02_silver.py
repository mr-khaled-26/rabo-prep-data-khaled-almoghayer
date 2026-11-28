import json
import csv
from io import StringIO
from datetime import datetime, timezone

from azure.identity import DefaultAzureCredential
from azure.storage.blob import BlobServiceClient

ACCOUNT_URL = "https://stdfcddevdata.blob.core.windows.net"

service = BlobServiceClient(
    account_url=ACCOUNT_URL,
    credential=DefaultAzureCredential()
)

raw = service.get_container_client("raw")
bronze = service.get_container_client("bronze")
silver = service.get_container_client("silver")

content = bronze.download_blob(
    "bronze_deployments.jsonl"
).readall().decode("utf-8")

records = [
    json.loads(line)
    for line in content.splitlines()
    if line.strip()
]

squads_content = raw.download_blob(
    "squads.csv"
).readall().decode("utf-8")

squads = {
    row["squad"]: row
    for row in csv.DictReader(StringIO(squads_content))
}


def parse_time(value):
    try:
        text = str(value)

        if text.isdigit():
            return datetime.fromtimestamp(
                int(text) / 1000, tz=timezone.utc
            ).isoformat()

        for fmt in (
            "%Y-%m-%dT%H:%M:%S%z",
            "%d-%m-%Y %H:%M"
        ):
            try:
                dt = datetime.strptime(text, fmt)
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=timezone.utc)
                return dt.astimezone(timezone.utc).isoformat()
            except ValueError:
                continue

    except (ValueError, TypeError, OverflowError, OSError):
        pass

    return None


seen = set()
valid = []
rejected = []

for record in records:
    event_id = record.get("event_id")

    if event_id in seen:
        continue

    seen.add(event_id)

    status = str(record.get("status", "")).strip().lower()
    record["status"] = status if status in (
        "success", "failed"
    ) else None

    record["started_at"] = parse_time(
        record.get("started_at")
    )

    if (
        record.get("squad") is not None
        and record["status"] is not None
        and record["started_at"] is not None
    ):
        record.update(squads.get(record["squad"], {}))
        record.pop("_source", None)
        valid.append(record)
    else:
        rejected.append(record)


def upload_records(name, rows):
    output = "\n".join(json.dumps(row) for row in rows)

    silver.upload_blob(
        name=name,
        data=output.encode("utf-8"),
        overwrite=True
    )


upload_records("silver_deployments.jsonl", valid)
upload_records("silver_rejected.jsonl", rejected)

print(f"Silver rows: {len(valid)}")
print(f"Rejected rows: {len(rejected)}")