# Power BI report — specification

## Data source

Connects to Azure SQL's `serving` views (`sql/serving/create_views.sql`) via
DirectQuery — reports always reflect the latest gold-layer refresh without a separate
Power BI-side import schedule to keep in sync.

## Pages

| Page | Built from | Shows |
|---|---|---|
| Revenue | `vw_revenue` | Revenue by hotel and date, trended |
| Occupancy | `vw_occupancy` | Occupancy % by hotel, date, room category |
| Guest metrics | `vw_guest_metrics` | Repeat-guest rate, recency distribution |

## Why DirectQuery over Import here

Gold-layer marts already represent pre-aggregated, analysis-ready data — DirectQuery
avoids a second copy of that same data living inside the Power BI service, at the
cost of query performance depending on Azure SQL rather than Power BI's own cache.
For this project's data volumes, that trade-off favors DirectQuery's simpler
freshness story.
