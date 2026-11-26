# Databricks notebook source
# MAGIC %md
# MAGIC # Task 1 of the job: bronze
# MAGIC Read **all** raw files in the volume `raw` and store them as they are, plus where and when we loaded them.
# MAGIC This task **replaces** the bronze table every run (`overwrite`). The raw files stay in the volume, so nothing is lost.
# MAGIC Because of this, the job can run twice and the result is the same (**idempotent**).

# COMMAND ----------

from pyspark.sql import functions as F

CATALOG, SCHEMA = "workspace", "default"
RAW = f"/Volumes/{CATALOG}/{SCHEMA}/raw"
T = f"{CATALOG}.{SCHEMA}"

# COMMAND ----------

bronze = (
    spark.read.json(f"{RAW}/deployments*.jsonl")  # day 1, day 2, and every later file
    .withColumn("_ingested_at", F.current_timestamp())
    .withColumn("_source", F.col("_metadata.file_name"))  # the file each row came from
)
bronze.write.mode("overwrite").option("overwriteSchema", "true").saveAsTable(f"{T}.bronze_deployments")

b = spark.table(f"{T}.bronze_deployments")
print("bronze rows:", b.count(), "unique event_id:", b.select("event_id").distinct().count())
b.groupBy("_source").count().show()
