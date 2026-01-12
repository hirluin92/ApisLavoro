import pytest
from unittest.mock import AsyncMock, MagicMock
from utils.secret_key_manager import a_get_secret_key, a_get_config_for_source, extract_keyvault_info  
import json
 
 
@pytest.mark.asyncio
async def test_a_get_secret_key(mocker):
    a_get_secret_key_cache = a_get_secret_key.cache
    await a_get_secret_key_cache.clear()

    # Mocking the KeyVaultSettings
    mock_kv_settings = mocker.patch('utils.secret_key_manager.KeyVaultSettings', autospec=True)
    mock_kv_settings.return_value.secret_map_container_name = 'container'
    mock_kv_settings.return_value.secret_map_file_name = 'file'
    mock_kv_settings.return_value.url = 'https://vaultname.vault.azure.net/'

    # Mocking the blob content
    mock_get_blob_content = mocker.patch('utils.secret_key_manager.a_get_blob_content_from_container', new_callable=AsyncMock)
    mock_get_blob_content.return_value = json.dumps([{
        "source_identifier": "test_source",
        "secret": "https://vaultname.vault.azure.net/secrets/test_secret"
    }])

    # Mocking the Key Vault client
    mock_secret = MagicMock()
    mock_secret.value = 'secret_value'
    mock_kv_client = mocker.AsyncMock()
    mock_kv_client.get_secret.return_value = mock_secret

    # Mocking the DefaultAzureCredential
    mock_credential = mocker.patch('utils.secret_key_manager.DefaultAzureCredential', autospec=True)
    mock_credential.return_value = MagicMock()

    # Mocking the SecretClient
    mock_secret_client = mocker.patch('utils.secret_key_manager.SecretClient', autospec=True)
    mock_secret_client.return_value = mock_kv_client

    # Calling the function
    result = await a_get_secret_key('test_source')

    # Asserting the results
    assert result == 'secret_value'
 
@pytest.mark.asyncio
async def test_a_get_secret_key_no_source_identifier(mocker):

    a_get_secret_key_cache = a_get_secret_key.cache
    await a_get_secret_key_cache.clear()
    
    # Mocking the KeyVaultSettings
    mock_kv_settings = mocker.patch('utils.secret_key_manager.KeyVaultSettings', autospec=True)
    mock_kv_settings.return_value.secret_map_container_name = 'container'
    mock_kv_settings.return_value.secret_map_file_name = 'file'
    mock_kv_settings.return_value.url = 'https://vaultname.vault.azure.net/'
    
    # Mocking the blob content
    mock_get_blob_content = mocker.patch('utils.secret_key_manager.a_get_blob_content_from_container', new_callable=AsyncMock)
    mock_get_blob_content.return_value = json.dumps([])

    # Mocking the DefaultAzureCredential
    mock_credential = mocker.patch('utils.secret_key_manager.DefaultAzureCredential', autospec=True)
    mock_credential.return_value = MagicMock()

    # Mocking the SecretClient
    mock_secret_client = mocker.patch('utils.secret_key_manager.SecretClient', autospec=True)
    mock_secret_client.side_effect = ValueError

    # Calling the function and asserting it raises ValueError
    with pytest.raises(ValueError):
        await a_get_secret_key('test_source')
 
def test_extract_keyvault_info():
    url = "https://vaultname.vault.azure.net/secrets/test_secret/version"
    keyvault_name, secret_name, version = extract_keyvault_info(url)
    assert keyvault_name == "vaultname"
    assert secret_name == "test_secret"
    assert version == "version"

    url_no_version = "https://vaultname.vault.azure.net/secrets/test_secret"
    keyvault_name, secret_name, version = extract_keyvault_info(url_no_version)
    assert keyvault_name == "vaultname"
    assert secret_name == "test_secret"
    assert version == None

def test_extract_keyvault_info_invalid_url():
    with pytest.raises(Exception):
        extract_keyvault_info("invalid_url")

@pytest.mark.asyncio
async def test_a_get_config_with_model_and_version(mocker):
    """Test che legge model e api_version dal JSON"""
    a_get_config_for_source_cache = a_get_config_for_source.cache
    await a_get_config_for_source_cache.clear()

    # Mocking the KeyVaultSettings
    mock_kv_settings = mocker.patch('utils.secret_key_manager.KeyVaultSettings', autospec=True)
    mock_kv_settings.return_value.secret_map_container_name = 'container'
    mock_kv_settings.return_value.secret_map_file_name = 'file'
    mock_kv_settings.return_value.url = 'https://vaultname.vault.azure.net/'

    # Mocking the blob content con nuovi campi
    mock_get_blob_content = mocker.patch('utils.secret_key_manager.a_get_blob_content_from_container', new_callable=AsyncMock)
    mock_get_blob_content.return_value = json.dumps([{
        "source_identifier": "test_source",
        "secret": "https://vaultname.vault.azure.net/secrets/test_secret",
        "model": "gpt-4o",
        "api_version": "2024-08-01-preview"
    }])

    # Mocking the Key Vault client
    mock_secret = MagicMock()
    mock_secret.value = 'secret_value'
    mock_kv_client = mocker.AsyncMock()
    mock_kv_client.get_secret.return_value = mock_secret

    # Mocking the DefaultAzureCredential
    mock_credential = mocker.patch('utils.secret_key_manager.DefaultAzureCredential', autospec=True)
    mock_credential.return_value = MagicMock()

    # Mocking the SecretClient
    mock_secret_client = mocker.patch('utils.secret_key_manager.SecretClient', autospec=True)
    mock_secret_client.return_value = mock_kv_client

    # Calling the function
    result = await a_get_config_for_source('test_source')

    # Asserting the results
    assert result["secret"] == 'secret_value'
    assert result["model"] == "gpt-4o"
    assert result["api_version"] == "2024-08-01-preview"

