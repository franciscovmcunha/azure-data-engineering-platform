-- Tracks the high-water mark per incrementally-loaded source table, so
-- adf/pipelines/ingest_sap_hana_to_adls.json only pulls rows changed since
-- the last successful run instead of re-extracting the whole SAP HANA
-- table every time. See docs/decisions/0003-sap-hana-as-a-source.md.

CREATE TABLE serving.watermarks (
    table_name      NVARCHAR(128) NOT NULL PRIMARY KEY,
    high_watermark  DATETIME2     NOT NULL,
    updated_at      DATETIME2     NOT NULL DEFAULT SYSUTCDATETIME()
);
GO
