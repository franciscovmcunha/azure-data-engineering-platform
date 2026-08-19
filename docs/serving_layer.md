# Serving layer — Azure SQL and Power BI

## Why Azure SQL exists at all

Gold-layer data already lives in ADLS Gen2 as Delta/Parquet, queryable directly by
Databricks. Azure SQL exists for the consumers that don't speak that language —
Power BI's import/DirectQuery connectors, and any future tool that expects a plain
relational endpoint rather than a lakehouse client. `sql/serving/create_views.sql`
defines exactly the views exposed this way — never a full mirror of every gold table,
only what a reporting tool actually needs.

## Why Power BI reads views, not raw gold tables

A view is a stable contract: gold table columns can be renamed or restructured as the
underlying pipeline evolves, and the view can be updated once to keep the same shape
Power BI already expects — versus every report breaking the day a gold table's column
changes. See [`powerbi/report_spec.md`](../powerbi/report_spec.md) for what the
reporting layer actually shows.
