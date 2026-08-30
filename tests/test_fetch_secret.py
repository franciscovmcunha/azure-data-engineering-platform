"""Tests for security/fetch_secret.py — the Azure SDK client is mocked, no
real Key Vault or Azure credentials needed.
"""

from unittest.mock import MagicMock, patch

import pytest

import security.fetch_secret as fetch_secret_module
from security.fetch_secret import get_secret


def test_get_secret_calls_keyvault_client(monkeypatch):
    monkeypatch.setenv("AZURE_KEY_VAULT_URL", "https://fake-vault.vault.azure.net/")
    fetch_secret_module._client = None  # reset the module-level singleton

    mock_secret = MagicMock()
    mock_secret.value = "resolved-value"
    mock_client = MagicMock()
    mock_client.get_secret.return_value = mock_secret

    with (
        patch("security.fetch_secret.SecretClient", return_value=mock_client),
        patch("security.fetch_secret.DefaultAzureCredential"),
    ):
        result = get_secret("adls-account-key")

    assert result == "resolved-value"
    mock_client.get_secret.assert_called_once_with("adls-account-key")


def test_raises_without_vault_url(monkeypatch):
    monkeypatch.delenv("AZURE_KEY_VAULT_URL", raising=False)
    fetch_secret_module._client = None

    with pytest.raises(RuntimeError, match="AZURE_KEY_VAULT_URL"):
        get_secret("adls-account-key")
