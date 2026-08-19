# Key Vault secret references

One row per secret this platform depends on — the name here is what every linked
service, notebook, and script references; the value itself lives only in Key Vault.

| Secret name | Used by | Purpose |
|---|---|---|
| `adls-account-key` | ADF linked service, Databricks notebooks | ADLS Gen2 access |
| `databricks-pat` | ADF linked service | Trigger Databricks notebooks from a pipeline |
| `azure-sql-connection-string` | `sql/serving/create_views.sql` deployment, Power BI gateway | Serving layer access |

No value belongs in this file — this is a directory of secret *names*, not secrets.
