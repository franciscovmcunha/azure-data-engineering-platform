# Databricks notebook source
# MAGIC %md
# MAGIC # Bronze → Silver (Azure)
# MAGIC
# MAGIC Data Factory only copies files as-is into ADLS Gen2 bronze (see
# MAGIC docs/decisions/0001-adf-for-orchestration-not-code.md) — it doesn't
# MAGIC type or parse anything. So unlike hospitality-data-platform/
# MAGIC hospitality-lakehouse-platform (where a separate bronze ingestion step
# MAGIC already typed the PMS export), this notebook does both: type the raw
# MAGIC PMS-format export AND dedupe/conform it onto the silver schema, in
# MAGIC one step.
# MAGIC
# MAGIC Bronze/silver paths are function arguments (defaulting to the real
# MAGIC ADLS Gen2 locations) so this logic is importable and testable against
# MAGIC a local filesystem path standing in for `abfss://...`, without a real
# MAGIC storage account — see tests/.

# COMMAND ----------

import os

from pyspark.sql import DataFrame, SparkSession, Window
from pyspark.sql import functions as F

STORAGE_ACCOUNT = "hotelplatform"  # set via job parameter in the real pipeline
BRONZE_ROOT = f"abfss://bronze@{STORAGE_ACCOUNT}.dfs.core.windows.net/hotels"
SILVER_BOOKINGS_PATH = f"abfss://silver@{STORAGE_ACCOUNT}.dfs.core.windows.net/bookings"
SILVER_GUESTS_PATH = f"abfss://silver@{STORAGE_ACCOUNT}.dfs.core.windows.net/guests"

# Credentials resolved via Databricks secret scope backed by Key Vault —
# see docs/security.md. Never a literal connection string here. Only
# needed for the real ADLS Gen2 hop, not for the local-path test runs.
if "dbutils" in dir():
    ADLS_ACCOUNT_KEY = dbutils.secrets.get(scope="kv-scope", key="adls-account-key")  # noqa: F821
    spark.conf.set(  # noqa: F821
        f"fs.azure.account.key.{STORAGE_ACCOUNT}.dfs.core.windows.net", ADLS_ACCOUNT_KEY
    )

# Same raw PMS column mapping as hospitality-data-platform's
# src/ingestion/bronze_bookings.py / bronze_guests.py — the export format
# is the same real dataset, just landed via ADF instead of a Python job.
RAW_TO_SILVER_BOOKINGS = {
    "Nº": "booking_number", "Hóspede": "guest_name", "País": "country",
    "Chegada": "checkin_ts", "Saída": "checkout_ts", "Criação": "created_date",
    "Alojamento": "room", "Estado do Alojamento": "room_status", "Noites": "nights",
    "Ocupado": "occupied", "Regime": "rate_plan", "Paxs": "paxs", "Estado": "status",
    "Segmento": "segment", "Origem": "origin", "Agência": "agency",
    "Valor Liquido": "net_amount", "Preço do Serviço": "service_price", "ADR": "adr",
}
RAW_TO_SILVER_GUESTS = {
    "Id": "guest_ref_id", "Nome Cliente": "guest_name", "Email": "email",
    "Telemóvel": "mobile_phone", "Telefone": "phone", "País": "country",
    "Sexo": "gender", "Estado Civil": "marital_status", "Aniversário": "birthday",
    "Idade": "age", "Tipo Cliente": "customer_type", "Frequente": "is_frequent",
    "Não Desejado": "is_unwanted",
}

# A Portuguese honorific ("Sr.", "Sra.", "Dr.", ...) prefixes almost every
# name in the guests export but never appears in the bookings export's
# guest name — see hospitality-data-platform's
# docs/decisions/0003-name-based-guest-identity-resolution.md, where this
# was first found against this same real dataset.
_TITLE_PREFIX = r"^(sr|sra|dr|dra|eng|eng\.ª|prof|prof\.ª|d)\.\s+"


def guest_key(name_column: str):
    lowered = F.trim(F.lower(F.col(name_column)))
    without_title = F.regexp_replace(lowered, _TITLE_PREFIX, "")
    return F.regexp_replace(without_title, r"\s+", " ")


def _decimal_comma_to_double(column: str):
    return F.regexp_replace(F.col(column), ",", ".").cast("double")


def _read_raw_csv(spark: SparkSession, path: str) -> DataFrame:
    return (
        spark.read.option("header", True)
        .option("sep", ";")
        .option("encoding", "UTF-8")
        .csv(path)
    )


