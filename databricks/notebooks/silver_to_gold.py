# Databricks notebook source
# MAGIC %md
# MAGIC # Silver → Gold (Azure)
# MAGIC
# MAGIC Builds the gold marts and writes them to the location Azure SQL's
# MAGIC external tables / Data Factory copy activity reads from — see
# MAGIC docs/serving_layer.md.
# MAGIC
# MAGIC Same mart definitions as hospitality-data-platform/
# MAGIC hospitality-lakehouse-platform, reading/writing ADLS Gen2 paths. Paths
# MAGIC are function arguments so this is testable locally — see tests/.

# COMMAND ----------

from pyspark.sql import DataFrame, SparkSession
from pyspark.sql import functions as F

STORAGE_ACCOUNT = "hotelplatform"
SILVER_BOOKINGS_PATH = f"abfss://silver@{STORAGE_ACCOUNT}.dfs.core.windows.net/bookings"
SILVER_GUESTS_PATH = f"abfss://silver@{STORAGE_ACCOUNT}.dfs.core.windows.net/guests"
GOLD_MART_REVENUE_PATH = f"abfss://gold@{STORAGE_ACCOUNT}.dfs.core.windows.net/marts/revenue"
GOLD_MART_OCCUPANCY_PATH = f"abfss://gold@{STORAGE_ACCOUNT}.dfs.core.windows.net/marts/occupancy"
GOLD_MART_GUEST_METRICS_PATH = f"abfss://gold@{STORAGE_ACCOUNT}.dfs.core.windows.net/marts/guest_metrics"


def build_mart_revenue(
    spark: SparkSession,
    silver_path: str = SILVER_BOOKINGS_PATH,
    gold_path: str = GOLD_MART_REVENUE_PATH,
) -> DataFrame:
    bookings = spark.read.format("delta").load(silver_path)

    mart = (
        bookings.withColumn("booking_date", F.to_date("checkin_ts"))
        .groupBy("hotel_id", "booking_date")
        .agg(
            F.sum("net_amount").alias("total_revenue"),
            F.count("*").alias("booking_count"),
            F.round(F.avg("net_amount"), 2).alias("avg_booking_value"),
        )
    )
    mart.write.format("delta").mode("overwrite").save(gold_path)
    return mart


def build_mart_occupancy(
    spark: SparkSession,
    silver_path: str = SILVER_BOOKINGS_PATH,
    gold_path: str = GOLD_MART_OCCUPANCY_PATH,
) -> DataFrame:
    """One actual room, not a room *category* — the source has no separate
    category field, same note as the other two projects in this set."""
    bookings = spark.read.format("delta").load(silver_path)

    stays = (
        bookings.withColumn("stay_start", F.to_date("checkin_ts"))
        .withColumn("stay_end", F.to_date("checkout_ts"))
        .where(F.col("stay_end") > F.col("stay_start"))
        .withColumn(
            "occupancy_date",
            F.explode(
                F.sequence(
                    F.col("stay_start"),
                    F.date_sub(F.col("stay_end"), 1),
                    F.expr("interval 1 day"),
                )
            ),
        )
    )
    mart = stays.groupBy("hotel_id", "occupancy_date", "room").agg(
        F.count("*").alias("occupied_room_nights")
    )
    mart.write.format("delta").mode("overwrite").save(gold_path)
    return mart


GUEST_METRICS_QUERY = """
    select
        b.guest_key,
        min(g.guest_name)           as guest_name,
        count(distinct b.hotel_id)  as hotels_visited,
        count(*)                    as total_bookings,
        sum(b.nights)                as total_nights,
        round(sum(b.net_amount), 2)  as lifetime_value,
        count(*) > 1                 as is_repeat_guest
    from bookings b
    inner join (select distinct guest_key, guest_name from guests) g
        on g.guest_key = b.guest_key
    group by b.guest_key
"""


def build_mart_guest_metrics(
    spark: SparkSession,
    bookings_path: str = SILVER_BOOKINGS_PATH,
    guests_path: str = SILVER_GUESTS_PATH,
    gold_path: str = GOLD_MART_GUEST_METRICS_PATH,
) -> DataFrame:
    spark.read.format("delta").load(bookings_path).createOrReplaceTempView("bookings")
    spark.read.format("delta").load(guests_path).createOrReplaceTempView("guests")

    mart = spark.sql(GUEST_METRICS_QUERY)
    mart.write.format("delta").mode("overwrite").save(gold_path)
    return mart


# COMMAND ----------

if "dbutils" in dir():
    build_mart_revenue(spark)  # noqa: F821
    build_mart_occupancy(spark)  # noqa: F821
    build_mart_guest_metrics(spark)  # noqa: F821