@pytest.mark.asyncio
async def test_a_get_config_with_version_field(mocker):
    """Test che legge model e version (non api_version) dal JSON"""
    a_get_config_for_source_cache = a_get_config_for_source.cache
    await a_get_config_for_source_cache.clear()

    # Mocking the KeyVaultSettings
    mock_kv_settings = mocker.patch('utils.secret_key_manager.KeyVaultSettings', autospec=True)
    mock_kv_settings.return_value.secret_map_container_name = 'container'
    mock_kv_settings.return_value.secret_map_file_name = 'file'
    mock_kv_settings.return_value.url = 'https://vaultname.vault.azure.net/'

    # Mocking the blob content con campo "version" (nuovo formato)
    mock_get_blob_content = mocker.patch('utils.secret_key_manager.a_get_blob_content_from_container', new_callable=AsyncMock)
    mock_get_blob_content.return_value = json.dumps([{
        "source_identifier": "MS00987",
        "secret": "https://vaultname.vault.azure.net/secrets/test_secret",
        "model": "GPT4o",
        "version": "2024-05-13"
    }])

    # Mocking the Key Vault client
    mock_secret = MagicMock()
    mock_secret.value = 'secret_value'
    mock_kv_client = mocker.AsyncMock()
    mock_kv_client.get_secret.return_value = mock_secret

    # Mocking the DefaultAzureCredential
    mock_credential = mocker.patch('utils.secret_key_manager.DefaultAzureCredential', autospec=True)
    mock_credential.return_value = MagicMock()

    # Mocking the SecretClient
    mock_secret_client = mocker.patch('utils.secret_key_manager.SecretClient', autospec=True)
    mock_secret_client.return_value = mock_kv_client

    # Calling the function
    result = await a_get_config_for_source('MS00987')

    # Asserting the results
    assert result["secret"] == 'secret_value'
    assert result["model"] == "GPT4o"
    assert result["api_version"] == "2024-05-13"  # Legge "version" e lo mette in api_version

@pytest.mark.asyncio
async def test_a_get_config_without_optional_fields(mocker):
    """Test retrocompatibilità: JSON senza model/api_version"""
    a_get_config_for_source_cache = a_get_config_for_source.cache
    await a_get_config_for_source_cache.clear()

    # Mocking the KeyVaultSettings
    mock_kv_settings = mocker.patch('utils.secret_key_manager.KeyVaultSettings', autospec=True)
    mock_kv_settings.return_value.secret_map_container_name = 'container'
    mock_kv_settings.return_value.secret_map_file_name = 'file'
    mock_kv_settings.return_value.url = 'https://vaultname.vault.azure.net/'

    # Mocking the blob content SENZA nuovi campi
    mock_get_blob_content = mocker.patch('utils.secret_key_manager.a_get_blob_content_from_container', new_callable=AsyncMock)
    mock_get_blob_content.return_value = json.dumps([{
        "source_identifier": "old_source",
        "secret": "https://vaultname.vault.azure.net/secrets/old_secret"
        # NO model, NO api_version
    }])

    # Mocking the Key Vault client
    mock_secret = MagicMock()
    mock_secret.value = 'secret_value'
    mock_kv_client = mocker.AsyncMock()
    mock_kv_client.get_secret.return_value = mock_secret

    # Mocking the DefaultAzureCredential
    mock_credential = mocker.patch('utils.secret_key_manager.DefaultAzureCredential', autospec=True)
    mock_credential.return_value = MagicMock()

    # Mocking the SecretClient
    mock_secret_client = mocker.patch('utils.secret_key_manager.SecretClient', autospec=True)
    mock_secret_client.return_value = mock_kv_client

    # Calling the function
    result = await a_get_config_for_source('old_source')

    # Asserting the results
    assert result["secret"] == 'secret_value'
    assert result["model"] is None  # Fallback gestito nel service
    assert result["api_version"] is None

@pytest.mark.asyncio
async def test_a_get_config_no_source_identifier(mocker):
    """Test che solleva ValueError se source_identifier non trovato"""
    a_get_config_for_source_cache = a_get_config_for_source.cache
    await a_get_config_for_source_cache.clear()

    # Mocking the KeyVaultSettings
    mock_kv_settings = mocker.patch('utils.secret_key_manager.KeyVaultSettings', autospec=True)
    mock_kv_settings.return_value.secret_map_container_name = 'container'
    mock_kv_settings.return_value.secret_map_file_name = 'file'
    mock_kv_settings.return_value.url = 'https://vaultname.vault.azure.net/'

    # Mocking the blob content vuoto
    mock_get_blob_content = mocker.patch('utils.secret_key_manager.a_get_blob_content_from_container', new_callable=AsyncMock)
    mock_get_blob_content.return_value = json.dumps([])

    # Mocking the DefaultAzureCredential
    mock_credential = mocker.patch('utils.secret_key_manager.DefaultAzureCredential', autospec=True)
    mock_credential.return_value = MagicMock()

    # Mocking the SecretClient
    mock_secret_client = mocker.patch('utils.secret_key_manager.SecretClient', autospec=True)
    mock_secret_client.return_value = mocker.AsyncMock()

    # Calling the function and asserting it raises ValueError
    with pytest.raises(ValueError, match="no source identifier found"):
        await a_get_config_for_source('nonexistent_source')
