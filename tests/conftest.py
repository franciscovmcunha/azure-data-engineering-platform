"""Shared pytest fixtures — a local, Delta-enabled SparkSession standing in
for the Databricks runtime the notebooks in databricks/notebooks/ actually
run on. No real Azure storage account; local filesystem paths stand in for
`abfss://...` throughout tests/.
"""

import shutil
import tempfile

import pytest
from delta import configure_spark_with_delta_pip
from pyspark.sql import SparkSession


@pytest.fixture(scope="session")
def spark():
    warehouse_dir = tempfile.mkdtemp(prefix="azure-platform-tests-warehouse-")

    builder = (
        SparkSession.builder.master("local[2]")
        .appName("azure-data-engineering-platform-tests")
        .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension")
        .config(
            "spark.sql.catalog.spark_catalog",
            "org.apache.spark.sql.delta.catalog.DeltaCatalog",
        )
        .config("spark.sql.warehouse.dir", warehouse_dir)
        .config("spark.ui.enabled", "false")
    )
    session = configure_spark_with_delta_pip(builder).getOrCreate()

    yield session

    session.stop()
    shutil.rmtree(warehouse_dir, ignore_errors=True)
