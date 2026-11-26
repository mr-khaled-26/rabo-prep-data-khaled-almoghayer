# Databricks notebook source
# MAGIC %md
# MAGIC # Task 3 of the job: gold, and an export for the API
# MAGIC Deployments per squad per week (production only), as in Block 1.
# MAGIC New: the task also writes the gold table as a CSV file to the volume `exports`. In Part D, your API reads that file.

# COMMAND ----------

from pyspark.sql import functions as F

CATALOG, SCHEMA = "workspace", "default"
T = f"{CATALOG}.{SCHEMA}"
EXPORTS = f"/Volumes/{CATALOG}/{SCHEMA}/exports"

# COMMAND ----------

prod = spark.table(f"{T}.silver_deployments").filter(F.col("environment") == "prod")
with_week = prod.withColumn(
    "week", F.concat(F.year("started_at"), F.lit("-W"), F.lpad(F.weekofyear("started_at"), 2, "0"))
)
gold = (
    with_week.groupBy("squad", "week")
    .agg(
        F.sum(F.when(F.col("status") == "success", 1).otherwise(0)).alias("deployments"),
        F.count("*").alias("attempts"),
        F.sum(F.when(F.col("status") == "failed", 1).otherwise(0)).alias("failed"),
    )
    .withColumn("change_failure_rate", F.round(F.col("failed") / F.col("attempts"), 2))
    .orderBy("squad", "week")
)
gold.write.mode("overwrite").option("overwriteSchema", "true").saveAsTable(f"{T}.gold_deployments_per_week")
print("gold rows:", spark.table(f"{T}.gold_deployments_per_week").count())

# COMMAND ----------

# Export: one small CSV file (44 rows). toPandas() is fine for small data only.
spark.sql(f"CREATE VOLUME IF NOT EXISTS {T}.exports")
spark.table(f"{T}.gold_deployments_per_week").orderBy("squad", "week").toPandas().to_csv(
    f"{EXPORTS}/gold_deployments_per_week.csv", index=False
)
print("written:", f"{EXPORTS}/gold_deployments_per_week.csv")