def clean_bookings(
    spark: SparkSession,
    bronze_root: str = BRONZE_ROOT,
    silver_path: str = SILVER_BOOKINGS_PATH,
) -> DataFrame:
    """Read every hotel's raw bookings export under bronze_root/<hotel_id>/
    bookings/, type + conform + dedupe, write silver."""
    per_hotel = []
    for hotel_id in _list_hotel_ids(spark, bronze_root):
        raw = _read_raw_csv(spark, f"{bronze_root}/{hotel_id}/bookings")
        typed = raw.select(
            *[F.col(k).alias(v) for k, v in RAW_TO_SILVER_BOOKINGS.items()]
        ).withColumn("hotel_id", F.lit(hotel_id))
        per_hotel.append(typed)

    combined = per_hotel[0]
    for df in per_hotel[1:]:
        combined = combined.unionByName(df)

    combined = (
        combined.withColumn("checkin_ts", F.to_timestamp("checkin_ts", "dd/MM/yyyy HH:mm"))
        .withColumn("checkout_ts", F.to_timestamp("checkout_ts", "dd/MM/yyyy HH:mm"))
        .withColumn("created_date", F.to_date("created_date", "dd/MM/yyyy"))
        .withColumn("nights", F.col("nights").cast("int"))
        .withColumn("paxs", F.col("paxs").cast("int"))
        .withColumn("net_amount", _decimal_comma_to_double("net_amount"))
        .withColumn("service_price", _decimal_comma_to_double("service_price"))
        .withColumn("adr", _decimal_comma_to_double("adr"))
        .withColumn("guest_key", guest_key("guest_name"))
    )

    dedup_window = Window.partitionBy(
        "hotel_id", "booking_number", "checkin_ts"
    ).orderBy(F.lit(1))
    silver = (
        combined.withColumn("_rn", F.row_number().over(dedup_window))
        .where(F.col("_rn") == 1)
        .drop("_rn")
    )

    silver.write.format("delta").mode("overwrite").option("mergeSchema", "true").save(silver_path)
    return silver


def clean_guests(
    spark: SparkSession,
    bronze_root: str = BRONZE_ROOT,
    silver_path: str = SILVER_GUESTS_PATH,
) -> DataFrame:
    """Read every hotel's raw guests export under bronze_root/<hotel_id>/
    guests/, type + conform + dedupe, write silver."""

    def to_bool(column: str):
        return F.when(F.lower(F.trim(F.col(column))) == "sim", True).otherwise(False)

    per_hotel = []
    for hotel_id in _list_hotel_ids(spark, bronze_root):
        raw = _read_raw_csv(spark, f"{bronze_root}/{hotel_id}/guests")
        typed = raw.select(
            *[F.col(k).alias(v) for k, v in RAW_TO_SILVER_GUESTS.items()]
        ).withColumn("hotel_id", F.lit(hotel_id))
        per_hotel.append(typed)

    combined = per_hotel[0]
    for df in per_hotel[1:]:
        combined = combined.unionByName(df)

    combined = (
        combined.withColumn("birthday", F.to_date("birthday", "dd/MM/yyyy"))
        .withColumn("age", F.col("age").cast("int"))
        .withColumn("is_frequent", to_bool("is_frequent"))
        .withColumn("is_unwanted", to_bool("is_unwanted"))
        .withColumn("guest_key", guest_key("guest_name"))
    )

    dedup_window = Window.partitionBy("hotel_id", "guest_ref_id").orderBy(F.lit(1))
    silver = (
        combined.withColumn("_rn", F.row_number().over(dedup_window))
        .where(F.col("_rn") == 1)
        .drop("_rn")
    )

    silver.write.format("delta").mode("overwrite").option("mergeSchema", "true").save(silver_path)
    return silver


def _list_hotel_ids(spark: SparkSession, bronze_root: str) -> list[str]:
    """ADLS paths use the driver's Hadoop FS API; local test paths are
    plain directories — os.listdir covers both since a local path is what
    tests actually pass in."""
    if bronze_root.startswith("abfss://") or bronze_root.startswith("dbfs:"):
        hadoop_conf = spark._jsc.hadoopConfiguration()
        path = spark._jvm.org.apache.hadoop.fs.Path(bronze_root)
        fs = path.getFileSystem(hadoop_conf)
        return sorted(status.getPath().getName() for status in fs.listStatus(path))
    return sorted(
        name for name in os.listdir(bronze_root)
        if os.path.isdir(os.path.join(bronze_root, name))
    )


# COMMAND ----------

if "dbutils" in dir():
    clean_bookings(spark)  # noqa: F821
    clean_guests(spark)  # noqa: F821
