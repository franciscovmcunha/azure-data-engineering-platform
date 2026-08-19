# Security — secrets via Key Vault, never in code or config

## The rule

No connection string, API key, or password appears in any pipeline JSON, notebook,
or script in this repository — not even as a placeholder that looks like a real
value. Every credential is a reference to an Azure Key Vault secret, resolved at
runtime by whichever service needs it.

## How each service resolves a secret

| Service | Mechanism |
|---|---|
| Azure Data Factory | A Key Vault-backed linked service (`adf/linkedServices/key_vault.json`) — other linked services (ADLS Gen2, Azure SQL) reference secrets through it instead of storing values inline |
| Azure Databricks | A Databricks secret scope backed by the same Key Vault — notebooks call `dbutils.secrets.get(...)`, never `os.environ` with a literal value |
| Local development | [`security/fetch_secret.py`](../security/fetch_secret.py) — the same retrieval pattern, usable outside of ADF/Databricks for local testing against a dev Key Vault |

## Why this matters more here than in the other projects in this set

The other two projects in this collection run against a local Spark session or a
single Databricks workspace with a narrower blast radius. This project's pipelines
run inside a full Azure subscription with multiple services trusting each other —
a leaked credential here has a wider reach, which is exactly why centralizing secret
access through one Key Vault, with one place to rotate or revoke a credential, matters
more.
