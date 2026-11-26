# Databricks notebook source
# MAGIC %md
# MAGIC # Task 2 of the job: silver
# MAGIC Remove duplicates, fix status and time, keep only valid rows. Rows that are not valid go to `silver_rejected` (set aside).
# MAGIC This is the silver cell of Block 1, unchanged.

# COMMAND ----------

from pyspark.sql import functions as F

CATALOG, SCHEMA = "workspace", "default"
RAW = f"/Volumes/{CATALOG}/{SCHEMA}/raw"
T = f"{CATALOG}.{SCHEMA}"

# COMMAND ----------

raw_time = F.col("started_at").cast("string")
parsed_time = F.coalesce(
    F.when(raw_time.rlike("^[0-9]+$"), F.timestamp_millis(raw_time.cast("long"))),
    F.try_to_timestamp(raw_time, F.lit("yyyy-MM-dd'T'HH:mm:ssX")),
    F.try_to_timestamp(raw_time, F.lit("dd-MM-yyyy HH:mm")),
)
status = F.lower(F.trim(F.col("status")))

cleaned = (
    spark.table(f"{T}.bronze_deployments")
    .dropDuplicates(["event_id"])
    .withColumn("status", F.when(status.isin("success", "failed"), status))
    .withColumn("started_at", parsed_time)
)
valid = F.col("squad").isNotNull() & F.col("status").isNotNull() & F.col("started_at").isNotNull()

squads = spark.read.option("header", True).csv(f"{RAW}/squads.csv")
silver = cleaned.filter(valid).join(squads, on="squad", how="left").drop("_source")
rejected = cleaned.filter(~valid)

silver.write.mode("overwrite").option("overwriteSchema", "true").saveAsTable(f"{T}.silver_deployments")
rejected.write.mode("overwrite").option("overwriteSchema", "true").saveAsTable(f"{T}.silver_rejected")
print("silver:", silver.count(), "rejected:", rejected.count())
