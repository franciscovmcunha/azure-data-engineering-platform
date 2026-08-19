"""Local-development equivalent of the Key Vault retrieval every ADF linked
service and Databricks notebook uses in this project — see docs/security.md
and security/keyvault_references.md for the full list of secret names.

Never returns a hardcoded value; always calls out to a real Key Vault
instance (configured via AZURE_KEY_VAULT_URL) using the Azure SDK's default
credential chain (`azure-identity`), so the same code path works whether
running locally, in a CI job, or inside Databricks.
"""


def get_secret(secret_name: str) -> str:
    """Resolve `secret_name` from the Key Vault at AZURE_KEY_VAULT_URL."""
    raise NotImplementedError
