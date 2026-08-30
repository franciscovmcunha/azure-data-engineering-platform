# 0003 — SAP HANA as a second ingestion source, alongside the hotel PMS

## Context

Every source in this platform so far is hotel-operational data (PMS bookings/
guests). A hotel group of this size also runs its central finance/loyalty data
in SAP (SAP HANA / SAP BW on HANA), which is a completely separate system with
no relationship to the hotel PMS export files. Extracting from SAP into a data
lake is one of the most common enterprise integration patterns Azure Data
Factory exists for — it ships a native `SapHana` connector specifically for
this.

## Decision

`adf/linkedServices/sap_hana.json` and `adf/pipelines/ingest_sap_hana_to_adls.json`
add a second, independent ingestion path: an incremental extract (via a
watermark column, not a full table copy every run) from SAP HANA into the same
ADLS Gen2 bronze layer the PMS files land in, under `bronze/sap/<table>/`
rather than `bronze/hotels/<hotel_id>/`. The watermark itself lives in Azure
SQL (`serving.watermarks`) — the same database already serving Power BI,
reused here as a small piece of pipeline state rather than standing up a
separate metadata store for one table.

## Why incremental, not a full extract every run

A SAP HANA table backing finance/loyalty data is exactly the kind of table
that grows without bound and where a full-table extract gets slower every
month for no reason — a watermark-based incremental load is standard practice
for this connector, not something specific to this project.

## Trade-off accepted

The watermark advances to "now" after a successful extract rather than to the
actual maximum `last_changed_at` value pulled that run — simpler (no extra
lookup against the just-extracted data) at the cost of a small window where a
row changed after the extract started but before the watermark was written
could be picked up a run later than strictly necessary. Acceptable for a
daily batch job; would need revisiting for a near-real-time SLA.
