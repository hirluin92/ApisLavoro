"""
Script di verifica per testare che l'header deployment-model funziona correttamente.
Questo script può essere eseguito manualmente per verificare la funzionalità.
"""

import requests
import json

# Configurazione
BASE_URL = "http://localhost:7071/api/completion"  # Modifica se necessario
CALLER_SERVICE = "test-service"  # Modifica con un caller-service valido

def test_with_deployment_model_header():
    """Test con header deployment-model"""
    print("=" * 60)
    print("TEST 1: Richiesta CON header 'deployment-model'")
    print("=" * 60)
    
    headers = {
        "Content-Type": "application/json",
        "caller-service": CALLER_SERVICE,
        "deployment-model": "GPT4.1-mini"  # Header specificato
    }
    
    body = {
        "prompt_id": "test-prompt-id",  # Modifica con un prompt_id valido
        "llm_model_id": "OPENAI",
        "placeholder_values": {}
    }
    
    try:
        response = requests.post(BASE_URL, headers=headers, json=body)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text}")
        
        if response.status_code == 200:
            print("✅ Richiesta completata con successo!")
            print("📌 Verifica nei log che viene usato 'GPT4.1-mini'")
        else:
            print(f"❌ Errore: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Errore nella richiesta: {e}")


def test_without_deployment_model_header():
    """Test senza header deployment-model (usa variabile d'ambiente)"""
    print("\n" + "=" * 60)
    print("TEST 2: Richiesta SENZA header 'deployment-model'")
    print("=" * 60)
    
    headers = {
        "Content-Type": "application/json",
        "caller-service": CALLER_SERVICE
        # Nessun header deployment-model
    }
    
    body = {
        "prompt_id": "test-prompt-id",  # Modifica con un prompt_id valido
        "llm_model_id": "OPENAI",
        "placeholder_values": {}
    }
    
    try:
        response = requests.post(BASE_URL, headers=headers, json=body)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text}")
        
        if response.status_code == 200:
            print("✅ Richiesta completata con successo!")
            print("📌 Verifica nei log che viene usato il modello dalla variabile d'ambiente")
        else:
            print(f"❌ Errore: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Errore nella richiesta: {e}")


def test_with_model_version_header():
    """Test con header model-version (alternativo)"""
    print("\n" + "=" * 60)
    print("TEST 3: Richiesta CON header 'model-version' (alternativo)")
    print("=" * 60)
    
    headers = {
        "Content-Type": "application/json",
        "caller-service": CALLER_SERVICE,
        "model-version": "GPT4.1"  # Header alternativo
    }
    
    body = {
        "prompt_id": "test-prompt-id",  # Modifica con un prompt_id valido
        "llm_model_id": "OPENAI",
        "placeholder_values": {}
    }
    
    try:
        response = requests.post(BASE_URL, headers=headers, json=body)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text}")
        
        if response.status_code == 200:
            print("✅ Richiesta completata con successo!")
            print("📌 Verifica nei log che viene usato 'GPT4.1'")
        else:
            print(f"❌ Errore: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Errore nella richiesta: {e}")


if __name__ == "__main__":
    print("\n🧪 SCRIPT DI VERIFICA - Deployment Model Header\n")
    print("IMPORTANTE: Modifica le variabili BASE_URL, CALLER_SERVICE e prompt_id prima di eseguire!\n")
    
    # Esegui i test
    test_with_deployment_model_header()
    test_without_deployment_model_header()
    test_with_model_version_header()
    
    print("\n" + "=" * 60)
    print("✅ Test completati!")
    print("=" * 60)
    print("\n📋 COSA VERIFICARE NEI LOG:")
    print("1. Cerca il messaggio: '📌 Deployment model from header: ...'")
    print("2. Cerca il messaggio: '🤖 Using deployment model: ... (from header/environment variable)'")
    print("3. Verifica che il modello utilizzato corrisponda a quello specificato nell'header")







