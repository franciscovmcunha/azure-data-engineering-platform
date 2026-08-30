# Key Vault secret references

One row per secret this platform depends on — the name here is what every linked
service, notebook, and script references; the value itself lives only in Key Vault.

| Secret name | Used by | Purpose |
|---|---|---|
| `adls-account-key` | ADF linked service, Databricks notebooks | ADLS Gen2 access |
| `databricks-pat` | ADF linked service | Trigger Databricks notebooks from a pipeline |
| `azure-sql-connection-string` | `sql/serving/create_views.sql` deployment, Power BI gateway, `ingest_sap_hana_to_adls`'s watermark lookup/update | Serving layer + pipeline watermark access |
| `on-prem-file-share-user` / `on-prem-file-share-password` | ADF linked service (`ls_on_prem_file_share`) | Reads hotel PMS export files before `CopyToBronze` lands them in ADLS |
| `sap-hana-adf-reader-password` | ADF linked service (`ls_sap_hana`) | Read-only SAP HANA access for `ingest_sap_hana_to_adls` — see `docs/decisions/0003-sap-hana-as-a-source.md` |

No value belongs in this file — this is a directory of secret *names*, not secrets.
