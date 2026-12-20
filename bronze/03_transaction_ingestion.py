# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# MAGIC %md
# MAGIC This notebook ingests the trasaction data into the bronze delta table

# COMMAND ----------

# MAGIC
# MAGIC %run /Users/yraditya895@gmail.com/01_schema_registry

# COMMAND ----------

import uuid
from pyspark.sql import functions as F

CATALOG = "finlake"
BRONZE_SCHEMA = "bronze"

LANDING_PATH = f"/Volumes/{CATALOG}/landing/raw_files"
CHECKPOINT_PATH = f"/Volumes/{CATALOG}/landing/checkpoints"
SCHEMA_PATH = f"/Volumes/{CATALOG}/landing/schemas"

RUN_ID = str(uuid.uuid4())

# COMMAND ----------

def create_bronze_transaction_table():
    target_table = "finlake.bronze.transactions"

    source_schema = get_schema("transactions")
    bronze_schema = get_bronze_schema(source_schema)

    columns_ddl = ",\n".join(
        f"`{field.name}` {field.dataType.simpleString()}"
        for field in bronze_schema.fields
    )

    query = f"""
    CREATE TABLE {table_name} (
        {columns_ddl}
    )
    USING DELTA
    """

    spark.sql(query)

    print(f"table ready {target_table}")

# COMMAND ----------

BRONZE_TABLE = "bronze"

def get_schema(dataset_name):
    return {
        "transactions": transactions_schema
    }['transactions']

def get_bronze_schema(source_schema):
    return source_schema
    create_bronze_transaction_table()




# COMMAND ----------

def ingest_transaction_data(source_format="json"):
    target_table = f"{CATALOG}.{BRONZE_SCHEMA}.transactions"

    reader = (
        spark.readStream.format("cloudFiles")
        .option("cloudFiles.format", source_format)
        .option("cloudFiles.includeExistingFiles", "true")
        .option("cloudFiles.schemaLocation", f"{SCHEMA_PATH}/transactions")
    )

    if source_format == "csv":
        reader = reader.option("header", "true")

    source_df = reader.schema(get_schema("transactions")).load(f"{LANDING_PATH}/transactions")

    query = (
        source_df.writeStream
        .format("delta")
        .outputMode("append")
        .option("checkpointLocation", f"{CHECKPOINT_PATH}/transactions")
        .trigger(availableNow=True)
        .toTable(target_table)
    )

    query.awaitTermination()
    return query

# COMMAND ----------

def create_bronze_transaction_table():
    target_table = f"{CATALOG}.{BRONZE_SCHEMA}.transactions"
    source_schema = get_schema("transactions")

    columns_ddl = ",\n".join(
        f"`{field.name}` {field.dataType.simpleString()}"
        for field in source_schema.fields
    )

    spark.sql(f"""
        CREATE TABLE IF NOT EXISTS {target_table} (
            {columns_ddl}
        )
        USING DELTA
    """)

    print(f"table ready {target_table}")


create_bronze_transaction_table()
ingest_transaction_data()


# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT * FROM finlake.bronze.transactions; 

# COMMAND ----------


