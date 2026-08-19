-- Azure SQL views over the gold layer (accessed via external tables /
-- Data Factory copy activity) — the only interface Power BI reads from.
-- See docs/serving_layer.md for why a view, not the raw gold table.

-- TODO: implement
-- CREATE VIEW serving.vw_revenue AS SELECT * FROM gold.mart_revenue;
-- CREATE VIEW serving.vw_occupancy AS SELECT * FROM gold.mart_occupancy;
-- CREATE VIEW serving.vw_guest_metrics AS SELECT * FROM gold.mart_guest_metrics;
