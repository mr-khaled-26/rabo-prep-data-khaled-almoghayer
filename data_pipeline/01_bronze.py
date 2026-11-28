import json
from datetime import datetime, timezone

from azure.identity import DefaultAzureCredential
from azure.storage.blob import BlobServiceClient

ACCOUNT_URL = "https://stdfcddevdata.blob.core.windows.net"

credential = DefaultAzureCredential()

service = BlobServiceClient(
    account_url=ACCOUNT_URL,
    credential=credential
)

raw = service.get_container_client("raw")
bronze = service.get_container_client("bronze")

records = []

for blob in raw.list_blobs(name_starts_with="deployments"):

    if not blob.name.endswith(".jsonl"):
        continue

    content = raw.download_blob(blob.name).readall().decode("utf-8")

    for line in content.splitlines():
        if not line.strip():
            continue

        record = json.loads(line)

        record["_source"] = blob.name
        record["_ingested_at"] = datetime.now(timezone.utc).isoformat()

        records.append(record)

output = "\n".join(json.dumps(record) for record in records)

bronze.upload_blob(
    name="bronze_deployments.jsonl",
    data=output.encode("utf-8"),
    overwrite=True
)

print(f"Bronze processing completed: {len(records)} rows")