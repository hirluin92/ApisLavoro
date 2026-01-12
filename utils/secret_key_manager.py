import json
from services.storage import a_get_blob_content_from_container
from aiocache import cached
from models.configurations.keyvault import KeyVaultSettings
from azure.keyvault.secrets.aio import SecretClient
from azure.identity.aio import DefaultAzureCredential
import re
from typing import Tuple, Dict, Optional

@cached(ttl=600)  # Cache con un Time-To-Live (TTL) di 600 secondi
async def a_get_config_for_source(source_identifier: str) -> Dict[str, Optional[str]]:
    """
    Recupera configurazione completa per il source_identifier dal secretmap.json.
    
    Returns:
        dict con:
        - 'secret': str (chiave API dal KeyVault, o None se Key Vault fallisce)
        - 'model': str | None (opzionale, se presente nel JSON)
        - 'api_version': str | None (opzionale, legge "version" o "api_version" dal JSON)
    
    Raises:
        ValueError: se source_identifier non trovato nel JSON
    """
    kv_settings = KeyVaultSettings()
    # Recupero la mappatura delle chiavi PRIMA di provare il Key Vault
    # Così possiamo usare model/version anche se il Key Vault fallisce
    file_content = await a_get_blob_content_from_container(kv_settings.secret_map_container_name, kv_settings.secret_map_file_name)
    map = json.loads(file_content)

    # Log per debug: verifica che il JSON sia stato letto
    import logging
    logger = logging.getLogger(__name__)
    logger.info(f"🔍 Reading secretmap.json: found {len(map)} entries")
    
    # Verifica se source_identifier esiste nel JSON
    found_item = None
    for item in map:
        if item.get("source_identifier") == source_identifier:
            found_item = item
            logger.info(f"✅ Found source_identifier '{source_identifier}' in secretmap.json")
            break
    
    if not found_item:
        raise ValueError(f"no source identifier found for '{source_identifier}' in secretmap.json")

    # Estraggo model e version dal JSON (anche se il Key Vault fallisce)
    api_version = found_item.get("version") or found_item.get("api_version")
    model = found_item.get("model")
    
    logger.info(f"📦 Config from JSON for '{source_identifier}': model={model}, version={api_version}")

    # Prova a recuperare il secret dal Key Vault
    secret = None
    try:
        # Estraggo il Key Vault URL dal JSON
        keyvault_url = found_item["secret"]
        # Estraggo il vault URL dall'URL del secret
        from urllib.parse import urlparse
        parsed_url = urlparse(keyvault_url)
        vault_url_from_json = f"{parsed_url.scheme}://{parsed_url.netloc}"
        
        # Usa il Key Vault URL dal JSON, non quello dalle settings
        # (perché ogni source_identifier può avere un Key Vault diverso)
        credential = DefaultAzureCredential()
        kv_client = SecretClient(vault_url=vault_url_from_json, credential=credential)

        # Cerco la chiave che ho ricevuto
        async with kv_client:
            # Estraggo il secret name dall'url
            _, secret_name, version = extract_keyvault_info(keyvault_url)
            # Recupero il secret
            secret_obj = await kv_client.get_secret(secret_name, version)
            
            if secret_obj and secret_obj.value:
                secret = secret_obj.value
                logger.info(f"✅ Secret retrieved from Key Vault for '{source_identifier}'")
            else:
                raise ValueError(f"An empty secret found for {source_identifier}")
                
    except Exception as kv_error:
        # Key Vault fallito, ma abbiamo comunque model/version dal JSON
        logger.warning(f"⚠️ Key Vault failed for '{source_identifier}': {type(kv_error).__name__}. Will use model/version from JSON, but secret must come from fallback.")
        secret = None  # Il chiamante dovrà gestire il fallback del secret
    
    return {
        "secret": secret,  # None se Key Vault fallisce
        "model": model,  # Dal JSON, anche se Key Vault fallisce
        "api_version": api_version  # Dal JSON, anche se Key Vault fallisce
    }


@cached(ttl=600)  # Cache con un Time-To-Live (TTL) di 600 secondi
async def a_get_secret_key(source_identifier: str) -> str:
    """
    Retrocompatibilità: ritorna solo il secret (chiave API).
    Internamente usa a_get_config_for_source.
    """
    config = await a_get_config_for_source(source_identifier)
    return config["secret"]


def extract_keyvault_info(input_string: str) -> Tuple[str, str, str]:
    pattern = r"https:\/\/(?P<keyvault_name>[A-z0-9-]+)\.vault.azure.net\/secrets\/(?P<secret_name>[A-z0-9-]+)(\/(?P<version>[A-z0-9]+))?"
    match = re.search(pattern, input_string)
    
    if match:
        keyvault_name = match.group('keyvault_name')
        secret_name = match.group('secret_name')
        # opzionale la version
        version = match.group('version') if match.group('version') else None  
        return keyvault_name, secret_name, version
    else:
        raise ValueError("Error extracting data from keyvault url")