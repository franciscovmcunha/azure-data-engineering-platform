# Databricks notebook source
# MAGIC %md
# MAGIC # Bronze → Silver (Azure)
# MAGIC
# MAGIC Same transformation logic as hospitality-lakehouse-platform's silver
# MAGIC notebook, reading/writing against ADLS Gen2 paths instead of DBFS/
# MAGIC managed tables — see docs/storage_layout.md.

# COMMAND ----------

# Credentials resolved via Databricks secret scope backed by Key Vault —
# see docs/security.md. Never a literal connection string here.
ADLS_ACCOUNT_KEY = dbutils.secrets.get(scope="kv-scope", key="adls-account-key")  # noqa: F821

# COMMAND ----------

# TODO: implement
raise NotImplementedError
