# 0001 — Use Data Factory for orchestration, keep transformation in Databricks

## Context
Azure Data Factory can move data and can also run limited transformations itself
(Data Flows). This pipeline needs both ingestion orchestration and the same
bronze/silver/gold transformation logic already built for the other two projects in
this set.

## Decision
Data Factory is responsible only for orchestration — triggering ingestion, moving
files into ADLS Gen2, and kicking off the Databricks notebooks. All transformation
logic lives in Databricks notebooks, not in ADF Data Flows.

## Why
Splitting transformation logic across two different tools (some in ADF Data Flows,
some in Databricks notebooks) would mean maintaining the same bronze/silver/gold
logic in two different systems with two different debugging experiences. Keeping ADF
to orchestration only means the transformation logic developed for
`hospitality-data-platform` and `hospitality-lakehouse-platform` can be reused here
directly instead of being rebuilt in a different tool.

## Trade-off accepted
Every pipeline run has a Data Factory hop before anything actually happens in
Databricks — a small amount of orchestration overhead, accepted in exchange for one
place transformation logic lives, not two.
