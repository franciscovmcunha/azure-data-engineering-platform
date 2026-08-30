"""Tests for databricks/notebooks/bronze_to_silver.py — run against a
local SparkSession and synthetic fixture files, never against data/raw/.
"""

from tests.fixtures import load_notebook, write_bookings_csv, write_guests_csv


def test_clean_bookings_types_and_dedupes_across_hotels(spark, tmp_path):
    bronze_root = tmp_path / "bronze"
    for hotel, name in [("hotel_a", "Jane Doe"), ("hotel_b", "John Roe")]:
        booking_dir = bronze_root / hotel / "bookings"
        booking_dir.mkdir(parents=True)
        write_bookings_csv(booking_dir / "bookings.csv", rows=[{"Nº": "1/2026", "Hóspede": name}])

    nb = load_notebook("bronze_to_silver.py")
    silver = nb.clean_bookings(
        spark,
        bronze_root=str(bronze_root),
        silver_path=str(tmp_path / "silver_bookings"),
    )

    assert silver.count() == 2
    assert {row["hotel_id"] for row in silver.collect()} == {"hotel_a", "hotel_b"}
    assert "guest_key" in silver.columns
    row = silver.where(silver.hotel_id == "hotel_a").collect()[0]
    assert row["net_amount"] == 150.00


def test_clean_guests_strips_title_for_guest_key(spark, tmp_path):
    bronze_root = tmp_path / "bronze"
    guests_dir = bronze_root / "hotel_a" / "guests"
    guests_dir.mkdir(parents=True)
    write_guests_csv(guests_dir / "guests.csv", rows=[{"Nome Cliente": "Sr. Silva"}])

    nb = load_notebook("bronze_to_silver.py")
    silver = nb.clean_guests(
        spark,
        bronze_root=str(bronze_root),
        silver_path=str(tmp_path / "silver_guests"),
    )

    assert silver.collect()[0]["guest_key"] == "silva"
