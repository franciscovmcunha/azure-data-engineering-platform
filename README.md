# Azure Data Engineering Platform

A cloud-native version of the same medallion pipeline
([hospitality-data-platform](https://github.com/franciscovmcunha/hospitality-data-platform),
[hospitality-lakehouse-platform](https://github.com/franciscovmcunha/hospitality-lakehouse-platform)),
built on Microsoft Azure rather than a self-managed Spark cluster or a single
Databricks workspace — the shape a hotel network's data platform takes once ingestion,
storage, processing, secrets, and BI all need to live in one governed cloud
subscription instead of a collection of separately-run pieces.

## Where each piece of Azure fits

```
On-prem / source files
        │  Azure Data Factory (orchestration)
        ▼
   ADLS Gen2  ── bronze / silver / gold containers
        │  Azure Databricks (processing)
        ▼
    Azure SQL  ── serving layer
        │
     Power BI  ── reporting

Azure Key Vault ── secrets for every hop above, never a connection string in code
```

Data Factory's job stops at "get files into ADLS Gen2 and trigger Databricks" — it
does not transform anything itself. Databricks does the actual bronze/silver/gold
processing, same as the other two projects in this set. Azure SQL exists only to
serve the gold layer to tools (Power BI) that expect a relational endpoint, not as a
processing layer.

## What's in this repo

| Doc | Covers |
|---|---|
| [`storage_layout.md`](docs/storage_layout.md) | The ADLS Gen2 container/folder structure |
| [`security.md`](docs/security.md) | How every credential is retrieved from Key Vault, never hardcoded |
| [`serving_layer.md`](docs/serving_layer.md) | What's exposed through Azure SQL and Power BI, and why |
| [`decisions/`](docs/decisions/) | Short ADRs for the trade-offs that mattered most |

## Stack

Azure Data Factory, ADLS Gen2, Azure Databricks, Azure SQL, Azure Key Vault, Power BI.

## Status

Pipeline/dataset/linked-service definitions and notebook interfaces are in place;
this is infrastructure-as-config against a real Azure subscription, so "running" it
means deploying these definitions to a subscription, not running a script locally —
see [`security.md`](docs/security.md) for how credentials are meant to be supplied
when that happens.

---

Source data is the same real hotel booking/guest exports used in the other two
projects in this set, kept locally under `data/raw/` and never committed here either.
