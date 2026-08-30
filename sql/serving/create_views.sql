-- Azure SQL views over the gold layer (accessed via external tables /
-- Data Factory copy activity) — the only interface Power BI reads from.
-- See docs/serving_layer.md for why a view, not the raw gold table.
--
-- gold.mart_* are ordinary Azure SQL tables here, kept in sync by an ADF
-- copy activity reading Delta/Parquet from ADLS Gen2 gold — the views
-- exist so Power BI's contract (vw_revenue, vw_occupancy,
-- vw_guest_metrics) never has to change even if a gold table's own
-- columns are renamed or restructured upstream.

CREATE OR ALTER VIEW serving.vw_revenue AS
SELECT
    hotel_id,
    booking_date,
    total_revenue,
    booking_count,
    avg_booking_value
FROM gold.mart_revenue;
GO

CREATE OR ALTER VIEW serving.vw_occupancy AS
SELECT
    hotel_id,
    occupancy_date,
    room,
    occupied_room_nights
FROM gold.mart_occupancy;
GO

CREATE OR ALTER VIEW serving.vw_guest_metrics AS
SELECT
    guest_key,
    guest_name,
    hotels_visited,
    total_bookings,
    total_nights,
    lifetime_value,
    is_repeat_guest
FROM gold.mart_guest_metrics;
GO
