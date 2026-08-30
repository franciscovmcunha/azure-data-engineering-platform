"""Tests for databricks/notebooks/silver_to_gold.py — run against local
Delta tables built from synthetic fixture files, never against data/raw/.
"""

from tests.fixtures import load_notebook, write_bookings_csv, write_guests_csv


def _build_silver(spark, tmp_path):
    bronze_root = tmp_path / "bronze"
    booking_dir = bronze_root / "hotel_a" / "bookings"
    guests_dir = bronze_root / "hotel_a" / "guests"
    booking_dir.mkdir(parents=True)
    guests_dir.mkdir(parents=True)
    write_bookings_csv(booking_dir / "bookings.csv", rows=[
        {"Nº": "1/2026", "Hóspede": "Jane Doe", "Chegada": "10/01/2026 14:00", "Valor Liquido": "100,00"},
        {"Nº": "2/2026", "Hóspede": "Jane Doe", "Chegada": "20/02/2026 14:00", "Valor Liquido": "80,00"},
    ])
    write_guests_csv(guests_dir / "guests.csv", rows=[{"Id": "1", "Nome Cliente": "Jane Doe"}])

    bronze_nb = load_notebook("bronze_to_silver.py")
    silver_bookings_path = str(tmp_path / "silver_bookings")
    silver_guests_path = str(tmp_path / "silver_guests")
    bronze_nb.clean_bookings(spark, bronze_root=str(bronze_root), silver_path=silver_bookings_path)
    bronze_nb.clean_guests(spark, bronze_root=str(bronze_root), silver_path=silver_guests_path)
    return silver_bookings_path, silver_guests_path


def test_mart_revenue_totals_match_silver(spark, tmp_path):
    silver_bookings_path, _ = _build_silver(spark, tmp_path)
    gold_nb = load_notebook("silver_to_gold.py")

    gold = gold_nb.build_mart_revenue(
        spark, silver_path=silver_bookings_path, gold_path=str(tmp_path / "gold_revenue")
    )

    assert gold.agg({"total_revenue": "sum"}).collect()[0][0] == 180.00
    assert gold.count() == 2  # two distinct booking dates


def test_mart_guest_metrics_flags_repeat_guest(spark, tmp_path):
    silver_bookings_path, silver_guests_path = _build_silver(spark, tmp_path)
    gold_nb = load_notebook("silver_to_gold.py")

    gold = gold_nb.build_mart_guest_metrics(
        spark,
        bookings_path=silver_bookings_path,
        guests_path=silver_guests_path,
        gold_path=str(tmp_path / "gold_guest_metrics"),
    )
    row = gold.collect()[0]

    assert gold.count() == 1
    assert row["total_bookings"] == 2
    assert row["is_repeat_guest"] is True
