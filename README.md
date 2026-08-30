# Azure Data Engineering Platform

[![CI](https://github.com/franciscovmcunha/azure-data-engineering-platform/actions/workflows/ci.yml/badge.svg)](https://github.com/franciscovmcunha/azure-data-engineering-platform/actions/workflows/ci.yml)

A cloud-native version of the same medallion pipeline
([hospitality-data-platform](https://github.com/franciscovmcunha/hospitality-data-platform),
[hospitality-lakehouse-platform](https://github.com/franciscovmcunha/hospitality-lakehouse-platform)),
built on Microsoft Azure rather than a self-managed Spark cluster or a single
Databricks workspace. It's the shape a hotel network's data platform takes once
ingestion, storage, processing, secrets, and BI all need to live in one governed
cloud subscription instead of a collection of separately-run pieces, plus a second,
independent source: SAP HANA, feeding the same bronze layer as the hotel PMS.

## Where each piece of Azure fits

```mermaid
flowchart TD
    pms[("On-prem PMS<br/>file share")] -->|ADF Copy| bronze_hotels[(Bronze: hotels)]
    hana[("SAP HANA")] -->|ADF incremental Copy| bronze_sap[(Bronze: sap)]

    bronze_hotels --> silver[(Silver Delta)]
    bronze_sap --> silver

    silver --> gold[(Gold Delta)]
    gold -->|ADF Copy| sql[(Azure SQL<br/>serving views)]
    sql --> pbi["Power BI<br/>DirectQuery"]

    kv["Azure Key Vault<br/>every credential above"] -.-> pms
    kv -.-> hana
    kv -.-> sql
```

Data Factory's job stops at "get files/rows into ADLS Gen2 and trigger Databricks":
it does not transform anything itself. Databricks does the actual bronze → silver →
gold processing, same as the other two projects in this set. Azure SQL exists only
to serve the gold layer to tools (Power BI) that expect a relational endpoint, not
as a processing layer.

## Two ingestion sources into one bronze layer

The hotel PMS (CSV, on-prem file share) and SAP HANA (a live database, incremental
extract via a watermark) are structurally different sources, ingested through
different ADF pipelines (`pl_ingest_to_adls`, `pl_ingest_sap_hana_to_adls`) and
landing in different bronze paths (`bronze/hotels/...`, `bronze/sap/...`), but both
converge on the same Databricks bronze-to-silver step. See
[`docs/decisions/0003-sap-hana-as-a-source.md`](docs/decisions/0003-sap-hana-as-a-source.md)
for why SAP HANA is here at all, and why the extract is incremental.

## What's in this repo

| Doc | Covers |
|---|---|
| [`storage_layout.md`](docs/storage_layout.md) | The ADLS Gen2 container/folder structure |
| [`security.md`](docs/security.md) | How every credential is retrieved from Key Vault, never hardcoded |
| [`serving_layer.md`](docs/serving_layer.md) | What's exposed through Azure SQL and Power BI, and why |
| [`decisions/`](docs/decisions/) | Short ADRs for the trade-offs that mattered most |

## Stack

Azure Data Factory, ADLS Gen2, Azure Databricks, Azure SQL, Azure Key Vault, SAP
HANA, Power BI.

## What's actually testable outside Azure, and what isn't

Every `adf/**/*.json` and `resources/**/*.yml` file here is infra-as-config for
services (Data Factory, Unity Catalog equivalents, a live SAP HANA instance) that
only exist inside a real Azure subscription. They're validated for JSON correctness
in CI, not executed.

`databricks/notebooks/bronze_to_silver.py` and `silver_to_gold.py` are plain
PySpark + Delta Lake, though, same as the other two projects in this set: no
Databricks workspace needed to run their logic, just `pyspark` + `delta-spark`
locally. `security/fetch_secret.py` is tested against a mocked Key Vault client
rather than a live one.

## Running this project

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

pytest tests/ -v
```

## Status

The Databricks notebooks and `security/fetch_secret.py` are fully implemented and
tested: 6 pytest tests pass locally (mocked Key Vault, synthetic bronze fixtures),
and the notebook logic was additionally verified against the real hotel dataset
shared with the other two projects in this set (40,469 bookings and 21,973
deduplicated guests through silver, all three gold marts built). Every ADF
pipeline/dataset/linked-service definition is complete and internally consistent
(inputs and outputs wired correctly, every secret routed through Key Vault) but,
like the Unity Catalog and Lakeflow Jobs equivalents in
`hospitality-lakehouse-platform`, unverified beyond that: "running" this half of
the repo means deploying it to a real Azure subscription with a live SAP HANA
instance and PMS file share, not running a script locally.

---

Source data is the same real hotel booking/guest exports used in the other two
projects in this set, kept locally under `data/raw/` and never committed here
either.

---

**Francisco Cunha** · Data Engineer / Analytics Engineer · [LinkedIn](https://linkedin.com/in/franciscovmcunha)
