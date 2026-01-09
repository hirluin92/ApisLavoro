# Guida alla Verifica - Deployment Model via Header

Questa guida spiega come verificare che la funzionalità di selezione del modello tramite header funziona correttamente.

## 📋 Panoramica

La modifica permette ai consumer di specificare il deployment model tramite l'header HTTP `deployment-model` o `model-version`, invece di usare sempre la variabile d'ambiente globale.

## 🧪 Metodi di Verifica

### 1. Test Automatici (Unit Test)

Esegui i test esistenti per verificare che tutto funzioni:

```bash
pytest tests/test_completion.py::test_deployment_model_from_header -v
```

### 2. Test Manuali con cURL

#### Test 1: Con header `deployment-model`

```bash
curl -X POST http://localhost:7071/api/completion \
  -H "Content-Type: application/json" \
  -H "caller-service: genartis" \
  -H "deployment-model: GPT4.1-mini" \
  -d '{
    "prompt_id": "your-prompt-id",
    "llm_model_id": "OPENAI",
    "placeholder_values": {}
  }'
```

#### Test 2: Con header `model-version` (alternativo)

```bash
curl -X POST http://localhost:7071/api/completion \
  -H "Content-Type: application/json" \
  -H "caller-service: genartis" \
  -H "model-version: GPT4.1" \
  -d '{
    "prompt_id": "your-prompt-id",
    "llm_model_id": "OPENAI",
    "placeholder_values": {}
  }'
```

#### Test 3: Senza header (usa variabile d'ambiente)

```bash
curl -X POST http://localhost:7071/api/completion \
  -H "Content-Type: application/json" \
  -H "caller-service: genartis" \
  -d '{
    "prompt_id": "your-prompt-id",
    "llm_model_id": "OPENAI",
    "placeholder_values": {}
  }'
```

### 3. Test con Python Script

Usa lo script `test_deployment_model_verification.py`:

1. Modifica le variabili all'inizio dello script:
   - `BASE_URL`: URL del tuo endpoint
   - `CALLER_SERVICE`: Nome del tuo caller-service
   - `prompt_id`: ID di un prompt valido

2. Esegui lo script:
```bash
python test_deployment_model_verification.py
```

### 4. Test con Postman

1. Crea una nuova richiesta POST a `http://localhost:7071/api/completion`
2. Aggiungi gli header:
   - `Content-Type: application/json`
   - `caller-service: genartis` (o il tuo consumer)
   - `deployment-model: GPT4.1-mini` (opzionale)
3. Nel body (raw JSON):
```json
{
  "prompt_id": "your-prompt-id",
  "llm_model_id": "OPENAI",
  "placeholder_values": {}
}
```

## 🔍 Cosa Verificare nei Log

Dopo ogni richiesta, controlla i log per verificare:

### 1. Header letto correttamente
Cerca questo messaggio quando l'header è presente:
```
📌 Deployment model from header: GPT4.1-mini
```

### 2. Modello utilizzato
Cerca questo messaggio per vedere quale modello viene effettivamente usato:
```
🤖 Using deployment model: GPT4.1-mini (from header)
```
oppure (senza header):
```
🤖 Using deployment model: INPS_gpt4o (from environment variable)
```

### 3. Chiamata al client Azure
Verifica che il client AzureChatOpenAI venga creato con il modello corretto controllando i parametri passati a `get_completion_client`.

## ✅ Checklist di Verifica

- [ ] Test con header `deployment-model` funziona
- [ ] Test con header `model-version` funziona (alternativo)
- [ ] Test senza header usa variabile d'ambiente (retrocompatibilità)
- [ ] I log mostrano correttamente il modello utilizzato
- [ ] Il modello specificato nell'header viene effettivamente usato nella chiamata ad Azure
- [ ] Consumer diversi possono usare modelli diversi nella stessa istanza

## 🐛 Troubleshooting

### Il modello non cambia anche con l'header
- Verifica che l'header sia scritto correttamente: `deployment-model` o `model-version`
- Controlla i log per vedere se l'header viene letto
- Verifica che il deployment model esista in Azure OpenAI

### Errore 422 (Bad Request)
- Verifica che il JSON nel body sia valido
- Controlla che tutti i campi obbligatori siano presenti (`prompt_id`, `llm_model_id`)

### Errore 500 (Internal Server Error)
- Controlla i log per dettagli sull'errore
- Verifica che il `caller-service` sia configurato nel Key Vault
- Verifica che il prompt_id esista nel database

## 📝 Note

- L'header è **opzionale**: se non presente, viene usata la variabile d'ambiente `AZURE_OPENAI_DEPLOYMENT_MODEL`
- Entrambi gli header `deployment-model` e `model-version` sono supportati (il primo ha priorità)
- Il valore dell'header deve corrispondere esattamente al nome del deployment model in Azure OpenAI







