# Databricks notebook source
display(dbutils.fs.ls("/Volumes/finlake/landing/raw_files"))

# COMMAND ----------

CATALOG = "finlake"

ARCHIVE_PATH = f"/Volumes/{CATALOG}/landing/source_archive"
LANDING_PATH = f"/Volumes/{CATALOG}/landing/raw_files"
CHECKPOINT_PATH = f"/Volumes/{CATALOG}/landing/checkpoints"
SCHEMA_PATH = f"/Volumes/{CATALOG}/landing/schemas"

display(dbutils.fs.ls(LANDING_PATH))

# COMMAND ----------

accounts_data = dbutils.fs.ls('dbfs:/Volumes/finlake/landing/raw_files/accounts/')
display(accounts_data)

# COMMAND ----------

df = spark.read.csv('dbfs:/Volumes/finlake/landing/raw_files/accounts/base.csv', header=True)
display(df)

# COMMAND ----------

from pyspark.sql.types import StructType, StructField, StringType, LongType, DecimalType, DateType, TimestampType

accounts_schema = StructType([
    StructField('account_id', StringType(), True),
    StructField('customer_id', StringType(), True),
    StructField('branch_id', StringType(), True),
    StructField('currency', StringType(), True),
    StructField('opening_balance', DecimalType(10,2), True),
    StructField('status', StringType(), True),
])

# COMMAND ----------

customers_files = dbutils.fs.ls('dbfs:/Volumes/finlake/landing/raw_files/customers/')
display(customers_files)

# COMMAND ----------

df = spark.read.csv('dbfs:/Volumes/finlake/landing/raw_files/customers/base.csv', header=True)
display(df)

# COMMAND ----------

customer_schema = StructType([
    StructField('customer_id', StringType(), True),
    StructField('name', StringType(), True),
    StructField('email', StringType(), True),
    StructField('country', StringType(), True),
    StructField('risk_level', StringType(), True),
    StructField('kyc_status', StringType(), True),
    StructField('updated_at', TimestampType(), True),
])

# COMMAND ----------

branch_data = dbutils.fs.ls("dbfs:/Volumes/finlake/landing/raw_files/branches/")
display(branch_data)

# COMMAND ----------

df = spark.read.csv('dbfs:/Volumes/finlake/landing/raw_files/branches/base.csv', header=True)

display(df)

# COMMAND ----------

branch_schema = StructType([
    StructField('branch_id', StringType(), True),
    StructField('branch_name', StringType(), True),
    StructField('region', StringType(), True)
])

# COMMAND ----------

merchants_data = dbutils.fs.ls('dbfs:/Volumes/finlake/landing/raw_files/merchants/')

display(merchants_data)

# COMMAND ----------

df = spark.read.csv('dbfs:/Volumes/finlake/landing/raw_files/merchants/base.csv', header=True)

display(df)

# COMMAND ----------

merchants_schema = StructType([
    StructField('merchant_id', StringType(), True),
    StructField('category', StringType(), True),
    StructField('country', StringType(), True)
])

# COMMAND ----------

fx_data = dbutils.fs.ls('dbfs:/Volumes/finlake/landing/raw_files/fx/')
display(fx_data)

# COMMAND ----------

df = spark.read.csv('dbfs:/Volumes/finlake/landing/raw_files/fx/base.csv', header=True)
display(df)

# COMMAND ----------

fx_schema = StructType([
    StructField('rate_date', StringType(), True),
    StructField('currency', StringType(), True),
    StructField('usd_rate', DecimalType(), True)
])

# COMMAND ----------

loans_data = dbutils.fs.ls('dbfs:/Volumes/finlake/landing/raw_files/loans/')
display(loans_data)

# COMMAND ----------

df = spark.read.csv('dbfs:/Volumes/finlake/landing/raw_files/loans/base.csv', header=True)
display(df)

# COMMAND ----------

loan_schema = StructType([
    StructField('loan_id', StringType(), True),
    StructField('customer_id', StringType(), True),
    StructField('principal', DecimalType(), True),
    StructField('status', StringType(), True),
    StructField('issued_at', TimestampType(), True)
])

# COMMAND ----------

