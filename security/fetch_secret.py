"""Local-development equivalent of the Key Vault retrieval every ADF linked
service and Databricks notebook uses in this project — see docs/security.md
and security/keyvault_references.md for the full list of secret names.

Never returns a hardcoded value; always calls out to a real Key Vault
instance (configured via AZURE_KEY_VAULT_URL) using the Azure SDK's default
credential chain (`azure-identity`), so the same code path works whether
running locally, in a CI job, or inside Databricks.
"""

import os

from azure.identity import DefaultAzureCredential
from azure.keyvault.secrets import SecretClient

_client = None


def _get_client() -> SecretClient:
    global _client
    if _client is None:
        vault_url = os.environ.get("AZURE_KEY_VAULT_URL")
        if not vault_url:
            raise RuntimeError("AZURE_KEY_VAULT_URL environment variable is not configured")
        _client = SecretClient(vault_url=vault_url, credential=DefaultAzureCredential())
    return _client


def get_secret(secret_name: str) -> str:
    """Resolve `secret_name` from the Key Vault at AZURE_KEY_VAULT_URL."""
    return _get_client().get_secret(secret_name).value
