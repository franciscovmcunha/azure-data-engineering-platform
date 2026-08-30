# Storage layout — ADLS Gen2

## Containers

One container per medallion layer, matching the same bronze/silver/gold split used
across every project in this set:

```
adls://<storage-account>/
├── bronze/
│   ├── hotels/<hotel_id>/{bookings,guests}/<ingestion_date>/
│   └── sap/<table_name>/<ingestion_date>/          (see decisions/0003-sap-hana-as-a-source.md)
├── silver/
│   └── {bookings,guests}/<run_date>/
└── gold/
    └── marts/{revenue,occupancy,guest_metrics}/<run_date>/
```

## Why containers, not folders in one container

ADLS Gen2 access policies (and lifecycle management rules — e.g. moving old bronze
data to cool storage) are set at the container level. Splitting bronze/silver/gold
into separate containers means a retention or access policy for raw data doesn't have
to be expressed as a folder-path exception inside a policy meant for the whole
account — it's just the policy on that one container.

## Why partitioned by ingestion/run date under each layer

Matches the partitioning already used in `hospitality-data-platform` and
`hospitality-lakehouse-platform` — Data Factory's copy activity and Databricks' reads
both benefit from a consistent, predictable partition scheme regardless of which
Azure service is touching the data at that point.
